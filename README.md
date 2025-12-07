# Music Recommendation System 🎵

A complete music recommendation system built with FastAPI, using LLM-powered dataset generation via Google AI Studio API, and implementing multiple recommendation algorithms.

## Features

- 🤖 **LLM-Powered Dataset Generation**: Generate synthetic music datasets using Google AI Studio (Gemini)
- 🎯 **Multiple Recommendation Algorithms**:
  - Collaborative Filtering (SVD Matrix Factorization)
  - Content-Based Filtering
  - Hybrid Approach (combining both methods)
  - Popular Items
- 🚀 **FastAPI REST API**: Modern, async API with automatic documentation
- 📊 **Scalable Architecture**: Designed for production use

## Architecture

```
Recommend-Proyect/
├── main.py                  # FastAPI application
├── recommendation_engine.py # Recommendation algorithms
├── dataset_generator.py     # LLM-powered dataset generation
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── docs/                  # Documentation
```

## Installation

### Prerequisites

- Python 3.8+
- Google AI Studio API key ([Get it here](https://makersuite.google.com/app/apikey))

### Setup

1. Clone or navigate to the project directory:
```bash
cd Recommend-Proyect
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
# Create .env file
echo "GOOGLE_AI_API_KEY=your_api_key_here" > .env
```

Or create a `.env` file manually:
```
GOOGLE_AI_API_KEY=your_api_key_here
```

## Usage

### 1. Generate Dataset

First, generate a synthetic dataset using Google AI Studio API:

```python
from dataset_generator import MusicDatasetGenerator

generator = MusicDatasetGenerator(api_key="your_api_key")
dataset = generator.generate_full_dataset(
    num_users=50,
    num_artists=100,
    interactions_per_user=20
)
generator.save_dataset(dataset)
```

Or use the API endpoint (after starting the server):

```bash
curl -X POST "http://localhost:8000/generate-dataset" \
  -H "Content-Type: application/json" \
  -d '{
    "num_users": 50,
    "num_artists": 100,
    "interactions_per_user": 20
  }'
```

### 2. Start the FastAPI Server

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at:
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc

### 3. Get Recommendations

#### Using the API:

```bash
# Get hybrid recommendations
curl "http://localhost:8000/recommendations/1?top_k=10&method=hybrid"

# Get collaborative filtering recommendations
curl "http://localhost:8000/recommendations/1?top_k=10&method=collaborative"

# Get content-based recommendations
curl "http://localhost:8000/recommendations/1?top_k=10&method=content"

# Get popular recommendations
curl "http://localhost:8000/recommendations/1?top_k=10&method=popular"
```

#### Using Python:

```python
import requests

response = requests.get(
    "http://localhost:8000/recommendations/1",
    params={"top_k": 10, "method": "hybrid"}
)
recommendations = response.json()
print(recommendations)
```

## API Endpoints

### Core Endpoints

- `GET /` - Root endpoint with API information
- `GET /health` - Health check
- `GET /stats` - Dataset statistics

### Recommendation Endpoints

- `GET /recommendations/{user_id}` - Get recommendations for a user
  - Query parameters:
    - `top_k` (int): Number of recommendations (1-50, default: 10)
    - `method` (str): Recommendation method (hybrid, collaborative, content, popular)

### Dataset Endpoints

- `POST /generate-dataset` - Generate synthetic dataset
  - Body:
    ```json
    {
      "num_users": 50,
      "num_artists": 100,
      "interactions_per_user": 20
    }
    ```

### Information Endpoints

- `GET /artists/{artist_id}` - Get artist information
- `GET /users/{user_id}` - Get user information

## Recommendation Methods

### 1. Hybrid (Default)
Combines collaborative filtering and content-based filtering with weighted scores.

### 2. Collaborative Filtering
Uses SVD matrix factorization to find users with similar preferences.

### 3. Content-Based
Recommends artists based on genre preferences from user's listening history.

### 4. Popular
Recommends the most popular artists based on interaction counts.

## Configuration

Edit `config.py` or set environment variables:

- `GOOGLE_AI_API_KEY`: Google AI Studio API key
- `API_HOST`: API host (default: 0.0.0.0)
- `API_PORT`: API port (default: 8000)
- `SVD_N_COMPONENTS`: Number of latent factors (default: 50)
- `COLLABORATIVE_WEIGHT`: Weight for collaborative filtering in hybrid method (default: 0.7)

## Project Structure

```
Recommend-Proyect/
├── main.py                  # FastAPI application and endpoints
├── recommendation_engine.py # Recommendation algorithms implementation
├── dataset_generator.py     # LLM-powered dataset generation
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .env                    # Environment variables (create this)
├── data/                   # Generated datasets (created automatically)
│   ├── artists.csv
│   ├── users.csv
│   ├── user_artists.csv
│   └── tags.csv
└── models/                 # Trained models (created automatically)
    └── recommendation_model.pkl
```

## Examples

See the interactive API documentation at http://localhost:8000/docs for more examples and to test the API directly.

## Development

### Running Tests

```bash
# Install development dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Structure

- `main.py`: FastAPI routes and API logic
- `recommendation_engine.py`: Core recommendation algorithms
- `dataset_generator.py`: LLM integration for dataset generation

## Troubleshooting

### Issue: "GOOGLE_AI_API_KEY not set"
**Solution**: Create a `.env` file with your API key or set it as an environment variable.

### Issue: "Model not trained"
**Solution**: Generate a dataset first using the `/generate-dataset` endpoint.

### Issue: Rate limiting from Google AI Studio
**Solution**: The generator includes rate limiting. For large datasets, consider generating in smaller batches or using cached data.

## License

MIT License

## Author

Music Recommendation System - Built with FastAPI and Google AI Studio

