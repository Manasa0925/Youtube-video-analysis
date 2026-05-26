/**
 * YouTube Analytics Frontend - JavaScript
 * Connects with PySpark Backend APIs
 * Provides real-time data visualization and interaction
 */

// ============================================================================
// Configuration
// ============================================================================

const API_BASE = 'http://localhost:5001/api';
const REFRESH_INTERVAL = 30000; // 30 seconds

let globalData = {
    overallStats: null,
    topVideos: null,
    categoryStats: null,
    tagStats: null,
    channelStats: null,
    engagementAnalysis: null,
    viralAnalysis: null,
    qualityAnalysis: null
};

// ============================================================================
// Initialize Frontend
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('📊 YouTube Analytics Dashboard - Starting...');
    initializeDashboard();
});

function initializeDashboard() {
    // Check server status
    checkServerStatus();
    
    // Set up event listeners
    setupEventListeners();
    
    // Load data
    loadAllAnalytics();
    
    // Auto-refresh
    setInterval(loadAllAnalytics, REFRESH_INTERVAL);
}

// ============================================================================
// Event Listeners
// ============================================================================

function setupEventListeners() {
    // File upload
    const fileInput = document.getElementById('csvFileInput');
    if (fileInput) {
        fileInput.addEventListener('change', handleFileUpload);
    }
    
    // Load default data button
    const loadDefaultBtn = document.getElementById('loadDefaultBtn');
    if (loadDefaultBtn) {
        loadDefaultBtn.addEventListener('click', loadDefaultData);
    }
    
    // Tabs
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.addEventListener('click', handleTabChange);
    });
}

// ============================================================================
// API Communication
// ============================================================================

async function fetchAPI(endpoint) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return await response.json();
    } catch (error) {
        console.error(`✗ Error fetching ${endpoint}:`, error);
        showError(`Failed to fetch ${endpoint}`);
        return null;
    }
}

async function checkServerStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();
        
        if (data.status === 'online') {
            console.log('✓ Server is online');
            updateStatusIndicator('online');
            return true;
        } else {
            console.warn('⚠ Server status check failed');
            updateStatusIndicator('offline');
            return false;
        }
    } catch (error) {
        console.error('✗ Cannot connect to server:', error);
        updateStatusIndicator('offline');
        return false;
    }
}

function updateStatusIndicator(status) {
    const indicator = document.getElementById('statusIndicator');
    if (indicator) {
        indicator.className = `status-indicator ${status}`;
        indicator.title = `Server: ${status}`;
    }
}

// ============================================================================
// Load Analytics Data
// ============================================================================

async function loadAllAnalytics() {
    try {
        showLoadingIndicator(true);
        
        // Load all data in parallel
        const [overallStats, topVideos, categoryStats, tagStats, channelStats, 
               engagementAnalysis, viralAnalysis, qualityAnalysis] = await Promise.all([
            fetchAPI('/overall-stats'),
            fetchAPI('/top-videos'),
            fetchAPI('/category-stats'),
            fetchAPI('/tag-stats'),
            fetchAPI('/channel-stats'),
            fetchAPI('/engagement-analysis'),
            fetchAPI('/viral-analysis'),
            fetchAPI('/quality-analysis')
        ]);
        
        // Cache data
        if (overallStats?.data) globalData.overallStats = overallStats.data;
        if (topVideos?.data) globalData.topVideos = topVideos.data;
        if (categoryStats?.data) globalData.categoryStats = categoryStats.data;
        if (tagStats?.data) globalData.tagStats = tagStats.data;
        if (channelStats?.data) globalData.channelStats = channelStats.data;
        if (engagementAnalysis?.data) globalData.engagementAnalysis = engagementAnalysis.data;
        if (viralAnalysis?.data) globalData.viralAnalysis = viralAnalysis.data;
        if (qualityAnalysis?.data) globalData.qualityAnalysis = qualityAnalysis.data;
        
        // Render visualizations
        if (globalData.overallStats) renderOverallStats();
        if (globalData.topVideos) renderTopVideos();
        if (globalData.categoryStats) renderCategoryStats();
        if (globalData.tagStats) renderTagStats();
        if (globalData.channelStats) renderChannelStats();
        if (globalData.engagementAnalysis) renderEngagementAnalysis();
        if (globalData.viralAnalysis) renderViralAnalysis();
        if (globalData.qualityAnalysis) renderQualityAnalysis();
        
        showLoadingIndicator(false);
        showSuccess('Data loaded successfully ✓');
        console.log('✓ All analytics loaded');
        
    } catch (error) {
        console.error('✗ Error loading analytics:', error);
        showLoadingIndicator(false);
    }
}

