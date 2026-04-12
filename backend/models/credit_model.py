"""
Loan Approval ML Model
Trains and predicts loan approval using Scikit-learn
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import pandas as pd
import pickle
import os
from datetime import datetime
import json


class LoanApprovalModel:
    """Machine Learning model for loan approval prediction"""
    
    def __init__(self, model_path='models/trained_model.pkl'):
        self.model = None
        self.scaler = None
        self.model_path = model_path
        self.feature_names = [
            'Age', 'Income', 'Loan Amount', 'Credit History',
            'Employment Years', 'Existing Debt', 'Asset Value'
        ]
        self.is_trained = False
        
        # Try to load existing model
        self._load_model()
    
    
    def _generate_synthetic_data(self, n_samples=1000):
        """Generate synthetic loan dataset for training"""
        np.random.seed(42)
        
        # Feature ranges (realistic for loan data)
        age = np.random.randint(20, 70, n_samples)
        income = np.random.randint(20000, 200000, n_samples)
        loan_amount = np.random.randint(5000, 100000, n_samples)
        credit_history = np.random.randint(0, 10, n_samples)  # Years
        employment_years = np.random.randint(0, 40, n_samples)
        existing_debt = np.random.randint(0, 50000, n_samples)
        asset_value = np.random.randint(0, 500000, n_samples)
        
        X = np.column_stack([
            age, income, loan_amount, credit_history,
            employment_years, existing_debt, asset_value
        ])
        
        # Simple decision logic (can be replaced with more complex rules)
        debt_to_income_ratio = existing_debt / income
        loan_to_income_ratio = loan_amount / income
        debt_to_asset_ratio = existing_debt / (asset_value + 1)
        
        y = np.zeros(n_samples)
        for i in range(n_samples):
            score = 0
            
            # Age factor
            if 25 <= age[i] <= 60:
                score += 2
            
            # Income factor
            if income[i] > 50000:
                score += 2
            
            # Credit history
            if credit_history[i] >= 5:
                score += 2
            
            # Employment stability
            if employment_years[i] >= 3:
                score += 2
            
            # Debt ratios
            if debt_to_income_ratio[i] < 0.5:
                score += 2
            if loan_to_income_ratio[i] < 0.3:
                score += 1
            if debt_to_asset_ratio[i] < 0.3:
                score += 1
            
            # Asset value
            if asset_value[i] >= loan_amount[i]:
                score += 2
            
            y[i] = 1 if score >= 7 else 0
        
        return X, y
    
    
    def train(self, n_samples=1000):
        """Train the loan approval model"""
        print("[INFO] Generating synthetic dataset...")
        X, y = self._generate_synthetic_data(n_samples)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Standardize features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest model
        print("[INFO] Training Random Forest model...")
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate
        train_score = self.model.score(X_train_scaled, y_train)
        test_score = self.model.score(X_test_scaled, y_test)
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        print(f"\n[INFO] Model Training Results:")
        print(f"Train Accuracy: {train_score:.4f}")
        print(f"Test Accuracy: {test_score:.4f}")
        print(f"ROC-AUC Score: {auc_score:.4f}")
        print(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")
        
        # Save model
        self._save_model()
        
        # Store training info
        self.training_info = {
            'n_samples': n_samples,
            'train_accuracy': float(train_score),
            'test_accuracy': float(test_score),
            'auc_score': float(auc_score),
            'feature_names': self.feature_names,
            'trained_at': datetime.utcnow().isoformat()
        }
    
    
    def predict(self, features):
        """
        Make prediction for loan approval
        
        Args:
            features: List of 7 features [age, income, loan_amount, credit_history,
                     employment_years, existing_debt, asset_value]
        
        Returns:
            (prediction, probability): (0/1, confidence score)
        """
        if self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")
        
        # Convert to numpy array
        features_array = np.array(features).reshape(1, -1)
        
        # Standardize features
        features_scaled = self.scaler.transform(features_array)
        
        # Make prediction
        prediction = self.model.predict(features_scaled)[0]
        probabilities = self.model.predict_proba(features_scaled)[0]
        probability = probabilities[int(prediction)]
        
        return int(prediction), probability
    
    
    def get_feature_importance(self):
        """Get feature importance from trained model"""
        if self.model is None:
            raise RuntimeError("Model not trained.")
        
        importances = self.model.feature_importances_
        importance_dict = {}
        
        for name, importance in zip(self.feature_names, importances):
            importance_dict[name] = float(importance)
        
        return importance_dict
    
    
    def _save_model(self):
        """Save trained model to disk"""
        os.makedirs(os.path.dirname(self.model_path) or '.', exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'training_info': getattr(self, 'training_info', {})
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"[INFO] Model saved to {self.model_path}")
    
    
    def _load_model(self):
        """Load trained model from disk"""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    model_data = pickle.load(f)
                
                self.model = model_data['model']
                self.scaler = model_data['scaler']
                self.feature_names = model_data['feature_names']
                self.training_info = model_data.get('training_info', {})
                self.is_trained = True
                
                print(f"[INFO] Model loaded from {self.model_path}")
            except Exception as e:
                print(f"[WARNING] Could not load model: {str(e)}")
                self.is_trained = False
    
    
    def get_training_info(self):
        """Get model training information"""
        return getattr(self, 'training_info', {})
