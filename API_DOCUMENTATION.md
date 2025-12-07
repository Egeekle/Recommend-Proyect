# API Documentation - Music Recommendation System 📚

Complete API reference for the Music Recommendation System.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, no authentication is required. For production deployments, implement API keys or OAuth2.

## Endpoints

### Root Endpoint

#### `GET /`

Get API information and available endpoints.

**Response:**
```json
{
  "message": "Music Recommendation System API",
  "version": "1.0.0",
  "status": "running",
  "endpoints": {
    "docs": "/docs",
    "health": "/health",
    "recommendations": "/recommendations/{user_id}",
    "generate_dataset": "/generate-dataset"
  }
}
```

---

### Health Check

#### `GET /health`

Check API health status and model training status.

**Response:**
```json
{
  "status": "healthy",
  "model_trained": true
}
```

**Status Codes:**
- `200`: API is healthy

---

### Get Recommendations

#### `GET /recommendations/{user_id}`

Get music recommendations for a specific user.

**Path Parameters:**
- `user_id` (integer, required): User ID

**Query Parameters:**
- `top_k` (integer, optional): Number of recommendations (1-50, default: 10)
- `method` (string, optional): Recommendation method
  - `hybrid` (default): Combines collaborative and content-based
  - `collaborative`: Collaborative filtering only
  - `content`: Content-based filtering only
  - `popular`: Popular items

**Example Request:**
```bash
curl "http://localhost:8000/recommendations/1?top_k=10&method=hybrid"
```

**Response:**
```json
{
  "user_id": 1,
  "recommendations": [
    {
      "artistID": 42,
      "name": "Artist Name",
      "genre": "Rock",
      "score": 0.85,
      "method": "hybrid"
    },
    ...
  ],
  "method": "hybrid",
  "count": 10
}
```

**Status Codes:**
- `200`: Success
- `400`: Invalid parameters
- `503`: Model not trained
- `500`: Server error

---

### Generate Dataset

#### `POST /generate-dataset`

Generate a synthetic music dataset using Google AI Studio API.

**Request Body:**
```json
{
  "num_users": 50,
  "num_artists": 100,
  "interactions_per_user": 20
}
```

**Parameters:**
- `num_users` (integer, 10-1000): Number of users to generate
- `num_artists` (integer, 20-5000): Number of artists to generate
- `interactions_per_user` (integer, 5-100): Average interactions per user

**Example Request:**
```bash
curl -X POST "http://localhost:8000/generate-dataset" \
  -H "Content-Type: application/json" \
  -d '{
    "num_users": 50,
    "num_artists": 100,
    "interactions_per_user": 20
  }'
```

**Response:**
```json
{
  "status": "success",
  "message": "Dataset generated and model trained successfully",
  "statistics": {
    "users": 50,
    "artists": 100,
    "interactions": 1000,
    "tags": 30
  }
}
```

**Status Codes:**
- `200`: Dataset generated successfully
- `500`: Error generating dataset (check API key)

**Note:** This endpoint requires `GOOGLE_AI_API_KEY` environment variable.

---

### Get Artist Information

#### `GET /artists/{artist_id}`

Get detailed information about a specific artist.

**Path Parameters:**
- `artist_id` (integer, required): Artist ID

**Example Request:**
```bash
curl "http://localhost:8000/artists/42"
```

**Response:**
```json
{
  "artistID": 42,
  "name": "Artist Name",
  "genre": "Rock",
  "year_formed": 2000,
  "country": "USA",
  "popularity": 85
}
```

**Status Codes:**
- `200`: Success
- `404`: Artist not found
- `503`: Dataset not loaded

---

### Get User Information

#### `GET /users/{user_id}`

Get detailed information about a specific user.

**Path Parameters:**
- `user_id` (integer, required): User ID

**Example Request:**
```bash
curl "http://localhost:8000/users/1"
```

**Response:**
```json
{
  "userID": 1,
  "age": 25,
  "gender": "M",
  "country": "USA"
}
```

**Status Codes:**
- `200`: Success
- `404`: User not found
- `503`: Dataset not loaded

---

### Get Statistics

#### `GET /stats`

Get dataset and model statistics.

**Example Request:**
```bash
curl "http://localhost:8000/stats"
```

**Response:**
```json
{
  "artists": 100,
  "users": 50,
  "interactions": 1000,
  "model_trained": true,
  "matrix_density": 0.2
}
```

**Status Codes:**
- `200`: Success
- `503`: Dataset not loaded

---

## Data Models

### Recommendation

```json
{
  "artistID": 42,
  "name": "Artist Name",
  "genre": "Rock",
  "score": 0.85,
  "method": "hybrid"
}
```

### Artist

```json
{
  "artistID": 42,
  "name": "Artist Name",
  "genre": "Rock",
  "year_formed": 2000,
  "country": "USA",
  "popularity": 85
}
```

### User

```json
{
  "userID": 1,
  "age": 25,
  "gender": "M",
  "country": "USA"
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Error Codes

- `400 Bad Request`: Invalid request parameters
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error
- `503 Service Unavailable`: Service temporarily unavailable (e.g., model not trained)

---

## Rate Limiting

Currently, no rate limiting is implemented. For production, implement rate limiting:

- Per IP address
- Per API key
- Per endpoint

Example with slowapi:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/recommendations/{user_id}")
@limiter.limit("10/minute")
async def get_recommendations(...):
    ...
```

---

## Interactive Documentation

FastAPI provides interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Use these interfaces to:
- Explore all endpoints
- Test API calls directly
- View request/response schemas
- Generate client code

---

## Examples

### Python Client

```python
import requests

BASE_URL = "http://localhost:8000"

# Get recommendations
response = requests.get(
    f"{BASE_URL}/recommendations/1",
    params={"top_k": 10, "method": "hybrid"}
)
recommendations = response.json()
print(recommendations)

# Generate dataset
response = requests.post(
    f"{BASE_URL}/generate-dataset",
    json={
        "num_users": 50,
        "num_artists": 100,
        "interactions_per_user": 20
    }
)
result = response.json()
print(result)
```

### JavaScript/Node.js Client

```javascript
const axios = require('axios');

const BASE_URL = 'http://localhost:8000';

// Get recommendations
async function getRecommendations(userId, topK = 10, method = 'hybrid') {
  const response = await axios.get(
    `${BASE_URL}/recommendations/${userId}`,
    { params: { top_k: topK, method } }
  );
  return response.data;
}

// Usage
getRecommendations(1, 10, 'hybrid').then(console.log);
```

### cURL Examples

```bash
# Get hybrid recommendations
curl "http://localhost:8000/recommendations/1?top_k=10&method=hybrid"

# Get collaborative filtering recommendations
curl "http://localhost:8000/recommendations/1?method=collaborative"

# Get artist information
curl "http://localhost:8000/artists/42"

# Get dataset statistics
curl "http://localhost:8000/stats"

# Generate dataset
curl -X POST "http://localhost:8000/generate-dataset" \
  -H "Content-Type: application/json" \
  -d '{"num_users": 50, "num_artists": 100, "interactions_per_user": 20}'
```

---

## Best Practices

1. **Error Handling**: Always check status codes and handle errors appropriately
2. **Caching**: Cache recommendations for the same user to reduce load
3. **Pagination**: For large result sets, implement pagination
4. **Validation**: Validate all inputs before making API calls
5. **Retry Logic**: Implement retry logic for transient failures

---

## Support

For issues or questions:
- Check the interactive docs at `/docs`
- Review the main README.md
- Open an issue in the project repository

