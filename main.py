"""
FastAPI Application for Music Recommendation System
"""

from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uvicorn
import os
import pandas as pd
from recommendation_engine import MusicRecommendationEngine
from dataset_generator import MusicDatasetGenerator

# Initialize FastAPI app
app = FastAPI(
    title="Music Recommendation System API",
    description="API for music recommendations using collaborative filtering and content-based methods",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global recommendation engine
recommendation_engine = MusicRecommendationEngine()


# Pydantic models
class RecommendationRequest(BaseModel):
    user_id: int = Field(..., description="User ID", example=1)
    top_k: int = Field(10, ge=1, le=50, description="Number of recommendations")
    method: str = Field("hybrid", description="Recommendation method: hybrid, collaborative, content, popular")


class RecommendationResponse(BaseModel):
    user_id: int
    recommendations: List[Dict]
    method: str
    count: int


class ArtistInfo(BaseModel):
    artistID: int
    name: str
    genre: Optional[str] = None
    year_formed: Optional[int] = None
    country: Optional[str] = None
    popularity: Optional[int] = None


class UserInfo(BaseModel):
    userID: int
    age: Optional[int] = None
    gender: Optional[str] = None
    country: Optional[str] = None


class DatasetGenerationRequest(BaseModel):
    num_users: int = Field(50, ge=10, le=1000, description="Number of users to generate")
    num_artists: int = Field(100, ge=20, le=5000, description="Number of artists to generate")
    interactions_per_user: int = Field(20, ge=5, le=100, description="Average interactions per user")


# Health check endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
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


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_trained": recommendation_engine.is_trained
    }


@app.on_event("startup")
async def startup_event():
    """Initialize recommendation engine on startup"""
    print("🚀 Starting Music Recommendation System...")
    
    # Try to load existing model
    if os.path.exists("models/recommendation_model.pkl"):
        try:
            recommendation_engine.load_model()
            recommendation_engine.load_data()
            print("✅ Loaded existing model")
        except Exception as e:
            print(f"⚠️ Could not load existing model: {e}")
            print("   Model will be trained on first request")
    else:
        # Try to load data if exists
        if os.path.exists("data/artists.csv"):
            try:
                recommendation_engine.load_data()
                recommendation_engine.create_user_item_matrix()
                recommendation_engine.train_svd_model()
                recommendation_engine.save_model()
                print("✅ Model trained from existing data")
            except Exception as e:
                print(f"⚠️ Could not load data: {e}")
                print("   Please generate dataset first using /generate-dataset")
        else:
            print("⚠️ No dataset found. Please generate dataset using /generate-dataset")


@app.get("/recommendations/{user_id}", response_model=RecommendationResponse)
async def get_recommendations(
    user_id: int = Path(..., description="User ID"),
    top_k: int = Query(10, ge=1, le=50, description="Number of recommendations"),
    method: str = Query("hybrid", description="Recommendation method: hybrid, collaborative, content, popular")
):
    """
    Get music recommendations for a user
    
    - **user_id**: User ID
    - **top_k**: Number of recommendations (1-50)
    - **method**: Recommendation method (hybrid, collaborative, content, popular)
    """
    if not recommendation_engine.is_trained:
        raise HTTPException(
            status_code=503,
            detail="Model not trained. Please generate dataset first using /generate-dataset endpoint"
        )
    
    try:
        if method == "collaborative":
            recommendations = recommendation_engine.get_recommendations_collaborative(user_id, top_k)
        elif method == "content":
            recommendations = recommendation_engine.get_recommendations_content_based(user_id, top_k)
        elif method == "popular":
            recommendations = recommendation_engine.get_popular_recommendations(top_k)
        elif method == "hybrid":
            recommendations = recommendation_engine.get_hybrid_recommendations(user_id, top_k)
        else:
            raise HTTPException(status_code=400, detail=f"Invalid method: {method}. Use: hybrid, collaborative, content, popular")
        
        return RecommendationResponse(
            user_id=user_id,
            recommendations=recommendations,
            method=method,
            count=len(recommendations)
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")


@app.post("/generate-dataset")
async def generate_dataset(request: DatasetGenerationRequest):
    """
    Generate synthetic music dataset using Google AI Studio API
    
    Requires GOOGLE_AI_API_KEY environment variable to be set
    """
    api_key = os.getenv("GOOGLE_AI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_AI_API_KEY environment variable not set. Please set it to use Google AI Studio API."
        )
    
    try:
        generator = MusicDatasetGenerator(api_key=api_key)
        dataset = generator.generate_full_dataset(
            num_users=request.num_users,
            num_artists=request.num_artists,
            interactions_per_user=request.interactions_per_user
        )
        generator.save_dataset(dataset)
        
        # Train model on new dataset
        recommendation_engine.load_data()
        recommendation_engine.create_user_item_matrix()
        recommendation_engine.train_svd_model()
        recommendation_engine.save_model()
        
        return {
            "status": "success",
            "message": "Dataset generated and model trained successfully",
            "statistics": {
                "users": len(dataset['users']),
                "artists": len(dataset['artists']),
                "interactions": len(dataset['interactions']),
                "tags": len(dataset['tags'])
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating dataset: {str(e)}")


@app.get("/artists/{artist_id}", response_model=ArtistInfo)
async def get_artist_info(artist_id: int = Path(..., description="Artist ID")):
    """Get information about a specific artist"""
    if recommendation_engine.artists_df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")
    
    artist_info = recommendation_engine.artists_df[
        recommendation_engine.artists_df['artistID'] == artist_id
    ]
    
    if len(artist_info) == 0:
        raise HTTPException(status_code=404, detail=f"Artist {artist_id} not found")
    
    artist = artist_info.iloc[0]
    return ArtistInfo(
        artistID=int(artist['artistID']),
        name=artist['name'],
        genre=artist.get('genre'),
        year_formed=int(artist.get('year_formed', 0)) if pd.notna(artist.get('year_formed')) else None,
        country=artist.get('country'),
        popularity=int(artist.get('popularity', 0)) if pd.notna(artist.get('popularity')) else None
    )


@app.get("/users/{user_id}", response_model=UserInfo)
async def get_user_info(user_id: int = Path(..., description="User ID")):
    """Get information about a specific user"""
    if recommendation_engine.users_df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")
    
    user_info = recommendation_engine.users_df[
        recommendation_engine.users_df['userID'] == user_id
    ]
    
    if len(user_info) == 0:
        raise HTTPException(status_code=404, detail=f"User {user_id} not found")
    
    user = user_info.iloc[0]
    return UserInfo(
        userID=int(user['userID']),
        age=int(user.get('age', 0)) if pd.notna(user.get('age')) else None,
        gender=user.get('gender'),
        country=user.get('country')
    )


@app.get("/stats")
async def get_statistics():
    """Get dataset statistics"""
    if recommendation_engine.artists_df is None:
        raise HTTPException(status_code=503, detail="Dataset not loaded")
    
    stats = {
        "artists": len(recommendation_engine.artists_df),
        "users": len(recommendation_engine.users_df) if recommendation_engine.users_df is not None else 0,
        "interactions": len(recommendation_engine.interactions_df) if recommendation_engine.interactions_df is not None else 0,
        "model_trained": recommendation_engine.is_trained
    }
    
    if recommendation_engine.user_item_matrix is not None:
        stats["matrix_density"] = float(
            recommendation_engine.user_item_matrix.nnz / 
            (recommendation_engine.user_item_matrix.shape[0] * recommendation_engine.user_item_matrix.shape[1])
        )
    
    return stats


if __name__ == "__main__":
    import pandas as pd
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

