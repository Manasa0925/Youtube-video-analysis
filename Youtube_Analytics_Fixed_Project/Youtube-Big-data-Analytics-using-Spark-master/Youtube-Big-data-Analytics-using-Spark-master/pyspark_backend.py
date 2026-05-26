#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PySpark YouTube Analytics Backend
- Connects Flask frontend with PySpark data processing
- Serves REST APIs for analytics data
- Real-time data processing and insights
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from pyspark.sql.window import Window
import pandas as pd
import json
import os
import logging
from datetime import datetime
import threading
import time

# ============================================================================
# Flask App Setup
# ============================================================================

app = Flask(__name__, static_folder='.', template_folder='.')
app.config['JSON_SORT_KEYS'] = False

# Enable CORS for local frontend development
@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    return response

@app.route('/api/process-data', methods=['OPTIONS'])
def process_data_options():
    return jsonify({'status': 'ok'})

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create uploads folder
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB

# ============================================================================
# PySpark Session Setup
# ============================================================================

def get_spark_session():
    """Initialize and return PySpark session"""
    try:
        spark = SparkSession.builder \
            .appName("YouTube Analytics Backend") \
            .config("spark.sql.adaptive.enabled", "true") \
            .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
            .config("spark.driver.memory", "1g") \
            .config("spark.executor.memory", "1g") \
            .config("spark.driver.maxResultSize", "512m") \
            .config("spark.sql.execution.arrow.pyspark.enabled", "false") \
            .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
            .master("local[*]") \
            .getOrCreate()
        
        spark.sparkContext.setLogLevel("ERROR")
        logger.info("✓ Spark session initialized successfully")
        return spark
    except Exception as e:
        logger.error(f"✗ Error initializing Spark: {str(e)}")
        raise

# Global Spark session
SPARK = None
ANALYTICS_CACHE = {}
CACHE_TIMESTAMP = {}

def initialize_spark():
    """Initialize Spark globally"""
    global SPARK
    if SPARK is None:
        SPARK = get_spark_session()
    return SPARK

# ============================================================================
# Data Processing Functions
# ============================================================================

def load_data_with_spark(csv_path):
    """Load CSV data using PySpark"""
    try:
        spark = initialize_spark()
        
        df = spark.read.csv(
            csv_path,
            header=True,
            inferSchema=True,
            multiLine=True,
            escape='"'
        )
        
        logger.info(f"✓ Data loaded: {df.count()} rows, {len(df.columns)} columns")
        return df
    except Exception as e:
        logger.error(f"✗ Error loading data: {str(e)}")
        raise


def standardize_dataframe_columns(df):
    """Normalize dataframe columns and add default numeric columns if missing."""
    # Clean column names to lower-case with underscores
    for column_name in df.columns:
        cleaned = column_name.strip().lower().replace(' ', '_').replace('-', '_')
        if cleaned != column_name:
            df = df.withColumnRenamed(column_name, cleaned)

    # Rename common alternate column names into the expected schema
    rename_map = {
        'view_count': 'views',
        'views_count': 'views',
        'like_count': 'likes',
        'likes_count': 'likes',
        'dislike': 'dislikes',
        'dislike_count': 'dislikes',
        'dislikes_count': 'dislikes',
        'share_count': 'shares',
        'shares_count': 'shares',
        'commentcount': 'comment_count',
        'comment_count': 'comment_count',
        'comment': 'comment_count',
        'comments': 'comment_count',
        'subscriber': 'subscriber_count',
        'subscribers': 'subscriber_count',
        'subscriber_count': 'subscriber_count',
        'category_name': 'category_id',
        'category': 'category_id',
        'channel_title': 'channel_id',
        'channel_name': 'channel_id',
        'uploader': 'channel_id',
        'publisher': 'channel_id',
        'id': 'video_id',
        'videoid': 'video_id',
        'video_id': 'video_id'
    }

    for alt_name, canonical_name in rename_map.items():
        if alt_name in df.columns and canonical_name not in df.columns:
            df = df.withColumnRenamed(alt_name, canonical_name)

    # Add required numeric columns if they are absent or null in the uploaded file
    required_columns = ['views', 'likes', 'dislikes', 'shares', 'comment_count', 'subscriber_count']
    for column_name in required_columns:
        if column_name not in df.columns:
            logger.info(f"✱ Column '{column_name}' missing from input; defaulting to 0")
            df = df.withColumn(column_name, lit(0))
        else:
            df = df.withColumn(column_name, coalesce(col(column_name), lit(0)))

    return df


