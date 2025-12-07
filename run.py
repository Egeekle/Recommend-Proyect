#!/usr/bin/env python3
"""
Quick start script for Music Recommendation System
"""

import os
import sys
from dotenv import load_dotenv

def check_environment():
    """Check if environment is properly configured"""
    load_dotenv()
    
    api_key = os.getenv("GOOGLE_AI_API_KEY")
    if not api_key:
        print("⚠️  Warning: GOOGLE_AI_API_KEY not found in environment")
        print("   Please create a .env file with your API key:")
        print("   GOOGLE_AI_API_KEY=your_api_key_here")
        print("\n   Get your API key from: https://makersuite.google.com/app/apikey")
        return False
    
    return True

def main():
    """Main entry point"""
    print("=" * 60)
    print("🎵 Music Recommendation System")
    print("=" * 60)
    
    # Check environment
    if not check_environment():
        print("\n❌ Environment not configured. Please set up your .env file.")
        sys.exit(1)
    
    # Check if data exists
    if not os.path.exists("data/artists.csv"):
        print("\n📊 No dataset found. Generating dataset...")
        print("   This may take a few minutes...")
        
        from dataset_generator import MusicDatasetGenerator
        
        api_key = os.getenv("GOOGLE_AI_API_KEY")
        generator = MusicDatasetGenerator(api_key=api_key)
        dataset = generator.generate_full_dataset(
            num_users=50,
            num_artists=100,
            interactions_per_user=20
        )
        generator.save_dataset(dataset)
        print("\n✅ Dataset generated successfully!")
    
    # Start the server
    print("\n🚀 Starting FastAPI server...")
    print("   API will be available at: http://localhost:8000")
    print("   Interactive docs at: http://localhost:8000/docs")
    print("\n   Press Ctrl+C to stop the server")
    print("=" * 60)
    
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

if __name__ == "__main__":
    main()