async function loadDefaultData() {
    try {
        showLoadingIndicator(true);
        const response = await fetch(`${API_BASE}/load-default-data`);
        const data = await response.json();
        
        if (data.status === 'success') {
            showSuccess(`✓ Loaded ${data.videos} videos from default data`);
            await loadAllAnalytics();
        } else {
            showError(data.error || 'Failed to load default data');
        }
    } catch (error) {
        console.error('✗ Error:', error);
        showError('Failed to load default data');
    }
}

// ============================================================================
// File Upload Handler
// ============================================================================

async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    try {
        showLoadingIndicator(true);
        
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${API_BASE}/process-data`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            showSuccess('✓ File uploaded and processed successfully');
            await loadAllAnalytics();
        } else {
            showError(data.error || 'Upload failed');
        }
    } catch (error) {
        console.error('✗ Upload error:', error);
        showError('Failed to upload file');
    }
}

// ============================================================================
// Render Functions
// ============================================================================

function renderOverallStats() {
    const stats = globalData.overallStats;
    if (!stats) return;
    
    const container = document.getElementById('overallStatsContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Videos</h3>
                <p class="stat-value">${formatNumber(stats.total_videos)}</p>
            </div>
            <div class="stat-card">
                <h3>Total Views</h3>
                <p class="stat-value">${formatBytes(stats.total_views)}</p>
            </div>
            <div class="stat-card">
                <h3>Total Likes</h3>
                <p class="stat-value">${formatNumber(stats.total_likes)}</p>
            </div>
            <div class="stat-card">
                <h3>Total Shares</h3>
                <p class="stat-value">${formatNumber(stats.total_shares)}</p>
            </div>
            <div class="stat-card">
                <h3>Avg Engagement</h3>
                <p class="stat-value">${(stats.avg_engagement_rate).toFixed(2)}%</p>
            </div>
            <div class="stat-card">
                <h3>Avg Viral Score</h3>
                <p class="stat-value">${(stats.avg_viral_score).toFixed(1)}</p>
            </div>
            <div class="stat-card">
                <h3>Total Comments</h3>
                <p class="stat-value">${formatNumber(stats.total_comments)}</p>
            </div>
            <div class="stat-card">
                <h3>Avg Quality</h3>
                <p class="stat-value">${(stats.avg_quality_score).toFixed(2)}</p>
            </div>
        </div>
    `;
}

