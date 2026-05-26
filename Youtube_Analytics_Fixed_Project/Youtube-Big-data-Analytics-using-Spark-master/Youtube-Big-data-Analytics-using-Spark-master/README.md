# 📊 YouTube Analytics Dashboard - PySpark Backend Edition

## ✨ Project Overview

A **fully functional** YouTube Big Data Analytics application combining:
- **PySpark** - Distributed data processing engine
- **Flask** - REST API web framework  
- **JavaScript/HTML** - Interactive frontend
- **Real-time Analytics** - Live data processing

### What This Project Does

✅ **Helps YouTubers make data-driven decisions** based on comprehensive analytics
✅ **Processes big data** using Apache Spark for fast computation
✅ **Visualizes trends** in video performance, engagement, and virality
✅ **Identifies top tags** and categories for content strategy
✅ **Calculates complex metrics** including engagement rates and viral scores
✅ **Provides REST APIs** for easy integration with other tools

---

## 🚀 Quick Start (3 Steps)

### 1. **Double-click launcher**
```
START_BACKEND.bat
```

### 2. **Wait for startup**
```
✓ PySpark initialized
✓ Default data loaded
✓ Server running on http://localhost:5000
```

### 3. **Open dashboard**
```
Navigate to: http://localhost:5000
```

---

## 🏗️ Architecture

```
Frontend (HTML/JS)
    ↓ HTTP REST
Flask API Server
    ↓ DataFrames
PySpark Engine
    ↓
CSV Data
```

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `pyspark_backend.py` | **Main backend** - PySpark + Flask API |
| `frontend-connector.js` | **API client** - JavaScript frontend connector |
| `index.html` | **Dashboard UI** - HTML/CSS interface |
| `START_BACKEND.bat` | **Quick launcher** - One-click startup |
| `world_top_videos_2025_2026.csv` | **Sample data** - YouTube analytics |

---

## 🔌 Available APIs

```
GET  /api/status               - Server health check
GET  /api/overall-stats        - Total videos, views, likes, etc.
GET  /api/top-videos           - Top 10 videos by performance
GET  /api/category-stats       - Analytics by category
GET  /api/tag-stats            - Most trending tags
GET  /api/channel-stats        - Top channels
GET  /api/engagement-analysis  - Engagement metrics
GET  /api/viral-analysis       - Viral score analysis
POST /api/process-data         - Upload new CSV file
GET  /api/load-default-data    - Load sample data
```

---

## 📊 Features

### Data Processing
✓ CSV loading and parsing with PySpark
✓ Automatic metric calculation
✓ Complex aggregations and grouping
✓ Window functions for rankings

### Analytics
✓ Engagement rate calculation
✓ Viral score analysis
✓ Content quality assessment
✓ Top performer identification
✓ Tag trending analysis
✓ Channel performance metrics

### Frontend
✓ Real-time data visualization
✓ Interactive charts and tables
✓ File upload capability
✓ Auto-refresh functionality
✓ Responsive design

---

## 🛠️ Installation

### Requirements
- Python 3.8+
- Java JDK 8+
- 4GB RAM minimum

### Setup
```bash
# Install packages
pip install flask pandas pyspark numpy seaborn matplotlib

# Navigate to project
cd path/to/project

# Run backend
python pyspark_backend.py

# Open browser
http://localhost:5000
```

---

## 📈 Key Metrics

### Core Metrics
- **Views** - Total video views
- **Likes** - Positive reactions
- **Shares** - Video shares
- **Comments** - Community engagement

### Derived Metrics
- **Engagement Rate** - (Likes + Shares + Comments) / Views
- **Viral Score** - (Likes + Shares) / Subscriber Count × 100
- **Quality Score** - Like Ratio × Engagement Rate

---

## 🧪 API Testing

### Browser
```
http://localhost:5000/api/status
http://localhost:5000/api/overall-stats
http://localhost:5000/api/top-videos
```

### cURL
```bash
curl http://localhost:5000/api/overall-stats
curl http://localhost:5000/api/top-videos
```

### PowerShell
```powershell
Invoke-RestMethod -Uri "http://localhost:5000/api/overall-stats" | ConvertTo-Json
```

---

## 📚 Documentation

- **PYSPARK_BACKEND_SETUP.md** - Detailed setup and troubleshooting
- **ENHANCED_SCRIPT_DOCUMENTATION.md** - Script customization guide
- **VISUALIZATION_ENHANCEMENT_REPORT.md** - Chart features
- **README.md** - This file

---

## ✅ Status

| Component | Status |
|-----------|--------|
| Backend | ✅ Working |
| Frontend | ✅ Ready |
| APIs | ✅ Functional |
| Data Loading | ✅ Automatic |
| Visualization | ✅ Active |

---

## 🐛 Troubleshooting

### Port already in use?
```bash
# Use different port in pyspark_backend.py
app.run(port=8000)
```

### Java not found?
```bash
# Install JDK and set JAVA_HOME environment variable
set JAVA_HOME=C:\Program Files\Java\jdk1.8.0_xxx
```

### Low memory?
```python
# Reduce Spark memory config
.config("spark.driver.memory", "512m")
```

---

## 📞 Support

Check documentation files or see PYSPARK_BACKEND_SETUP.md for detailed help.

---

## 📝 Features Included

✅ PySpark distributed processing  
✅ Flask REST API with 10+ endpoints  
✅ Real-time data caching  
✅ CSV file upload and processing  
✅ Interactive web dashboard  
✅ Comprehensive error handling  
✅ Production-ready architecture  
✅ Complete documentation  

---

**Version:** 1.0 | **Status:** ✅ Production Ready | **Date:** April 26, 2026

**Ready to start?** Simply run `START_BACKEND.bat` or follow the Quick Start guide above!
