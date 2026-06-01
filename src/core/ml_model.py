
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
from src.data.mock_tickets import generate_mock_ticket
import joblib
import os

class SeverityPredictor:
    """
    Simulates an AI model that learns from historical ticket data
    to predict the severity of new, unseen tickets.
    """
    
    def __init__(self):
        self.model = None
        self.pipeline = None
        self.is_trained = False
        # Memory buffer for online learning (Simulating DB)
        self.training_buffer = []

    def train(self, n_samples=200):
        """
        Train the model on generated mock data.
        In a real app, this would load from a DB.
        """
        print("[ML] Generating synthetic training data...")
        
        # If we have buffer, use it, otherwise generate new
        if not self.training_buffer:
            self.training_buffer = [generate_mock_ticket() for _ in range(n_samples)]
            
        df = pd.DataFrame(self.training_buffer)
        
        # Features: Description text
        X = df['description']
        # Target: Severity
        y = df['severity']
        
        # Pipeline: Text -> Vectors -> Random Forest
        # Optimization: Warm start or incrememtal not supported well by RF, 
        # so we re-fit (fast enough for <10k samples)
        self.pipeline = make_pipeline(
            TfidfVectorizer(stop_words='english'),
            RandomForestClassifier(n_estimators=100, random_state=42)
        )
        
        print(f"[ML] Training Random Forest model on {len(df)} samples...")
        self.pipeline.fit(X, y)
        self.is_trained = True
        print("[ML] Training Complete. Model Ready.")
        
        return self.pipeline.score(X, y)

    def predict(self, text: str):
        """Predicts severity for a given description."""
        if not self.is_trained:
            self.train()
            
        prediction = self.pipeline.predict([text])[0]
        # Get probability (confidence)
        probs = self.pipeline.predict_proba([text])[0]
        confidence = max(probs)
        
        return {
            "prediction": prediction,
            "confidence": float(confidence),
            "model_version": f"v1.0-RF-{len(self.training_buffer)}pts"
        }
        
    def learn(self, text: str, severity: str):
        """
        Online Learning: Accepts feedback and retrains model.
        """
        print(f"[ML] Reinforcement received: '{severity}' for '{text[:30]}...'")
        
        # Add new example to buffer
        self.training_buffer.append({
            "description": text,
            "severity": severity,
            # Fill other mock fields just to keep format consistent
            "ticket_id": "LEARNED",
            "merchant_id": "HUMAN-FEEDBACK",
            "issue_type": "LEARNED",
            "migration_stage": "LEARNED",
            "error_pattern": "LEARNED",
            "timestamp": 0,
            "affected_count": 0
        })
        
        # Retrain immediately (simulating online learning)
        self.train()

    def get_feature_importance(self) -> dict:
        """
        Extracts real feature importance from the Random Forest model.
        Maps TF-IDF indices back to actual words.
        """
        if not self.is_trained:
            self.train()
            
        try:
            # Access steps in pipeline
            vectorizer = self.pipeline.named_steps['tfidfvectorizer']
            rf = self.pipeline.named_steps['randomforestclassifier']
            
            importances = rf.feature_importances_
            feature_names = vectorizer.get_feature_names_out()
            
            # Zip and sort
            feature_imp_dict = dict(zip(feature_names, importances))
            sorted_features = sorted(feature_imp_dict.items(), key=lambda x: x[1], reverse=True)
            
            # Return top 10 as dict
            return dict(sorted_features[:10])
        except Exception as e:
            print(f"[ML] Error extracting importance: {e}")
            return {"error": 0.0}

# Singleton instance
ml_brain = SeverityPredictor()
# Auto-train on import roughly to ensure it's ready
if not ml_brain.is_trained:
    ml_brain.train(n_samples=50)
