# Quick Start Guide 🚀

Get the Music Recommendation System up and running in 5 minutes!

## Prerequisites

- Python 3.8+
- Google AI Studio API key ([Get it here](https://makersuite.google.com/app/apikey))

## Installation Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Key

Create a `.env` file in the project root:

```bash
echo "GOOGLE_AI_API_KEY=your_api_key_here" > .env
```

Or create it manually:
```
GOOGLE_AI_API_KEY=your_api_key_here
```

### 3. Generate Dataset (First Time Only)

```bash
python -c "
from dataset_generator import MusicDatasetGenerator
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GOOGLE_AI_API_KEY')
generator = MusicDatasetGenerator(api_key=api_key)
dataset = generator.generate_full_dataset(num_users=50, num_artists=100, interactions_per_user=20)
generator.save_dataset(dataset)
"
```

Or use the convenient run script:

```bash
python run.py
```

This will:
- Check your environment
- Generate dataset if needed
- Start the API server

### 4. Start the Server

```bash
python main.py
```

Or:
```bash
uvicorn main:app --reload
```

### 5. Test the API

Open your browser and visit:
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

Or use curl:

```bash
# Get recommendations for user 1
curl "http://localhost:8000/recommendations/1?top_k=5"

# Check health
curl "http://localhost:8000/health"

# Get statistics
curl "http://localhost:8000/stats"
```

## Using the API

### Get Recommendations

**Via Browser/Interactive Docs:**
1. Go to http://localhost:8000/docs
2. Click on `/recommendations/{user_id}`
3. Click "Try it out"
4. Enter user_id (e.g., 1)
5. Set top_k (e.g., 10)
6. Set method (hybrid, collaborative, content, or popular)
7. Click "Execute"

**Via cURL:**
```bash
curl "http://localhost:8000/recommendations/1?top_k=10&method=hybrid"
```

**Via Python:**
```python
import requests

response = requests.get(
    "http://localhost:8000/recommendations/1",
    params={"top_k": 10, "method": "hybrid"}
)
print(response.json())
```

### Generate New Dataset

Via API:
```bash
curl -X POST "http://localhost:8000/generate-dataset" \
  -H "Content-Type: application/json" \
  -d '{
    "num_users": 50,
    "num_artists": 100,
    "interactions_per_user": 20
  }'
```

## Troubleshooting

### Issue: "GOOGLE_AI_API_KEY not set"
**Solution**: Create a `.env` file with your API key (see step 2)

### Issue: "Model not trained"
**Solution**: Generate a dataset first (see step 3)

### Issue: Port 8000 already in use
**Solution**: 
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9

# Or use a different port
uvicorn main:app --port 8001
```

### Issue: Import errors
**Solution**: Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Next Steps

- 📚 Read the full [README.md](README.md)
- 📖 Check [API Documentation](API_DOCUMENTATION.md)
- 🚀 See [Deployment Guide](DEPLOYMENT.md) for production setup

## Quick Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/recommendations/{user_id}` | GET | Get recommendations |
| `/generate-dataset` | POST | Generate dataset |
| `/artists/{artist_id}` | GET | Get artist info |
| `/users/{user_id}` | GET | Get user info |
| `/stats` | GET | Get statistics |
| `/docs` | GET | Interactive API docs |

## Example Response

```json
{
  "user_id": 1,
  "recommendations": [
    {
      "artistID": 42,
      "name": "The Beatles",
      "genre": "Rock",
      "score": 0.85,
      "method": "hybrid"
    }
  ],
  "method": "hybrid",
  "count": 10
}
```

Happy recommending! 🎵

