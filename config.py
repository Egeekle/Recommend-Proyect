"""
Configuration file for Music Recommendation System
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# API Configuration
GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")

# FastAPI Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
API_RELOAD = os.getenv("API_RELOAD", "True").lower() == "true"

# Dataset Configuration
DEFAULT_NUM_USERS = int(os.getenv("DEFAULT_NUM_USERS", 50))
DEFAULT_NUM_ARTISTS = int(os.getenv("DEFAULT_NUM_ARTISTS", 100))
DEFAULT_INTERACTIONS_PER_USER = int(os.getenv("DEFAULT_INTERACTIONS_PER_USER", 20))

# Model Configuration
SVD_N_COMPONENTS = int(os.getenv("SVD_N_COMPONENTS", 50))
COLLABORATIVE_WEIGHT = float(os.getenv("COLLABORATIVE_WEIGHT", 0.7))

# Paths
DATA_DIR = os.getenv("DATA_DIR", "data")
MODELS_DIR = os.getenv("MODELS_DIR", "models")

# Create directories if they don't exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