def ensure_numeric_columns(df, columns):
    """Ensure required numeric columns exist on the dataframe."""
    for column_name in columns:
        if column_name not in df.columns:
            logger.info(f"✱ Ensuring missing numeric column '{column_name}' with default 0")
            df = df.withColumn(column_name, lit(0))
    return df


def calculate_metrics(df_spark):
    """Calculate engagement metrics using PySpark"""
    try:
        df_spark = standardize_dataframe_columns(df_spark)
        df_spark = ensure_numeric_columns(df_spark, ['views', 'likes', 'dislikes', 'shares', 'comment_count', 'subscriber_count'])

        likes = coalesce(col("likes"), lit(0))
        dislikes = coalesce(col("dislikes"), lit(0))
        views = coalesce(col("views"), lit(0))
        shares = coalesce(col("shares"), lit(0))
        comments = coalesce(col("comment_count"), lit(0))
        subscribers = coalesce(col("subscriber_count"), lit(0))

        df_metrics = df_spark.withColumn("like_ratio",
                                        likes / (likes + dislikes + 1)) \
                            .withColumn("engagement_rate",
                                       (likes + dislikes + comments + shares) / (views + 1)) \
                            .withColumn("comment_ratio",
                                       comments / (views + 1)) \
                            .withColumn("share_ratio",
                                       shares / (views + 1)) \
                            .withColumn("likes_per_subscriber",
                                       likes / (subscribers + 1)) \
                            .withColumn("viral_score",
                                       (likes + shares + comments) / (subscribers + 1) * 100) \
                            .withColumn("content_quality_score",
                                       (likes / (likes + dislikes + 1)) * (col("engagement_rate") * 100))
        
        logger.info("✓ Metrics calculated successfully")
        return df_metrics
    except Exception as e:
        logger.error(f"✗ Error calculating metrics: {str(e)}")
        raise

# ============================================================================
# API Routes - Dashboard
# ============================================================================

@app.route('/')
def index():
    """Serve main dashboard"""
    return render_template('index.html')

@app.route('/results')
def results():
    """Serve results page"""
    return render_template('results.html')

# ============================================================================
# API Routes - Data APIs
# ============================================================================

