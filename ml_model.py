"""
Machine Learning-based Recommendation Model
Uses content-based filtering with TF-IDF vectorization and cosine similarity
"""
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import os
from typing import List, Dict, Any, Tuple

class ContentBasedRecommender:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=100,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.module_vectors = None
        self.modules_df = None
        self.is_trained = False
        
    def prepare_module_features(self, modules: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Prepare module data for ML processing
        Combines skill tags, difficulty, and name into feature text
        """
        df = pd.DataFrame(modules)
        # Create a combined feature text for each module
        df['feature_text'] = (
            df['skill_tags'].apply(lambda x: ' '.join(x) if isinstance(x, list) else x) + ' ' +
            df['difficulty'].str.lower() + ' ' +
            df['name'].str.lower()
        )
        return df
    
    def train(self, modules: List[Dict[str, Any]]):
        """
        Train the content-based model on available modules
        """
        self.modules_df = self.prepare_module_features(modules)
        
        # Create TF-IDF vectors for all modules
        self.module_vectors = self.vectorizer.fit_transform(
            self.modules_df['feature_text']
        )
        self.is_trained = True
        print(f"✅ Model trained on {len(modules)} modules")
    
    def create_student_profile_vector(self, student_profile: Dict[str, Any]) -> np.ndarray:
        """
        Convert student profile into a feature vector
        """
        # Combine interests and goals into a single text representation
        profile_text = (
            student_profile.get('interests', '').lower() + ' ' +
            student_profile.get('goals', '').lower() + ' ' +
            student_profile.get('class_year', '').lower()
        )
        
        # Transform using the same vectorizer
        profile_vector = self.vectorizer.transform([profile_text])
        return profile_vector
    
    def get_similarity_scores(
        self, 
        student_profile: Dict[str, Any]
    ) -> List[Tuple[int, float]]:
        """
        Calculate similarity scores between student profile and all modules
        Returns: List of (module_index, similarity_score) tuples
        """
        if not self.is_trained:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get student profile vector
        profile_vector = self.create_student_profile_vector(student_profile)
        
        # Calculate cosine similarity
        similarities = cosine_similarity(profile_vector, self.module_vectors)[0]
        
        # Return sorted by similarity (highest first)
        scored_modules = [(idx, score) for idx, score in enumerate(similarities)]
        scored_modules.sort(key=lambda x: x[1], reverse=True)
        
        return scored_modules
    
    def recommend(
        self, 
        student_profile: Dict[str, Any],
        top_k: int = 10,
        min_similarity: float = 0.1
    ) -> List[Dict[str, Any]]:
        """
        Get top-k module recommendations based on similarity
        """
        similarity_scores = self.get_similarity_scores(student_profile)
        
        recommendations = []
        for idx, score in similarity_scores[:top_k]:
            if score >= min_similarity:
                module = self.modules_df.iloc[idx].to_dict()
                module['ml_score'] = float(score)
                module['confidence'] = self._score_to_confidence(score)
                recommendations.append(module)
        
        return recommendations
    
    def _score_to_confidence(self, score: float) -> str:
        """Convert similarity score to confidence level"""
        if score >= 0.5:
            return "High"
        elif score >= 0.3:
            return "Medium"
        else:
            return "Low"
    
    def save_model(self, path: str = 'models'):
        """Save the trained model"""
        if not os.path.exists(path):
            os.makedirs(path)
        joblib.dump(self.vectorizer, f'{path}/vectorizer.pkl')
        joblib.dump(self.module_vectors, f'{path}/module_vectors.pkl')
        self.modules_df.to_pickle(f'{path}/modules_df.pkl')
        print(f"✅ Model saved to {path}/")
    
    def load_model(self, path: str = 'models'):
        """Load a pre-trained model"""
        try:
            self.vectorizer = joblib.load(f'{path}/vectorizer.pkl')
            self.module_vectors = joblib.load(f'{path}/module_vectors.pkl')
            self.modules_df = pd.read_pickle(f'{path}/modules_df.pkl')
            self.is_trained = True
            print(f"✅ Model loaded from {path}/")
            return True
        except FileNotFoundError:
            print(f"⚠️ No saved model found at {path}/")
            return False


# Utility function for easy model initialization
def get_trained_model(modules: List[Dict[str, Any]]) -> ContentBasedRecommender:
    """
    Initialize and train the ML model
    """
    model = ContentBasedRecommender()
    
    # Try to load existing model, otherwise train new one
    if not model.load_model():
        print("Training new model...")
        model.train(modules)
        model.save_model()
    
    return model


# Test the model
if __name__ == '__main__':
    from recommender import load_content
    
    # Load modules
    modules = load_content()
    
    # Train model
    model = get_trained_model(modules)
    
    # Test with sample student
    test_student = {
        'interests': 'python, machine learning, ai',
        'goals': 'I want to become a data scientist',
        'class_year': 'College - 3rd Year',
        'time_availability': 50
    }
    
    recommendations = model.recommend(test_student, top_k=5)
    
    print("\n🎯 ML Recommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec['name']} - Confidence: {rec['confidence']} (Score: {rec['ml_score']:.3f})")
        print(f"   Skills: {', '.join(rec['skill_tags'])}")
        print(f"   Difficulty: {rec['difficulty']}\n")
