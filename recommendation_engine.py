"""
Music Recommendation Engine
Implements collaborative filtering and content-based recommendation
"""

import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from scipy.sparse import csr_matrix
from typing import List, Dict, Tuple, Optional
import pickle
import os


class MusicRecommendationEngine:
    """Music recommendation engine with multiple algorithms"""
    
    def __init__(self):
        self.user_item_matrix = None
        self.user_factors = None
        self.item_factors = None
        self.user_to_idx = {}
        self.artist_to_idx = {}
        self.idx_to_user = {}
        self.idx_to_artist = {}
        self.artists_df = None
        self.users_df = None
        self.interactions_df = None
        self.svd_model = None
        self.is_trained = False
        
    def load_data(self, data_dir: str = "data"):
        """
        Load dataset from CSV files
        
        Args:
            data_dir: Directory containing CSV files
        """
        print(f"📂 Loading data from {data_dir}/...")
        
        self.artists_df = pd.read_csv(f"{data_dir}/artists.csv")
        self.users_df = pd.read_csv(f"{data_dir}/users.csv")
        self.interactions_df = pd.read_csv(f"{data_dir}/user_artists.csv")
        
        print(f"   ✓ Loaded {len(self.artists_df)} artists")
        print(f"   ✓ Loaded {len(self.users_df)} users")
        print(f"   ✓ Loaded {len(self.interactions_df)} interactions")
        
    def create_user_item_matrix(self):
        """Create user-item interaction matrix"""
        print("🔨 Creating user-item matrix...")
        
        # Create mappings
        unique_users = sorted(self.interactions_df['userID'].unique())
        unique_artists = sorted(self.interactions_df['artistID'].unique())
        
        self.user_to_idx = {user: idx for idx, user in enumerate(unique_users)}
        self.artist_to_idx = {artist: idx for idx, artist in enumerate(unique_artists)}
        self.idx_to_user = {idx: user for user, idx in self.user_to_idx.items()}
        self.idx_to_artist = {idx: artist for artist, idx in self.artist_to_idx.items()}
        
        # Create sparse matrix
        rows = [self.user_to_idx[user] for user in self.interactions_df['userID']]
        cols = [self.artist_to_idx[artist] for artist in self.interactions_df['artistID']]
        values = self.interactions_df['weight'].values
        
        self.user_item_matrix = csr_matrix(
            (values, (rows, cols)),
            shape=(len(unique_users), len(unique_artists))
        )
        
        density = self.user_item_matrix.nnz / (len(unique_users) * len(unique_artists))
        print(f"   ✓ Matrix shape: {self.user_item_matrix.shape}")
        print(f"   ✓ Density: {density:.4f}")
        
    def train_svd_model(self, n_components: int = 50):
        """
        Train SVD model for matrix factorization
        
        Args:
            n_components: Number of latent factors
        """
        print(f"🎓 Training SVD model with {n_components} components...")
        
        # Normalize matrix (log transform)
        user_item_dense = self.user_item_matrix.toarray()
        user_item_log = np.log1p(user_item_dense)
        
        # Train SVD
        self.svd_model = TruncatedSVD(n_components=n_components, random_state=42)
        self.user_factors = self.svd_model.fit_transform(user_item_log)
        self.item_factors = self.svd_model.components_.T
        
        explained_variance = self.svd_model.explained_variance_ratio_.sum()
        print(f"   ✓ Explained variance: {explained_variance:.3f}")
        print(f"   ✓ Model trained successfully")
        self.is_trained = True
        
    def get_recommendations_collaborative(self, user_id: int, top_k: int = 10) -> List[Dict]:
        """
        Get recommendations using collaborative filtering (SVD)
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            
        Returns:
            List of recommended artists with scores
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train_svd_model() first.")
        
        if user_id not in self.user_to_idx:
            # New user - return popular artists
            return self.get_popular_recommendations(top_k)
        
        user_idx = self.user_to_idx[user_id]
        user_vector = self.user_factors[user_idx]
        
        # Calculate scores for all artists
        scores = np.dot(user_vector, self.item_factors.T)
        
        # Get artists already listened to
        user_interactions = self.user_item_matrix[user_idx].nonzero()[1]
        listened_artists = set(user_interactions)
        
        # Get top recommendations
        recommendations = []
        for artist_idx in np.argsort(scores)[::-1]:
            if artist_idx not in listened_artists:
                artist_id = self.idx_to_artist[artist_idx]
                artist_info = self.artists_df[self.artists_df['artistID'] == artist_id]
                
                if len(artist_info) > 0:
                    artist = artist_info.iloc[0]
                    recommendations.append({
                        'artistID': artist_id,
                        'name': artist['name'],
                        'genre': artist.get('genre', 'Unknown'),
                        'score': float(scores[artist_idx]),
                        'method': 'collaborative_filtering'
                    })
                    
                    if len(recommendations) >= top_k:
                        break
        
        return recommendations
    
    def get_recommendations_content_based(self, user_id: int, top_k: int = 10) -> List[Dict]:
        """
        Get recommendations using content-based filtering
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            
        Returns:
            List of recommended artists
        """
        # Get user's preferred genres
        user_interactions = self.interactions_df[self.interactions_df['userID'] == user_id]
        
        if len(user_interactions) == 0:
            return self.get_popular_recommendations(top_k)
        
        # Merge with artist info
        user_artists = user_interactions.merge(self.artists_df, on='artistID', how='left')
        
        # Calculate genre preferences (weighted by interaction weight)
        genre_weights = user_artists.groupby('genre')['weight'].sum().sort_values(ascending=False)
        preferred_genres = genre_weights.head(3).index.tolist()
        
        # Get artists in preferred genres (not already listened)
        listened_artist_ids = set(user_interactions['artistID'].tolist())
        candidate_artists = self.artists_df[
            (self.artists_df['genre'].isin(preferred_genres)) &
            (~self.artists_df['artistID'].isin(listened_artist_ids))
        ].copy()
        
        # Score by popularity and genre match
        genre_score_map = {genre: (len(preferred_genres) - i) for i, genre in enumerate(preferred_genres)}
        candidate_artists['genre_score'] = candidate_artists['genre'].map(genre_score_map).fillna(1)
        candidate_artists['final_score'] = (
            candidate_artists['popularity'] * 0.6 +
            candidate_artists['genre_score'] * 40
        )
        
        # Get top recommendations
        top_artists = candidate_artists.nlargest(top_k, 'final_score')
        
        recommendations = []
        for _, artist in top_artists.iterrows():
            recommendations.append({
                'artistID': int(artist['artistID']),
                'name': artist['name'],
                'genre': artist['genre'],
                'score': float(artist['final_score']),
                'method': 'content_based'
            })
        
        return recommendations
    
    def get_popular_recommendations(self, top_k: int = 10) -> List[Dict]:
        """
        Get popular artist recommendations
        
        Args:
            top_k: Number of recommendations
            
        Returns:
            List of popular artists
        """
        # Calculate popularity based on interaction counts
        artist_popularity = self.interactions_df.groupby('artistID')['weight'].sum().sort_values(ascending=False)
        
        recommendations = []
        for artist_id in artist_popularity.head(top_k).index:
            artist_info = self.artists_df[self.artists_df['artistID'] == artist_id]
            if len(artist_info) > 0:
                artist = artist_info.iloc[0]
                recommendations.append({
                    'artistID': int(artist_id),
                    'name': artist['name'],
                    'genre': artist.get('genre', 'Unknown'),
                    'score': float(artist_popularity[artist_id]),
                    'method': 'popular'
                })
        
        return recommendations
    
    def get_hybrid_recommendations(self, user_id: int, top_k: int = 10, 
                                  collaborative_weight: float = 0.7) -> List[Dict]:
        """
        Get hybrid recommendations combining collaborative and content-based
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            collaborative_weight: Weight for collaborative filtering (0-1)
            
        Returns:
            List of recommended artists
        """
        # Get recommendations from both methods
        collab_recs = self.get_recommendations_collaborative(user_id, top_k * 2)
        content_recs = self.get_recommendations_content_based(user_id, top_k * 2)
        
        # Normalize scores
        if collab_recs:
            max_collab = max([r['score'] for r in collab_recs])
            for r in collab_recs:
                r['normalized_score'] = r['score'] / max_collab if max_collab > 0 else 0
        else:
            collab_recs = []
        
        if content_recs:
            max_content = max([r['score'] for r in content_recs])
            for r in content_recs:
                r['normalized_score'] = r['score'] / max_content if max_content > 0 else 0
        else:
            content_recs = []
        
        # Combine recommendations
        artist_scores = {}
        
        for rec in collab_recs:
            artist_id = rec['artistID']
            if artist_id not in artist_scores:
                artist_scores[artist_id] = {
                    'artistID': artist_id,
                    'name': rec['name'],
                    'genre': rec['genre'],
                    'collaborative_score': rec.get('normalized_score', 0),
                    'content_score': 0,
                    'final_score': 0
                }
            else:
                artist_scores[artist_id]['collaborative_score'] = rec.get('normalized_score', 0)
        
        for rec in content_recs:
            artist_id = rec['artistID']
            if artist_id not in artist_scores:
                artist_scores[artist_id] = {
                    'artistID': artist_id,
                    'name': rec['name'],
                    'genre': rec['genre'],
                    'collaborative_score': 0,
                    'content_score': rec.get('normalized_score', 0),
                    'final_score': 0
                }
            else:
                artist_scores[artist_id]['content_score'] = rec.get('normalized_score', 0)
        
        # Calculate final scores
        for artist_id, info in artist_scores.items():
            info['final_score'] = (
                info['collaborative_score'] * collaborative_weight +
                info['content_score'] * (1 - collaborative_weight)
            )
        
        # Sort and return top-k
        sorted_recommendations = sorted(
            artist_scores.values(),
            key=lambda x: x['final_score'],
            reverse=True
        )[:top_k]
        
        # Format output
        recommendations = []
        for rec in sorted_recommendations:
            recommendations.append({
                'artistID': rec['artistID'],
                'name': rec['name'],
                'genre': rec['genre'],
                'score': rec['final_score'],
                'method': 'hybrid'
            })
        
        return recommendations
    
    def save_model(self, model_dir: str = "models"):
        """Save trained model to disk"""
        os.makedirs(model_dir, exist_ok=True)
        
        model_data = {
            'user_item_matrix': self.user_item_matrix,
            'user_factors': self.user_factors,
            'item_factors': self.item_factors,
            'user_to_idx': self.user_to_idx,
            'artist_to_idx': self.artist_to_idx,
            'idx_to_user': self.idx_to_user,
            'idx_to_artist': self.idx_to_artist,
            'svd_model': self.svd_model
        }
        
        with open(f"{model_dir}/recommendation_model.pkl", 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"✅ Model saved to {model_dir}/recommendation_model.pkl")
    
    def load_model(self, model_dir: str = "models"):
        """Load trained model from disk"""
        with open(f"{model_dir}/recommendation_model.pkl", 'rb') as f:
            model_data = pickle.load(f)
        
        self.user_item_matrix = model_data['user_item_matrix']
        self.user_factors = model_data['user_factors']
        self.item_factors = model_data['item_factors']
        self.user_to_idx = model_data['user_to_idx']
        self.artist_to_idx = model_data['artist_to_idx']
        self.idx_to_user = model_data['idx_to_user']
        self.idx_to_artist = model_data['idx_to_artist']
        self.svd_model = model_data['svd_model']
        self.is_trained = True
        
        print(f"✅ Model loaded from {model_dir}/recommendation_model.pkl")