@app.route('/api/overall-stats', methods=['GET'])
def overall_stats():
    """Get overall statistics from cached analytics"""
    try:
        if 'overall_stats' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        stats = ANALYTICS_CACHE['overall_stats']
        return jsonify({
            'status': 'success',
            'data': stats,
            'timestamp': CACHE_TIMESTAMP.get('overall_stats')
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/top-videos', methods=['GET'])
def top_videos():
    """Get top 10 videos by views"""
    try:
        if 'top_videos' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        videos = ANALYTICS_CACHE['top_videos']
        return jsonify({
            'status': 'success',
            'data': videos,
            'count': len(videos)
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/category-stats', methods=['GET'])
def category_stats():
    """Get statistics by category"""
    try:
        if 'category_stats' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        stats = ANALYTICS_CACHE['category_stats']
        return jsonify({
            'status': 'success',
            'data': stats
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/tag-stats', methods=['GET'])
def tag_stats():
    """Get statistics by tags"""
    try:
        if 'tag_stats' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        stats = ANALYTICS_CACHE['tag_stats']
        return jsonify({
            'status': 'success',
            'data': stats
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/channel-stats', methods=['GET'])
def channel_stats():
    """Get statistics by channel"""
    try:
        if 'channel_stats' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        stats = ANALYTICS_CACHE['channel_stats']
        return jsonify({
            'status': 'success',
            'data': stats
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/engagement-analysis', methods=['GET'])
def engagement_analysis():
    """Get engagement analysis"""
    try:
        if 'engagement_analysis' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        analysis = ANALYTICS_CACHE['engagement_analysis']
        return jsonify({
            'status': 'success',
            'data': analysis
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/viral-analysis', methods=['GET'])
def viral_analysis():
    """Get viral score analysis"""
    try:
        if 'viral_analysis' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        analysis = ANALYTICS_CACHE['viral_analysis']
        return jsonify({
            'status': 'success',
            'data': analysis
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/quality-analysis', methods=['GET'])
def quality_analysis():
    """Get content quality analysis"""
    try:
        if 'quality_analysis' not in ANALYTICS_CACHE:
            return jsonify({'error': 'Data not loaded. Please load data first.'}), 400
        
        analysis = ANALYTICS_CACHE['quality_analysis']
        return jsonify({
            'status': 'success',
            'data': analysis
        })
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ============================================================================
# Upload & Process Route
# ============================================================================

@app.route('/api/process-data', methods=['POST'])
def process_data():
    """Process YouTube analytics data with PySpark"""
    try:
        # Check if file is provided
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save file
        filename = f"data_{datetime.now().timestamp()}.csv"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        logger.info(f"Processing file: {filename}")
        
        # Load and process with Spark
        df_spark = load_data_with_spark(filepath)
        df_metrics = calculate_metrics(df_spark)
        
        # Calculate and cache analytics
        calculate_and_cache_analytics(df_metrics)
        
        return jsonify({
            'status': 'success',
            'message': 'Data processed successfully',
            'file': filename
        })
    
    except Exception as e:
        logger.error(f"✗ Error processing file: {str(e)}")
        return jsonify({'error': str(e)}), 500

def calculate_and_cache_analytics(df_metrics):
    """Calculate all analytics and cache results"""
    try:
        spark = initialize_spark()
        
        # Overall Statistics
        overall = df_metrics.agg(
            count("*").alias("total_videos"),
            sum("views").alias("total_views"),
            sum("likes").alias("total_likes"),
            sum("dislikes").alias("total_dislikes"),
            sum("shares").alias("total_shares"),
            sum("comment_count").alias("total_comments"),
            avg("engagement_rate").alias("avg_engagement_rate"),
            avg("viral_score").alias("avg_viral_score"),
            avg("content_quality_score").alias("avg_quality_score"),
            max("views").alias("max_views"),
            min("views").alias("min_views")
        ).collect()[0]
        
        ANALYTICS_CACHE['overall_stats'] = {
            'total_videos': int(overall.total_videos),
            'total_views': int(overall.total_views) if overall.total_views else 0,
            'total_likes': int(overall.total_likes) if overall.total_likes else 0,
            'total_dislikes': int(overall.total_dislikes) if overall.total_dislikes else 0,
            'total_shares': int(overall.total_shares) if overall.total_shares else 0,
            'total_comments': int(overall.total_comments) if overall.total_comments else 0,
            'avg_engagement_rate': float(overall.avg_engagement_rate or 0),
            'avg_viral_score': float(overall.avg_viral_score or 0),
            'avg_quality_score': float(overall.avg_quality_score or 0),
            'max_views': int(overall.max_views) if overall.max_views else 0,
            'min_views': int(overall.min_views) if overall.min_views else 0
        }
        
        # Top 100 Videos
        top10 = df_metrics.orderBy(col("views").desc()).limit(50000).collect()
        ANALYTICS_CACHE['top_videos'] = [
            {
                'rank': i+1,
                'title': row.title[:60] + '...' if len(row.title) > 60 else row.title,
                'channel_id': str(row.channel_id),
                'views': int(row.views),
                'likes': int(row.likes),
                'shares': int(row.shares),
                'comments': int(row.comment_count),
                'subscribers': int(row.subscriber_count),
                'engagement_rate': float(row.engagement_rate * 100),
                'viral_score': float(row.viral_score),
                'quality_score': float(row.content_quality_score)
            }
            for i, row in enumerate(top10)
        ]
        
        # Category Statistics
        if 'category_id' in df_metrics.columns:
            category = df_metrics.groupBy('category_id').agg(
                sum('views').alias('total_views'),
                avg('views').alias('avg_views'),
                count('*').alias('video_count'),
                sum('likes').alias('total_likes'),
                sum('shares').alias('total_shares'),
                avg('engagement_rate').alias('avg_engagement_rate'),
                avg('viral_score').alias('avg_viral_score')
            ).orderBy(col('total_views').desc()).collect()
            
            ANALYTICS_CACHE['category_stats'] = [
                {
                    'category_id': str(row.category_id),
                    'total_views': int(row.total_views),
                    'avg_views': int(row.avg_views),
                    'video_count': int(row.video_count),
                    'total_likes': int(row.total_likes),
                    'total_shares': int(row.total_shares),
                    'avg_engagement_rate': float(row.avg_engagement_rate * 100),
                    'avg_viral_score': float(row.avg_viral_score)
                }
                for row in category
            ]
        
        # Tag Statistics
        if 'tags' in df_metrics.columns:
            df_tags = df_metrics.withColumn("tag_array", split(trim(col("tags")), "\\|")) \
                                .withColumn("tag", explode("tag_array")) \
                                .filter(col("tag") != "") \
                                .withColumn("tag", lower(trim(col("tag"))))
            
            tags = df_tags.groupBy('tag').agg(
                sum('views').alias('total_views'),
                sum('likes').alias('total_likes'),
                sum('shares').alias('total_shares'),
                count('*').alias('video_count'),
                avg('engagement_rate').alias('avg_engagement_rate')
            ).orderBy(col('total_views').desc()).limit(50000).collect()
            
            ANALYTICS_CACHE['tag_stats'] = [
                {
                    'tag': row.tag.upper(),
                    'total_views': int(row.total_views),
                    'total_likes': int(row.total_likes),
                    'total_shares': int(row.total_shares),
                    'video_count': int(row.video_count),
                    'avg_engagement_rate': float(row.avg_engagement_rate * 100)
                }
                for row in tags
            ]
        
        # Channel Statistics
        if 'channel_id' in df_metrics.columns:
            channels = df_metrics.groupBy('channel_id').agg(
                sum('views').alias('total_views'),
                count('*').alias('video_count'),
                avg('views').alias('avg_views'),
                sum('likes').alias('total_likes'),
                avg('engagement_rate').alias('avg_engagement_rate')
            ).orderBy(col('total_views').desc()).limit(50000).collect()
            
            ANALYTICS_CACHE['channel_stats'] = [
                {
                    'channel_id': str(row.channel_id),
                    'total_views': int(row.total_views),
                    'video_count': int(row.video_count),
                    'avg_views': int(row.avg_views),
                    'total_likes': int(row.total_likes),
                    'avg_engagement_rate': float(row.avg_engagement_rate * 100)
                }
                for row in channels
            ]
        
        # Engagement Analysis
        engagement_dist = df_metrics.select(
            (col("engagement_rate") * 100).alias("engagement_percent")
        ).orderBy("engagement_percent").collect()
        
        ANALYTICS_CACHE['engagement_analysis'] = {
            'data_points': [int(row.engagement_percent * 100) / 100.0 for row in engagement_dist],
            'avg': float(overall.avg_engagement_rate * 100),
            'distribution': 'normal'
        }
        
        # Viral Analysis
        viral_dist = df_metrics.select(col("viral_score")).orderBy("viral_score").collect()
        ANALYTICS_CACHE['viral_analysis'] = {
            'data_points': [float(row.viral_score) for row in viral_dist],
            'avg': float(overall.avg_viral_score),
            'distribution': 'left-skewed'
        }
        
        # Quality Analysis
        quality_dist = df_metrics.select(col("content_quality_score")).orderBy("content_quality_score").collect()
        ANALYTICS_CACHE['quality_analysis'] = {
            'data_points': [float(row.content_quality_score) for row in quality_dist],
            'avg': float(overall.avg_quality_score),
            'distribution': 'normal'
        }
        
        # Update cache timestamp
        for key in ANALYTICS_CACHE.keys():
            CACHE_TIMESTAMP[key] = datetime.now().isoformat()
        
        logger.info("✓ All analytics calculated and cached")
    
    except Exception as e:
        logger.error(f"✗ Error calculating analytics: {str(e)}")
        raise

# ============================================================================
# Load Default Data on Startup
# ============================================================================

@app.route('/api/load-default-data', methods=['GET'])
def load_default_data():
    """Load default world_top_videos data"""
    try:
        default_path = 'world_top_videos_2025_2026.csv'
        
        if not os.path.exists(default_path):
            return jsonify({'error': 'Default data file not found'}), 404
        
        logger.info("Loading default data...")
        df_spark = load_data_with_spark(default_path)
        df_metrics = calculate_metrics(df_spark)
        calculate_and_cache_analytics(df_metrics)
        
        return jsonify({
            'status': 'success',
            'message': 'Default data loaded successfully',
            'videos': ANALYTICS_CACHE['overall_stats']['total_videos']
        })
    
    except Exception as e:
        logger.error(f"✗ Error loading default data: {str(e)}")
        return jsonify({'error': str(e)}), 500

# ============================================================================
# Status & Health Check
# ============================================================================

@app.route('/api/status', methods=['GET'])
def status():
    """Check API status"""
    try:
        spark = initialize_spark()
        data_loaded = len(ANALYTICS_CACHE) > 0
        
        return jsonify({
            'status': 'online',
            'spark_status': 'active',
            'data_loaded': data_loaded,
            'cache_keys': list(ANALYTICS_CACHE.keys()),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

# ============================================================================
# Main Entry Point
# ============================================================================

if __name__ == '__main__':
    try:
        # Initialize Spark
        initialize_spark()
        
        # Load default data on startup
        print("\n" + "="*80)
        print("YouTube Analytics Backend - PySpark Edition")
        print("="*80)
        print("Initializing...")
        
        # Try loading default data
        try:
            default_path = 'world_top_videos_2025_2026.csv'
            if os.path.exists(default_path):
                print(f"\n✓ Loading default data from {default_path}...")
                df_spark = load_data_with_spark(default_path)
                df_metrics = calculate_metrics(df_spark)
                calculate_and_cache_analytics(df_metrics)
                print("✓ Default data loaded successfully!")
        except Exception as e:
            print(f"⚠ Warning: Could not load default data: {str(e)}")
            print("  You can upload data via the /api/process-data endpoint")
        
        print("\n" + "="*80)
        print("Server Configuration:")
        print("="*80)
        print("🌐 Frontend: http://localhost:5001")
        print("📊 API Endpoints:")
        print("   - GET  /api/status - Check server status")
        print("   - GET  /api/overall-stats - Overall statistics")
        print("   - GET  /api/top-videos - Top 10 videos")
        print("   - GET  /api/category-stats - Category statistics")
        print("   - GET  /api/tag-stats - Tag statistics")
        print("   - GET  /api/channel-stats - Channel statistics")
        print("   - GET  /api/engagement-analysis - Engagement analysis")
        print("   - GET  /api/viral-analysis - Viral analysis")
        print("   - GET  /api/quality-analysis - Quality analysis")
        print("   - POST /api/process-data - Upload & process new data")
        print("   - GET  /api/load-default-data - Load default data")
        print("\n" + "="*80)
        print("Starting Flask server on http://localhost:5001")
        print("Press CTRL+C to stop the server")
        print("="*80 + "\n")
        
        # Run Flask app
        app.run(debug=True, host='0.0.0.0', port=5001, use_reloader=False)
    
    except Exception as e:
        logger.error(f"✗ Critical error: {str(e)}")
        print(f"\n✗ Failed to start server: {str(e)}")
        exit(1)
