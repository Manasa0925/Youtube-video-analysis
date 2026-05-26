#!/usr/bin/env python
# coding: utf-8

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import builtins
import warnings
warnings.filterwarnings('ignore')

# Set up matplotlib for enhanced display
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (14, 9)
plt.rcParams['font.size'] = 11
plt.rcParams['axes.linewidth'] = 2
plt.rcParams['grid.linewidth'] = 0.5
plt.rcParams['grid.alpha'] = 0.3
plt.rcParams['xtick.labelsize'] = 10
plt.rcParams['ytick.labelsize'] = 10
plt.rcParams['legend.fontsize'] = 10
plt.rcParams['figure.titlesize'] = 14

# Use non-interactive backend for saving plots
plt.switch_backend('Agg')

print("Starting Enhanced YouTube Analytics with Pandas and Beautiful Visualizations...")

# Read the dataset
print("Loading World Top Videos 2025-2026 dataset...")
df = pd.read_csv('world_top_videos_2025_2026.csv', encoding='utf-8')

print(f"Data loaded successfully!")
print(f"Dataset shape: {df.shape[0]} rows, {df.shape[1]} columns")
print("\nDataset Column Names:")
print(df.columns.tolist())
print("\nSample Data:")
print(df.head(3))

# Calculate engagement metrics
print("\nCalculating comprehensive engagement metrics...")
df['like_ratio'] = df['likes'] / (df['likes'] + df['dislikes'] + 1)
df['engagement_rate'] = (df['likes'] + df['dislikes'] + df['comment_count'] + df['shares']) / (df['views'] + 1)
df['comment_ratio'] = df['comment_count'] / (df['views'] + 1)
df['share_ratio'] = df['shares'] / (df['views'] + 1)
df['likes_per_subscriber'] = df['likes'] / (df['subscriber_count'] + 1)
df['views_per_subscriber'] = df['views'] / (df['subscriber_count'] + 1)
df['shares_per_subscriber'] = df['shares'] / (df['subscriber_count'] + 1)
df['subscriber_growth_rate'] = (df['likes'] / (df['subscriber_count'] + 1)) * 100
df['viral_score'] = (df['likes'] + df['shares'] + df['comment_count']) / (df['subscriber_count'] + 1) * 100
df['content_quality_score'] = (df['like_ratio']) * (df['engagement_rate'] * 100)

# Extract data
views_data = df['views'].values
likes_data = df['likes'].values
shares_data = df['shares'].values
subscriber_data = df['subscriber_count'].values
engagement_data = df['engagement_rate'].values * 100
viral_data = df['viral_score'].values
quality_data = df['content_quality_score'].values

print("✓ Engagement metrics calculated successfully!")

# ========== VISUALIZATION 1: Basic Distribution ==========
print("\nGenerating video distribution visualizations...")
plt.figure(figsize=(14, 10))

# 1. Views distribution histogram
plt.subplot(2, 2, 1)
n, bins, patches = plt.hist([v/1e9 for v in views_data], bins=25, alpha=0.85, color='#3498db', edgecolor='#2c3e50', linewidth=1.5)
cm = plt.cm.Blues
bin_centers = 0.5 * (bins[:-1] + bins[1:])
col = bin_centers - min(bin_centers)
col /= max(col) if max(col) > 0 else 1
for c, p in zip(col, patches):
    plt.setp(p, 'facecolor', cm(0.3+0.6*c))