function renderTopVideos() {
    const videos = globalData.topVideos;
    if (!videos || videos.length === 0) return;
    
    const container = document.getElementById('topVideosContainer');
    if (!container) return;
    
    container.innerHTML = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Rank</th>
                    <th>Title</th>
                    <th>Views</th>
                    <th>Likes</th>
                    <th>Engagement</th>
                    <th>Viral Score</th>
                </tr>
            </thead>
            <tbody>
                ${videos.slice(0, 10).map(video => `
                    <tr>
                        <td>${video.rank}</td>
                        <td>${video.title}</td>
                        <td>${formatNumber(video.views)}</td>
                        <td>${formatNumber(video.likes)}</td>
                        <td>${video.engagement_rate.toFixed(2)}%</td>
                        <td>${video.viral_score.toFixed(1)}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

function renderCategoryStats() {
    const categories = globalData.categoryStats;
    if (!categories || categories.length === 0) return;
    
    const container = document.getElementById('categoryStatsContainer');
    if (!container) return;
    
    const ctx = container.getContext ? container : document.createElement('canvas');
    
    const labels = categories.map(c => `Cat ${c.category_id}`);
    const viewsData = categories.map(c => c.total_views / 1e9);
    
    renderChart(container, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Total Views (Billions)',
                data: viewsData,
                backgroundColor: 'rgba(54, 162, 235, 0.7)',
                borderColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            plugins: {
                title: { display: true, text: 'Views by Category' }
            },
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

function renderTagStats() {
    const tags = globalData.tagStats;
    if (!tags || tags.length === 0) return;
    
    const container = document.getElementById('tagStatsContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="tag-cloud">
            ${tags.slice(0, 15).map(tag => `
                <div class="tag-item" style="font-size: ${Math.min(1 + tag.video_count * 0.1, 2)}em">
                    <span>${tag.tag}</span>
                    <small>${tag.video_count} videos</small>
                </div>
            `).join('')}
        </div>
    `;
}

function renderChannelStats() {
    const channels = globalData.channelStats;
    if (!channels || channels.length === 0) return;
    
    const container = document.getElementById('channelStatsContainer');
    if (!container) return;
    
    container.innerHTML = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>Channel ID</th>
                    <th>Videos</th>
                    <th>Total Views</th>
                    <th>Avg Views</th>
                    <th>Avg Engagement</th>
                </tr>
            </thead>
            <tbody>
                ${channels.map(channel => `
                    <tr>
                        <td>${channel.channel_id}</td>
                        <td>${channel.video_count}</td>
                        <td>${formatNumber(channel.total_views)}</td>
                        <td>${formatNumber(channel.avg_views)}</td>
                        <td>${channel.avg_engagement_rate.toFixed(2)}%</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

function renderEngagementAnalysis() {
    const data = globalData.engagementAnalysis;
    if (!data) return;
    
    const container = document.getElementById('engagementContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="analysis-card">
            <h3>Engagement Rate Analysis</h3>
            <p>Average: ${data.avg.toFixed(2)}%</p>
            <div class="chart-placeholder">Engagement Distribution</div>
        </div>
    `;
}

function renderViralAnalysis() {
    const data = globalData.viralAnalysis;
    if (!data) return;
    
    const container = document.getElementById('viralContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="analysis-card">
            <h3>Viral Score Analysis</h3>
            <p>Average Viral Score: ${data.avg.toFixed(2)}</p>
            <div class="chart-placeholder">Viral Distribution</div>
        </div>
    `;
}

function renderQualityAnalysis() {
    const data = globalData.qualityAnalysis;
    if (!data) return;
    
    const container = document.getElementById('qualityContainer');
    if (!container) return;
    
    container.innerHTML = `
        <div class="analysis-card">
            <h3>Content Quality Analysis</h3>
            <p>Average Quality Score: ${data.avg.toFixed(2)}</p>
            <div class="chart-placeholder">Quality Distribution</div>
        </div>
    `;
}

// ============================================================================
// Chart Rendering Helper
// ============================================================================

let charts = {};

function renderChart(container, config) {
    // Create canvas if needed
    let canvas = container;
    if (!(canvas instanceof HTMLCanvasElement)) {
        canvas = document.createElement('canvas');
        container.innerHTML = '';
        container.appendChild(canvas);
    }
    
    // Destroy existing chart
    if (charts[container.id]) {
        charts[container.id].destroy();
    }
    
    // Create new chart
    if (typeof Chart !== 'undefined') {
        charts[container.id] = new Chart(canvas, config);
    }
}

// ============================================================================
// Tab Navigation
// ============================================================================

function handleTabChange(event) {
    const tabName = event.target.getAttribute('data-tab');
    
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.style.display = 'none';
    });
    
    // Remove active class
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    const tab = document.getElementById(`tab-${tabName}`);
    if (tab) {
        tab.style.display = 'block';
    }
    
    // Add active class
    event.target.classList.add('active');
}

// ============================================================================
// Utility Functions
// ============================================================================

function formatNumber(num) {
    if (!num) return '0';
    if (num >= 1e9) return (num / 1e9).toFixed(2) + 'B';
    if (num >= 1e6) return (num / 1e6).toFixed(2) + 'M';
    if (num >= 1e3) return (num / 1e3).toFixed(2) + 'K';
    return num.toString();
}

function formatBytes(bytes) {
    return formatNumber(bytes);
}

function showLoadingIndicator(show) {
    const indicator = document.getElementById('loadingIndicator');
    if (indicator) {
        indicator.style.display = show ? 'block' : 'none';
    }
}

function showSuccess(message) {
    console.log(`✓ ${message}`);
    showNotification(message, 'success');
}

function showError(message) {
    console.error(`✗ ${message}`);
    showNotification(message, 'error');
}

function showNotification(message, type) {
    const container = document.getElementById('notificationContainer');
    if (!container) return;
    
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    
    container.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 5000);
}

console.log('✓ Frontend JavaScript loaded successfully');
