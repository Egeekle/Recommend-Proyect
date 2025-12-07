"""
Dataset Generator for Music Recommendation System
Uses Google AI Studio API (Gemini) to generate synthetic music dataset
"""

import os
import json
import pandas as pd
import random
from typing import List, Dict, Optional
import google.generativeai as genai
from datetime import datetime
import time


class MusicDatasetGenerator:
    """Generate music recommendation dataset using Google AI Studio API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the dataset generator
        
        Args:
            api_key: Google AI Studio API key. If None, reads from environment variable GOOGLE_AI_API_KEY
        """
        self.api_key = api_key or os.getenv("GOOGLE_AI_API_KEY")
        if not self.api_key:
            raise ValueError("Google AI Studio API key is required. Set GOOGLE_AI_API_KEY environment variable.")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        
        # Music genres
        self.genres = [
            "Pop", "Rock", "Hip-Hop", "Electronic", "Jazz", "Classical",
            "Country", "R&B", "Reggae", "Blues", "Folk", "Metal",
            "Punk", "Latin", "World", "Indie", "Alternative", "Dance"
        ]
        
    def generate_artists(self, num_artists: int = 100) -> pd.DataFrame:
        """
        Generate synthetic artist data using LLM
        
        Args:
            num_artists: Number of artists to generate
            
        Returns:
            DataFrame with artist information
        """
        print(f"🎵 Generating {num_artists} artists using Google AI Studio...")
        
        artists_data = []
        batch_size = 10  # Generate in batches to avoid rate limits
        
        for batch_start in range(0, num_artists, batch_size):
            batch_end = min(batch_start + batch_size, num_artists)
            batch_size_actual = batch_end - batch_start
            
            prompt = f"""
            Generate {batch_size_actual} realistic music artists. For each artist, provide:
            - Name (unique and realistic)
            - Genre (from: {', '.join(self.genres)})
            - Year formed (between 1950 and 2020)
            - Country of origin
            - Popularity score (0-100)
            
            Return as a JSON array with this exact structure:
            [
                {{
                    "name": "Artist Name",
                    "genre": "Genre",
                    "year_formed": 2000,
                    "country": "Country",
                    "popularity": 85
                }},
                ...
            ]
            
            Only return the JSON array, no other text.
            """
            
            try:
                response = self.model.generate_content(prompt)
                response_text = response.text.strip()
                
                # Clean response to extract JSON
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                artists_batch = json.loads(response_text)
                
                # Ensure it's a list
                if not isinstance(artists_batch, list):
                    artists_batch = [artists_batch]
                
                for i, artist in enumerate(artists_batch):
                    artist_id = batch_start + i + 1
                    artists_data.append({
                        'artistID': artist_id,
                        'name': artist.get('name', f'Artist_{artist_id}'),
                        'genre': artist.get('genre', random.choice(self.genres)),
                        'year_formed': artist.get('year_formed', random.randint(1950, 2020)),
                        'country': artist.get('country', 'Unknown'),
                        'popularity': artist.get('popularity', random.randint(0, 100))
                    })
                
                print(f"   ✓ Generated artists {batch_start + 1} to {batch_end}")
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"   ⚠ Error generating batch {batch_start}-{batch_end}: {str(e)}")
                # Fallback to synthetic data
                for i in range(batch_start, batch_end):
                    artists_data.append({
                        'artistID': i + 1,
                        'name': f'Artist_{i+1}',
                        'genre': random.choice(self.genres),
                        'year_formed': random.randint(1950, 2020),
                        'country': random.choice(['USA', 'UK', 'Canada', 'Australia', 'Germany']),
                        'popularity': random.randint(0, 100)
                    })
        
        df_artists = pd.DataFrame(artists_data)
        print(f"✅ Generated {len(df_artists)} artists")
        return df_artists
    
    def generate_users(self, num_users: int = 50) -> pd.DataFrame:
        """
        Generate synthetic user data
        
        Args:
            num_users: Number of users to generate
            
        Returns:
            DataFrame with user information
        """
        print(f"👥 Generating {num_users} users...")
        
        users_data = []
        
        for user_id in range(1, num_users + 1):
            users_data.append({
                'userID': user_id,
                'age': random.randint(18, 65),
                'gender': random.choice(['M', 'F', 'Other']),
                'country': random.choice(['USA', 'UK', 'Canada', 'Australia', 'Germany', 'France', 'Spain']),
                'registration_date': datetime.now().strftime('%Y-%m-%d')
            })
        
        df_users = pd.DataFrame(users_data)
        print(f"✅ Generated {len(df_users)} users")
        return df_users
    
    def generate_interactions(self, users_df: pd.DataFrame, artists_df: pd.DataFrame, 
                            interactions_per_user: int = 20) -> pd.DataFrame:
        """
        Generate user-artist interactions using LLM for realistic patterns
        
        Args:
            users_df: DataFrame with user data
            artists_df: DataFrame with artist data
            interactions_per_user: Average number of interactions per user
            
        Returns:
            DataFrame with user-artist interactions
        """
        print(f"🎧 Generating user-artist interactions using Google AI Studio...")
        
        interactions_data = []
        total_interactions = len(users_df) * interactions_per_user
        
        # Process users in batches
        for idx, user in users_df.iterrows():
            user_id = user['userID']
            user_age = user['age']
            user_country = user['country']
            
            # Use LLM to generate realistic preferences
            prompt = f"""
            A music listener is {user_age} years old from {user_country}. 
            Generate a realistic list of {interactions_per_user} music artists they would listen to.
            
            Consider:
            - Age-appropriate music trends
            - Cultural preferences based on country
            - Diverse genres but some patterns
            
            Return as JSON array with listening weights (how much they listen, 1-1000):
            [
                {{
                    "artist_name": "Artist Name",
                    "weight": 150
                }},
                ...
            ]
            
            Only return the JSON array, no other text.
            """
            
            try:
                response = self.model.generate_content(prompt)
                response_text = response.text.strip()
                
                # Clean response
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                preferences = json.loads(response_text)
                
                if not isinstance(preferences, list):
                    preferences = [preferences]
                
                # Match artist names to IDs
                for pref in preferences:
                    artist_name = pref.get('artist_name', '')
                    weight = pref.get('weight', random.randint(1, 500))
                    
                    # Find matching artist (fuzzy match)
                    matching_artists = artists_df[artists_df['name'].str.contains(artist_name, case=False, na=False)]
                    
                    if len(matching_artists) > 0:
                        artist = matching_artists.iloc[0]
                        interactions_data.append({
                            'userID': user_id,
                            'artistID': artist['artistID'],
                            'weight': weight
                        })
                    else:
                        # Assign random artist if no match
                        random_artist = artists_df.sample(1).iloc[0]
                        interactions_data.append({
                            'userID': user_id,
                            'artistID': random_artist['artistID'],
                            'weight': weight
                        })
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                print(f"   ⚠ Error generating interactions for user {user_id}: {str(e)}")
                # Fallback to random interactions
                for _ in range(interactions_per_user):
                    random_artist = artists_df.sample(1).iloc[0]
                    interactions_data.append({
                        'userID': user_id,
                        'artistID': random_artist['artistID'],
                        'weight': random.randint(1, 500)
                    })
        
        df_interactions = pd.DataFrame(interactions_data)
        print(f"✅ Generated {len(df_interactions)} interactions")
        return df_interactions
    
    def generate_tags(self, num_tags: int = 30) -> pd.DataFrame:
        """Generate music tags"""
        tags = [
            "Rock", "Pop", "Jazz", "Electronic", "Hip-Hop", "Classical",
            "Indie", "Alternative", "Country", "R&B", "Blues", "Metal",
            "Punk", "Reggae", "Folk", "Dance", "Latin", "World",
            "Upbeat", "Relaxing", "Energetic", "Melancholic", "Romantic",
            "Aggressive", "Soothing", "Experimental", "Mainstream", "Underground"
        ]
        
        tags_data = [{'tagID': i+1, 'tagValue': tag} for i, tag in enumerate(tags[:num_tags])]
        return pd.DataFrame(tags_data)
    
    def generate_full_dataset(self, num_users: int = 50, num_artists: int = 100, 
                            interactions_per_user: int = 20) -> Dict[str, pd.DataFrame]:
        """
        Generate complete music recommendation dataset
        
        Args:
            num_users: Number of users
            num_artists: Number of artists
            interactions_per_user: Average interactions per user
            
        Returns:
            Dictionary with all DataFrames
        """
        print("=" * 60)
        print("🎵 MUSIC RECOMMENDATION DATASET GENERATION")
        print("=" * 60)
        
        # Generate all components
        artists_df = self.generate_artists(num_artists)
        users_df = self.generate_users(num_users)
        interactions_df = self.generate_interactions(users_df, artists_df, interactions_per_user)
        tags_df = self.generate_tags()
        
        dataset = {
            'artists': artists_df,
            'users': users_df,
            'interactions': interactions_df,
            'tags': tags_df
        }
        
        print("\n" + "=" * 60)
        print("✅ DATASET GENERATION COMPLETE")
        print("=" * 60)
        print(f"   📊 Artists: {len(artists_df)}")
        print(f"   👥 Users: {len(users_df)}")
        print(f"   🎧 Interactions: {len(interactions_df)}")
        print(f"   🏷️  Tags: {len(tags_df)}")
        
        return dataset
    
    def save_dataset(self, dataset: Dict[str, pd.DataFrame], output_dir: str = "data"):
        """
        Save dataset to CSV files
        
        Args:
            dataset: Dictionary with DataFrames
            output_dir: Output directory
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        print(f"\n💾 Saving dataset to {output_dir}/...")
        
        dataset['artists'].to_csv(f"{output_dir}/artists.csv", index=False)
        dataset['users'].to_csv(f"{output_dir}/users.csv", index=False)
        dataset['interactions'].to_csv(f"{output_dir}/user_artists.csv", index=False)
        dataset['tags'].to_csv(f"{output_dir}/tags.csv", index=False)
        
        print("✅ Dataset saved successfully!")


if __name__ == "__main__":
    # Example usage
    generator = MusicDatasetGenerator()
    dataset = generator.generate_full_dataset(num_users=50, num_artists=100, interactions_per_user=20)
    generator.save_dataset(dataset)

