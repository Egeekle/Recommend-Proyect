# Music Recommendation System - Complete Documentation Index 📚

Welcome to the Music Recommendation System! This is a complete, production-ready system for music recommendations using LLM-powered dataset generation and FastAPI.

## 📋 Quick Navigation

### Getting Started
- **[Quick Start Guide](QUICK_START.md)** - Get up and running in 5 minutes! ⚡
- **[README.md](README.md)** - Complete project documentation

### Documentation
- **[API Documentation](API_DOCUMENTATION.md)** - Complete API reference with examples
- **[Deployment Guide](DEPLOYMENT.md)** - Production deployment instructions
- **[Project Summary](PROJECT_SUMMARY.md)** - Technical overview and architecture

## 🎯 What is This Project?

A complete music recommendation system that:

✅ **Generates synthetic datasets** using Google AI Studio (Gemini) LLM  
✅ **Provides REST API** using FastAPI  
✅ **Implements multiple algorithms**: Collaborative Filtering, Content-Based, Hybrid  
✅ **Production-ready** with comprehensive documentation  

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up API Key
Create `.env` file:
```
GOOGLE_AI_API_KEY=your_api_key_here
```

### 3. Run the System
```bash
python run.py
```

That's it! The system will:
- Check your environment
- Generate dataset if needed
- Start the API server

Visit http://localhost:8000/docs to explore the API!

## 📁 Project Structure

```
Recommend-Proyect/
├── Core Application Files
│   ├── main.py                      # FastAPI application
│   ├── recommendation_engine.py     # Recommendation algorithms
│   ├── dataset_generator.py         # LLM dataset generation
│   ├── config.py                    # Configuration
│   ├── run.py                       # Quick start script
│   └── requirements.txt             # Dependencies
│
├── Documentation (Markdown Files)
│   ├── README.md                    # Main documentation
│   ├── QUICK_START.md              # Quick start guide
│   ├── API_DOCUMENTATION.md        # API reference
│   ├── DEPLOYMENT.md               # Deployment guide
│   ├── PROJECT_SUMMARY.md          # Technical overview
│   └── INDEX.md                    # This file
│
└── Runtime Directories (Auto-created)
    ├── data/                        # Generated datasets
    └── models/                      # Trained models
```

## 📚 Documentation Guide

### For Beginners
1. Start with **[QUICK_START.md](QUICK_START.md)** - Get running immediately
2. Then read **[README.md](README.md)** - Understand the full system

### For Developers
1. **[README.md](README.md)** - Setup and usage
2. **[API_DOCUMENTATION.md](API_DOCUMENTATION.md)** - API details
3. Review code comments in source files

### For DevOps/Deployment
1. **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment
2. **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Architecture overview

## 🎵 Key Features

### Dataset Generation
- Uses Google AI Studio (Gemini) to generate realistic music data
- Configurable dataset size
- Realistic user preferences based on demographics

### Recommendation Algorithms
- **Hybrid**: Best overall performance (default)
- **Collaborative Filtering**: User similarity-based
- **Content-Based**: Genre and feature-based
- **Popular Items**: Trending content

### API Features
- RESTful API with FastAPI
- Automatic documentation (Swagger/ReDoc)
- Request/response validation
- CORS support
- Health checks

## 🔧 Main Components

### 1. Dataset Generator (`dataset_generator.py`)
- Generates artists, users, interactions using LLM
- Uses Google AI Studio API
- Saves data to CSV files

### 2. Recommendation Engine (`recommendation_engine.py`)
- Implements multiple recommendation algorithms
- SVD matrix factorization
- Model persistence

### 3. FastAPI Application (`main.py`)
- REST API endpoints
- Request validation
- Error handling

## 📖 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info |
| `/health` | GET | Health check |
| `/recommendations/{user_id}` | GET | Get recommendations |
| `/generate-dataset` | POST | Generate dataset |
| `/artists/{artist_id}` | GET | Artist info |
| `/users/{user_id}` | GET | User info |
| `/stats` | GET | Statistics |
| `/docs` | GET | Interactive docs |

## 🛠️ Technology Stack

- **FastAPI** - Web framework
- **Google Generative AI** - LLM for dataset generation
- **scikit-learn** - Machine learning algorithms
- **Pandas/NumPy** - Data processing
- **Uvicorn** - ASGI server

## 📝 Example Usage

### Generate Dataset
```bash
curl -X POST "http://localhost:8000/generate-dataset" \
  -H "Content-Type: application/json" \
  -d '{"num_users": 50, "num_artists": 100, "interactions_per_user": 20}'
```

### Get Recommendations
```bash
curl "http://localhost:8000/recommendations/1?top_k=10&method=hybrid"
```

### Python Example
```python
import requests

response = requests.get(
    "http://localhost:8000/recommendations/1",
    params={"top_k": 10, "method": "hybrid"}
)
print(response.json())
```

## 🎯 Use Cases

- **Music Streaming Services** - Personalized recommendations
- **Research Projects** - Recommendation algorithm testing
- **Educational** - Learning recommendation systems
- **Prototyping** - Quick recommendation system MVP

## 📊 System Requirements

- Python 3.8+
- 2GB RAM (recommended)
- Internet connection (for Google AI Studio API)
- Google AI Studio API key

## 🔐 Configuration

All configuration is managed via:
- Environment variables (`.env` file)
- `config.py` for default values
- FastAPI settings

## 📦 Installation

```bash
# Clone or navigate to project
cd Recommend-Proyect

# Install dependencies
pip install -r requirements.txt

# Set up environment
echo "GOOGLE_AI_API_KEY=your_key" > .env

# Run
python run.py
```

## 🐛 Troubleshooting

### Common Issues

**"GOOGLE_AI_API_KEY not set"**
- Create `.env` file with your API key

**"Model not trained"**
- Generate dataset first using `/generate-dataset` endpoint

**Port already in use**
- Use different port: `uvicorn main:app --port 8001`

See individual documentation files for more details.

## 📞 Support

1. Check the documentation files
2. Review interactive API docs at `/docs`
3. Check code comments for implementation details

## 🎓 Learning Resources

This project demonstrates:
- REST API development with FastAPI
- Recommendation system algorithms
- LLM integration for data generation
- Production-ready application structure

## 🚀 Next Steps

1. **Try it out**: Follow [QUICK_START.md](QUICK_START.md)
2. **Explore API**: Visit http://localhost:8000/docs
3. **Read docs**: Check [README.md](README.md)
4. **Deploy**: Follow [DEPLOYMENT.md](DEPLOYMENT.md)

## 📄 File Descriptions

| File | Purpose |
|------|---------|
| `main.py` | FastAPI application and endpoints |
| `recommendation_engine.py` | Core recommendation algorithms |
| `dataset_generator.py` | LLM-powered dataset generation |
| `config.py` | Configuration management |
| `run.py` | Quick start script |
| `requirements.txt` | Python dependencies |
| `README.md` | Main documentation |
| `QUICK_START.md` | Quick start guide |
| `API_DOCUMENTATION.md` | Complete API reference |
| `DEPLOYMENT.md` | Deployment instructions |
| `PROJECT_SUMMARY.md` | Technical overview |

---

**Happy Coding! 🎵**

For the fastest start, go to **[QUICK_START.md](QUICK_START.md)**

