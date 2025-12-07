# Deployment Guide - Music Recommendation System 🚀

This guide covers deploying the Music Recommendation System to production.

## Table of Contents

1. [Local Development Setup](#local-development-setup)
2. [Docker Deployment](#docker-deployment)
3. [Cloud Deployment](#cloud-deployment)
4. [Environment Configuration](#environment-configuration)
5. [Scaling and Performance](#scaling-and-performance)
6. [Monitoring and Logging](#monitoring-and-logging)

## Local Development Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Google AI Studio API key

### Step-by-Step Setup

1. **Clone and Navigate to Project**
   ```bash
   cd Recommend-Proyect
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # OR
   venv\Scripts\activate  # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**
   ```bash
   # Create .env file
   echo "GOOGLE_AI_API_KEY=your_key_here" > .env
   ```

5. **Generate Initial Dataset**
   ```bash
   python -c "from dataset_generator import MusicDatasetGenerator; import os; gen = MusicDatasetGenerator(os.getenv('GOOGLE_AI_API_KEY')); dataset = gen.generate_full_dataset(50, 100, 20); gen.save_dataset(dataset)"
   ```

6. **Start the Server**
   ```bash
   python main.py
   ```

## Docker Deployment

### Dockerfile

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data models

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  music-recommendation-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - GOOGLE_AI_API_KEY=${GOOGLE_AI_API_KEY}
      - API_HOST=0.0.0.0
      - API_PORT=8000
    volumes:
      - ./data:/app/data
      - ./models:/app/models
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### Build and Run

```bash
# Build image
docker build -t music-recommendation-api .

# Run with docker-compose
docker-compose up -d

# Or run directly
docker run -d \
  -p 8000:8000 \
  -e GOOGLE_AI_API_KEY=your_key \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  music-recommendation-api
```

## Cloud Deployment

### Heroku

1. **Create `Procfile`**:
   ```
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

2. **Create `runtime.txt`**:
   ```
   python-3.11.0
   ```

3. **Deploy**:
   ```bash
   heroku create music-recommendation-api
   heroku config:set GOOGLE_AI_API_KEY=your_key
   git push heroku main
   ```

### Google Cloud Run

1. **Build and Push Container**:
   ```bash
   gcloud builds submit --tag gcr.io/PROJECT_ID/music-recommendation-api
   ```

2. **Deploy**:
   ```bash
   gcloud run deploy music-recommendation-api \
     --image gcr.io/PROJECT_ID/music-recommendation-api \
     --platform managed \
     --region us-central1 \
     --set-env-vars GOOGLE_AI_API_KEY=your_key \
     --allow-unauthenticated
   ```

### AWS Elastic Beanstalk

1. **Create `.ebextensions/python.config`**:
   ```yaml
   option_settings:
     aws:elasticbeanstalk:container:python:
       WSGIPath: main:app
   ```

2. **Initialize and Deploy**:
   ```bash
   eb init -p python-3.11 music-recommendation-api
   eb create music-recommendation-env
   eb setenv GOOGLE_AI_API_KEY=your_key
   eb deploy
   ```

### Azure App Service

1. **Install Azure CLI and Login**:
   ```bash
   az login
   az account set --subscription SUBSCRIPTION_ID
   ```

2. **Create and Deploy**:
   ```bash
   az webapp up --name music-recommendation-api \
     --resource-group RESOURCE_GROUP \
     --runtime "PYTHON:3.11" \
     --location eastus
   
   az webapp config appsettings set \
     --name music-recommendation-api \
     --resource-group RESOURCE_GROUP \
     --settings GOOGLE_AI_API_KEY=your_key
   ```

## Environment Configuration

### Required Environment Variables

- `GOOGLE_AI_API_KEY`: Google AI Studio API key (required for dataset generation)

### Optional Environment Variables

- `API_HOST`: API host (default: 0.0.0.0)
- `API_PORT`: API port (default: 8000)
- `DATA_DIR`: Data directory path (default: data)
- `MODELS_DIR`: Models directory path (default: models)
- `SVD_N_COMPONENTS`: SVD components (default: 50)
- `COLLABORATIVE_WEIGHT`: Hybrid method weight (default: 0.7)

### Production Best Practices

1. **Use Environment Variables**: Never hardcode secrets
2. **Use Secrets Management**: Use services like AWS Secrets Manager, Azure Key Vault, or HashiCorp Vault
3. **Enable HTTPS**: Use reverse proxy (nginx) or load balancer with SSL
4. **Set Up Logging**: Configure structured logging
5. **Monitor Resources**: Set up CPU, memory, and disk monitoring

## Scaling and Performance

### Horizontal Scaling

Use a load balancer with multiple instances:

```bash
# Run multiple instances
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

Or use gunicorn with uvicorn workers:

```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Caching

Implement Redis caching for recommendations:

```python
# Add to requirements.txt
# redis==5.0.1
# fastapi-cache2[redis]==0.2.1

from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
import redis

redis_client = redis.from_url("redis://localhost")
FastAPICache.init(RedisBackend(redis_client), prefix="music-rec")
```

### Database

For production, use a proper database instead of CSV files:

- PostgreSQL with SQLAlchemy
- MongoDB for flexible schema
- Redis for caching

## Monitoring and Logging

### Application Logging

Configure structured logging:

```python
import logging
from logging.config import dictConfig

LOG_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        },
    },
    "handlers": {
        "default": {
            "formatter": "default",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["default"],
    },
}

dictConfig(LOG_CONFIG)
logger = logging.getLogger(__name__)
```

### Health Checks

The API includes a `/health` endpoint for monitoring:

```bash
curl http://localhost:8000/health
```

### Metrics

Add Prometheus metrics:

```bash
pip install prometheus-fastapi-instrumentator
```

```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app)
```

## Security Considerations

1. **API Key Protection**: Store API keys securely
2. **Rate Limiting**: Implement rate limiting for API endpoints
3. **CORS**: Configure CORS properly for production
4. **Input Validation**: All inputs are validated via Pydantic
5. **HTTPS**: Always use HTTPS in production

## Troubleshooting

### Common Issues

1. **Port Already in Use**
   ```bash
   # Find and kill process
   lsof -ti:8000 | xargs kill -9
   ```

2. **Out of Memory**
   - Reduce dataset size
   - Use fewer SVD components
   - Implement model caching

3. **Slow Recommendations**
   - Enable caching
   - Reduce number of recommendations
   - Optimize matrix operations

## Support

For issues and questions, please refer to the main README.md or open an issue in the project repository.