plt.title('Distribution of Video Views', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Views (in billions)', fontweight='bold')
plt.ylabel('Number of Videos', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')
mean_views = np.mean([v/1e9 for v in views_data])
median_views = np.median([v/1e9 for v in views_data])
plt.axvline(mean_views, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_views:.2f}B', alpha=0.8)
plt.axvline(median_views, color='orange', linestyle='--', linewidth=2, label=f'Median: {median_views:.2f}B', alpha=0.8)
plt.legend(loc='upper right', framealpha=0.95)

# 2. Likes vs Views scatter plot
plt.subplot(2, 2, 2)
scatter = plt.scatter([v/1e9 for v in views_data], [l/1e6 for l in likes_data], 
                     alpha=0.7, c=range(len(views_data)), cmap='viridis', s=80, edgecolors='black', linewidth=0.5)
plt.title('Likes vs Views Correlation', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Views (in billions)', fontweight='bold')
plt.ylabel('Likes (in millions)', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')
cbar = plt.colorbar(scatter, label='Video Index')
# Add trend line
views_normalized = np.array([v/1e9 for v in views_data])
likes_normalized = np.array([l/1e6 for l in likes_data])
z = np.polyfit(views_normalized, likes_normalized, 1)
p = np.poly1d(z)
x_line = np.linspace(min(views_normalized), max(views_normalized), 100)
plt.plot(x_line, p(x_line), "r--", alpha=0.8, linewidth=2, label='Trend')
plt.legend(loc='upper left', framealpha=0.95)

# 3. Shares distribution
plt.subplot(2, 2, 3)
n, bins, patches = plt.hist(shares_data, bins=20, alpha=0.85, color='#2ecc71', edgecolor='#27ae60', linewidth=1.5)
cm = plt.cm.Greens
bin_centers = 0.5 * (bins[:-1] + bins[1:])
col = bin_centers - min(bin_centers)
col /= max(col) if max(col) > 0 else 1
for c, p in zip(col, patches):
    plt.setp(p, 'facecolor', cm(0.3+0.6*c))
plt.title('Distribution of Video Shares', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Shares', fontweight='bold')
plt.ylabel('Number of Videos', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')
mean_shares = np.mean(shares_data)
median_shares = np.median(shares_data)
plt.axvline(mean_shares, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_shares:.0f}', alpha=0.8)
plt.axvline(median_shares, color='orange', linestyle='--', linewidth=2, label=f'Median: {median_shares:.0f}', alpha=0.8)
plt.legend(loc='upper right', framealpha=0.95)

# 4. Subscriber count distribution
plt.subplot(2, 2, 4)
n, bins, patches = plt.hist([s/1e6 for s in subscriber_data], bins=20, alpha=0.85, color='#f39c12', edgecolor='#e67e22', linewidth=1.5)
cm = plt.cm.Oranges
bin_centers = 0.5 * (bins[:-1] + bins[1:])
col = bin_centers - min(bin_centers)
col /= max(col) if max(col) > 0 else 1
for c, p in zip(col, patches):
    plt.setp(p, 'facecolor', cm(0.3+0.6*c))
plt.title('Distribution of Subscriber Counts', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Subscriber Count (Millions)', fontweight='bold')
plt.ylabel('Number of Videos', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')
mean_subs = np.mean([s/1e6 for s in subscriber_data])
median_subs = np.median([s/1e6 for s in subscriber_data])
plt.axvline(mean_subs, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_subs:.2f}M', alpha=0.8)
plt.axvline(median_subs, color='orange', linestyle='--', linewidth=2, label=f'Median: {median_subs:.2f}M', alpha=0.8)
plt.legend(loc='upper right', framealpha=0.95)

plt.suptitle('YouTube Video Metrics Distribution - 2025-2026', fontsize=15, fontweight='bold', y=0.995)
plt.tight_layout()
plt.savefig('video_distributions.png', dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
plt.close()
print("✓ Video distributions visualization saved as 'video_distributions.png'")

# ========== VISUALIZATION 2: Engagement & Quality Analysis ==========
print("Generating engagement and quality analysis visualizations...")
plt.figure(figsize=(14, 10))

# 1. Engagement rate distribution
plt.subplot(2, 2, 1)
n, bins, patches = plt.hist(engagement_data, bins=20, alpha=0.85, color='#2ecc71', edgecolor='#27ae60', linewidth=1.5)
cm = plt.cm.Greens
bin_centers = 0.5 * (bins[:-1] + bins[1:])
col = bin_centers - min(bin_centers)
col /= max(col) if max(col) > 0 else 1
for c, p in zip(col, patches):
    plt.setp(p, 'facecolor', cm(0.3+0.6*c))
plt.title('Engagement Rate Distribution', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Engagement Rate (%)', fontweight='bold')
plt.ylabel('Number of Videos', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')
mean_eng = np.mean(engagement_data)
plt.axvline(mean_eng, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_eng:.2f}%', alpha=0.8)
plt.legend(loc='upper right', framealpha=0.95)

# 2. Viral score vs engagement
plt.subplot(2, 2, 2)
scatter = plt.scatter(engagement_data, viral_data, alpha=0.6, c=range(len(engagement_data)), 
                     cmap='plasma', s=80, edgecolors='black', linewidth=0.5)
plt.title('Viral Score vs Engagement', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Engagement Rate (%)', fontweight='bold')
plt.ylabel('Viral Score', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')
z = np.polyfit(engagement_data, viral_data, 1)
p = np.poly1d(z)
x_line = np.linspace(min(engagement_data), max(engagement_data), 100)
plt.plot(x_line, p(x_line), "r--", alpha=0.8, linewidth=2)
plt.colorbar(scatter, label='Video Index')

# 3. Content quality distribution
plt.subplot(2, 2, 3)
n, bins, patches = plt.hist(quality_data, bins=18, alpha=0.85, color='#e74c3c', edgecolor='#c0392b', linewidth=1.5)
cm = plt.cm.Reds
bin_centers = 0.5 * (bins[:-1] + bins[1:])
col = bin_centers - min(bin_centers)
col /= max(col) if max(col) > 0 else 1
for c, p in zip(col, patches):
    plt.setp(p, 'facecolor', cm(0.3+0.6*c))
plt.title('Content Quality Score Distribution', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Quality Score', fontweight='bold')
plt.ylabel('Number of Videos', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')

# 4. Subscriber count vs like ratio
plt.subplot(2, 2, 4)
subscriber_data_millions = [s/1e6 for s in subscriber_data]
likes_per_sub_pct = df['likes_per_subscriber'].values * 100
scatter = plt.scatter(subscriber_data_millions, likes_per_sub_pct, alpha=0.6, c=range(len(subscriber_data_millions)),
                     cmap='cool', s=80, edgecolors='black', linewidth=0.5)
plt.title('Subscriber Count vs Like Ratio', fontsize=13, fontweight='bold', pad=15)
plt.xlabel('Subscriber Count (Millions)', fontweight='bold')
plt.ylabel('Likes per Subscriber (%)', fontweight='bold')
plt.grid(True, alpha=0.3, linestyle='--')
plt.colorbar(scatter, label='Video Index')

plt.suptitle('Engagement & Quality Analysis - 2025-2026', fontsize=15, fontweight='bold', y=0.995)
plt.tight_layout()
plt.savefig('engagement_quality_analysis.png', dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
plt.close()
print("✓ Engagement & quality analysis saved as 'engagement_quality_analysis.png'")

# ========== VISUALIZATION 3: Top Performers ==========
print("Generating top performers visualization...")
plt.figure(figsize=(18, 12))

top10_indices = df['views'].nlargest(10).index
top10_df = df.loc[top10_indices]

# 1. Top 10 by views
plt.subplot(2, 2, 1)
titles = [title[:28] + '...' if len(title) > 28 else title for title in top10_df['title'].values]
views_vals = (top10_df['views'].values / 1e9)
colors_vi = plt.cm.Blues(np.linspace(0.4, 0.9, len(titles)))
bars = plt.barh(range(len(titles)), views_vals, color=colors_vi, edgecolor='#2c3e50', linewidth=1.5)
plt.title('Top 10 Videos by Views', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Views (Billions)', fontweight='bold')
plt.ylabel('Video Title', fontweight='bold')
plt.yticks(range(len(titles)), titles, fontsize=10)
plt.grid(True, alpha=0.3, axis='x', linestyle='--')
for i, (bar, value) in enumerate(zip(bars, views_vals)):
    plt.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height()/2, 
             f'{value:.1f}B', ha='left', va='center', fontsize=10, fontweight='bold')

# 2. Engagement rate comparison
plt.subplot(2, 2, 2)
engagement_vals = top10_df['engagement_rate'].values * 100
colors_en = plt.cm.Reds(np.linspace(0.4, 0.9, len(titles)))
bars = plt.barh(range(len(titles)), engagement_vals, color=colors_en, edgecolor='#2c3e50', linewidth=1.5)
plt.title('Engagement Rate of Top 10 Videos', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Engagement Rate (%)', fontweight='bold')
plt.ylabel('Video Title', fontweight='bold')
plt.yticks(range(len(titles)), titles, fontsize=10)
plt.grid(True, alpha=0.3, axis='x', linestyle='--')
for i, (bar, value) in enumerate(zip(bars, engagement_vals)):
    plt.text(bar.get_width() + 0.002, bar.get_y() + bar.get_height()/2, 
             f'{value:.2f}%', ha='left', va='center', fontsize=10, fontweight='bold')

# 3. Viral score comparison
plt.subplot(2, 2, 3)
viral_vals = top10_df['viral_score'].values
colors_vi = plt.cm.Greens(np.linspace(0.4, 0.9, len(titles)))
bars = plt.barh(range(len(titles)), viral_vals, color=colors_vi, edgecolor='#2c3e50', linewidth=1.5)
plt.title('Viral Score of Top 10 Videos', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Viral Score', fontweight='bold')
plt.ylabel('Video Title', fontweight='bold')
plt.yticks(range(len(titles)), titles, fontsize=10)
plt.grid(True, alpha=0.3, axis='x', linestyle='--')
for i, (bar, value) in enumerate(zip(bars, viral_vals)):
    plt.text(bar.get_width() + 2, bar.get_y() + bar.get_height()/2, 
             f'{value:.1f}', ha='left', va='center', fontsize=10, fontweight='bold')

# 4. Top 3 comparison - box plot style
plt.subplot(2, 2, 4)
top3_indices = df['views'].nlargest(3).index
top3_df = df.loc[top3_indices]
metrics_list = ['views', 'likes', 'shares', 'subscriber_count']
metric_names = ['Views', 'Likes', 'Shares', 'Subscribers']

x = np.arange(len(metric_names))
width = 0.25
colors_comp = ['#FF6B6B', '#4ECDC4', '#45B7D1']

for i, (idx, row) in enumerate(zip(top3_indices, top3_df.itertuples())):
    values = [row.views/1e9, row.likes/1e6, row.shares/1e6, row.subscriber_count/1e6]
    plt.bar(x + i*width, values, width, label=row.title[:20]+'...', color=colors_comp[i], alpha=0.85, edgecolor='#2c3e50', linewidth=1.5)

plt.title('Top 3 Videos - Multi-Metric Comparison', fontsize=14, fontweight='bold', pad=15)
plt.xlabel('Metrics', fontweight='bold')
plt.ylabel('Value (Billions/Millions)', fontweight='bold')
plt.xticks(x + width, metric_names, fontweight='bold')
plt.legend(loc='upper left', framealpha=0.95, fontsize=9)
plt.grid(True, alpha=0.3, axis='y', linestyle='--')

plt.suptitle('Top 10 Video Performers - Comprehensive Analysis', fontsize=15, fontweight='bold', y=0.995)
plt.tight_layout()
plt.savefig('top_performers_visualizations.png', dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
plt.close()
print("✓ Top performers visualization saved as 'top_performers_visualizations.png'")

# ========== VISUALIZATION 4: Category Analysis ==========
print("Generating category analysis visualizations...")
if 'category_id' in df.columns:
    category_stats = df.groupby('category_id').agg({
        'views': ['sum', 'mean', 'count'],
        'likes': 'sum',
        'shares': 'sum',
        'comment_count': 'sum',
        'subscriber_count': 'sum',
        'engagement_rate': 'mean',
        'viral_score': 'mean'
    }).reset_index()
    category_stats.columns = ['category_id', 'total_views', 'avg_views', 'video_count', 
                              'total_likes', 'total_shares', 'total_comments', 'total_subscribers',
                              'avg_engagement_rate', 'avg_viral_score']
    
    plt.figure(figsize=(18, 14))
    
    cat_ids = [str(int(cid)) for cid in category_stats['category_id']]
    
    # 1. Total views by category
    plt.subplot(2, 3, 1)
    views = category_stats['total_views'].values / 1e9
    colors_cat = plt.cm.Set3(np.linspace(0, 1, len(cat_ids)))
    bars = plt.bar(cat_ids, views, color=colors_cat, edgecolor='#2c3e50', linewidth=2, alpha=0.85)
    plt.title('Total Views by Category', fontsize=13, fontweight='bold', pad=15)
    plt.xlabel('Category ID', fontweight='bold')
    plt.ylabel('Total Views (Billions)', fontweight='bold')
    plt.xticks(rotation=45, fontsize=11)
    plt.grid(True, alpha=0.3, axis='y', linestyle='--')
    for bar, value in zip(bars, views):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.3,
                 f'{value:.1f}B', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 2. Average engagement rate by category
    plt.subplot(2, 3, 2)
    engagement = category_stats['avg_engagement_rate'].values * 100
    colors_eng = plt.cm.RdYlGn(np.linspace(0.2, 0.8, len(cat_ids)))
    bars = plt.bar(cat_ids, engagement, color=colors_eng, edgecolor='#2c3e50', linewidth=2, alpha=0.85)
    plt.title('Average Engagement Rate by Category', fontsize=13, fontweight='bold', pad=15)
    plt.xlabel('Category ID', fontweight='bold')
    plt.ylabel('Engagement Rate (%)', fontweight='bold')
    plt.xticks(rotation=45, fontsize=11)
    plt.grid(True, alpha=0.3, axis='y', linestyle='--')
    for bar, value in zip(bars, engagement):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                 f'{value:.2f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 3. Average viral score by category
    plt.subplot(2, 3, 3)
    viral = category_stats['avg_viral_score'].values
    colors_vir = plt.cm.Purples(np.linspace(0.4, 0.9, len(cat_ids)))
    bars = plt.bar(cat_ids, viral, color=colors_vir, edgecolor='#2c3e50', linewidth=2, alpha=0.85)
    plt.title('Average Viral Score by Category', fontsize=13, fontweight='bold', pad=15)
    plt.xlabel('Category ID', fontweight='bold')
    plt.ylabel('Viral Score', fontweight='bold')
    plt.xticks(rotation=45, fontsize=11)
    plt.grid(True, alpha=0.3, axis='y', linestyle='--')
    for bar, value in zip(bars, viral):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                 f'{value:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 4. Video count by category
    plt.subplot(2, 3, 4)
    counts = category_stats['video_count'].values
    colors_cnt = plt.cm.Spectral(np.linspace(0, 1, len(cat_ids)))
    bars = plt.bar(cat_ids, counts, color=colors_cnt, edgecolor='#2c3e50', linewidth=2, alpha=0.85)
    plt.title('Video Count by Category', fontsize=13, fontweight='bold', pad=15)
    plt.xlabel('Category ID', fontweight='bold')
    plt.ylabel('Number of Videos', fontweight='bold')
    plt.xticks(rotation=45, fontsize=11)
    plt.grid(True, alpha=0.3, axis='y', linestyle='--')
    for bar, value in zip(bars, counts):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                 f'{int(value)}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 5. Average views per video
    plt.subplot(2, 3, 5)
    avg_views = category_stats['avg_views'].values / 1e9
    colors_avg = plt.cm.cool(np.linspace(0, 1, len(cat_ids)))
    bars = plt.bar(cat_ids, avg_views, color=colors_avg, edgecolor='#2c3e50', linewidth=2, alpha=0.85)
    plt.title('Average Views per Video by Category', fontsize=13, fontweight='bold', pad=15)
    plt.xlabel('Category ID', fontweight='bold')
    plt.ylabel('Average Views (Billions)', fontweight='bold')
    plt.xticks(rotation=45, fontsize=11)
    plt.grid(True, alpha=0.3, axis='y', linestyle='--')
    for bar, value in zip(bars, avg_views):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                 f'{value:.2f}B', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 6. Total likes by category
    plt.subplot(2, 3, 6)
    total_likes = category_stats['total_likes'].values / 1e6
    colors_lk = plt.cm.hot(np.linspace(0.3, 0.9, len(cat_ids)))
    bars = plt.bar(cat_ids, total_likes, color=colors_lk, edgecolor='#2c3e50', linewidth=2, alpha=0.85)
    plt.title('Total Likes by Category', fontsize=13, fontweight='bold', pad=15)
    plt.xlabel('Category ID', fontweight='bold')
    plt.ylabel('Total Likes (Millions)', fontweight='bold')
    plt.xticks(rotation=45, fontsize=11)
    plt.grid(True, alpha=0.3, axis='y', linestyle='--')
    for bar, value in zip(bars, total_likes):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + 0.5,
                 f'{value:.1f}M', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.suptitle('Category Performance Analysis - Comprehensive Metrics', fontsize=15, fontweight='bold', y=0.995)
    plt.tight_layout()
    plt.savefig('category_analysis_visualizations.png', dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
    plt.close()
    print("✓ Category analysis visualization saved as 'category_analysis_visualizations.png'")

# ========== VISUALIZATION 5: Correlation Heatmap ==========
print("Generating correlation heatmap...")
corr_columns = ['views', 'likes', 'shares', 'subscriber_count', 'engagement_rate', 'viral_score', 'content_quality_score']
corr_data = df[corr_columns].fillna(0)
corr_matrix = corr_data.corr()

plt.figure(figsize=(12, 10))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
ax = sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='coolwarm', center=0,
            square=True, linewidths=1.5, cbar_kws={"shrink": 0.8},
            fmt='.3f', annot_kws={"size": 11, "weight": "bold"}, 
            xticklabels=['Views', 'Likes', 'Shares', 'Subscribers', 'Engagement', 'Viral Score', 'Quality Score'],
            yticklabels=['Views', 'Likes', 'Shares', 'Subscribers', 'Engagement', 'Viral Score', 'Quality Score'],
            cbar=True, vmin=-1, vmax=1, edgecolor='#2c3e50')

plt.title('Correlation Matrix of Key YouTube Metrics', fontsize=15, fontweight='bold', pad=20)
plt.xticks(rotation=45, ha='right', fontsize=11, fontweight='bold')
plt.yticks(rotation=0, fontsize=11, fontweight='bold')
ax.set_facecolor('#ecf0f1')
plt.tight_layout()
plt.savefig('correlation_heatmap.png', dpi=300, bbox_inches='tight', facecolor='white', edgecolor='none')
plt.close()
print("✓ Correlation heatmap saved as 'correlation_heatmap.png'")

# ========== Print Summary Statistics ==========
print("\n" + "="*80)
print("ENHANCED YOUTUBE ANALYTICS - 2025-2026 WORLD TOP VIDEOS")
print("="*80)

print(f"\nOverall Statistics:")
print(f"   • Total Videos Analyzed: {len(df):,}")
print(f"   • Total Views: {df['views'].sum():,}")
print(f"   • Total Likes: {df['likes'].sum():,}")
print(f"   • Total Dislikes: {df['dislikes'].sum():,}")
print(f"   • Total Shares: {df['shares'].sum():,}")
print(f"   • Total Comments: {df['comment_count'].sum():,}")
print(f"   • Total Subscribers: {df['subscriber_count'].sum():,}")
print(f"   • Average Engagement Rate: {df['engagement_rate'].mean()*100:.2f}%")
print(f"   • Average Viral Score: {df['viral_score'].mean():.2f}")
print(f"   • Average Content Quality Score: {df['content_quality_score'].mean():.2f}")

print(f"\nTop Performers:")
most_viewed = df.loc[df['views'].idxmax()]
print(f"   • Most Viewed Video: {most_viewed['title'][:50]}...")
print(f"     Views: {most_viewed['views']:,}")

most_liked = df.loc[df['likes'].idxmax()]
print(f"   • Most Liked Video: {most_liked['title'][:50]}...")
print(f"     Likes: {most_liked['likes']:,}")

most_shared = df.loc[df['shares'].idxmax()]
print(f"   • Most Shared Video: {most_shared['title'][:50]}...")
print(f"     Shares: {most_shared['shares']:,}")

highest_viral = df.loc[df['viral_score'].idxmax()]
print(f"   • Highest Viral Score: {highest_viral['title'][:50]}...")
print(f"     Viral Score: {highest_viral['viral_score']:.2f}")

# Distribution percentiles
percentiles = [25, 50, 75, 90]
print(f"\nViews Distribution Percentiles:")
for p in percentiles:
    val = np.percentile(df['views'], p)
    print(f"   • {p}th percentile: {val:,.0f} views ({val/1e9:.2f}B)")

print(f"\n🎯 All visualizations completed! Generated PNG files:")
print("   ✨ video_distributions.png")
print("   ✨ engagement_quality_analysis.png")
print("   ✨ top_performers_visualizations.png")
print("   ✨ category_analysis_visualizations.png")
print("   ✨ correlation_heatmap.png")

print("\n✅ Enhanced YouTube analytics completed successfully!")
