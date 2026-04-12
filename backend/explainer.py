"""
SHAP Explainer for XAI
Generates explanations using SHAP (SHapley Additive exPlanations)
"""

import shap
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler


class SHAPExplainer:
    """Generates SHAP-based explanations for loan decisions"""
    
    def __init__(self, model, n_background_samples=100):
        """
        Initialize SHAP Explainer
        
        Args:
            model: LoanApprovalModel instance
            n_background_samples: Number of samples for background distribution
        """
        self.model = model
        self.explainer = None
        self.background_data = None
        self.n_background_samples = n_background_samples
        
        # Generate background data for SHAP
        self._initialize_background_data()
    
    
    def _initialize_background_data(self):
        """Initialize background data for SHAP"""
        print("[INFO] Initializing SHAP background data...")
        
        # Generate realistic background data
        np.random.seed(42)
        background_data = np.random.randn(self.n_background_samples, 7)
        
        # Scale to reasonable ranges
        background_data[:, 0] = np.clip(background_data[:, 0] * 15 + 45, 20, 70)  # Age
        background_data[:, 1] = np.clip(background_data[:, 1] * 40000 + 60000, 20000, 200000)  # Income
        background_data[:, 2] = np.clip(background_data[:, 2] * 20000 + 30000, 5000, 150000)  # Loan
        background_data[:, 3] = np.clip(background_data[:, 3] * 3 + 5, 0, 10)  # Credit history
        background_data[:, 4] = np.clip(background_data[:, 4] * 10 + 10, 0, 40)  # Employment
        background_data[:, 5] = np.clip(background_data[:, 5] * 15000 + 15000, 0, 50000)  # Debt
        background_data[:, 6] = np.clip(background_data[:, 6] * 100000 + 150000, 0, 500000)  # Assets
        
        # Scale using model's scaler
        self.background_data = self.model.scaler.transform(background_data)
        
        # Create SHAP explainer using KernelExplainer (model-agnostic)
        def model_predict(X):
            return self.model.model.predict_proba(X)[:, 1]
        
        self.explainer = shap.KernelExplainer(model_predict, self.background_data)
        print("[INFO] SHAP Explainer initialized")
    
    
    def explain(self, features):
        """
        Generate SHAP explanations for given features
        
        Args:
            features: List of 7 features [age, income, loan_amount, credit_history,
                     employment_years, existing_debt, asset_value]
        
        Returns:
            (shap_values, base_value): SHAP values for each feature and base value
        """
        # Convert to numpy array
        features_array = np.array(features).reshape(1, -1)
        
        # Scale features
        features_scaled = self.model.scaler.transform(features_array)
        
        # Calculate SHAP values
        shap_values = self.explainer.shap_values(features_scaled)
        base_value = self.explainer.expected_value
        
        # Return as lists for JSON serialization
        return shap_values[0].tolist(), float(base_value)
    
    
    def generate_explanations_report(self, features):
        """
        Generate detailed explanations report
        
        Args:
            features: Input features
        
        Returns:
            Dictionary with detailed explanations
        """
        feature_names = [
            'Age', 'Income', 'Loan Amount', 'Credit History',
            'Employment Years', 'Existing Debt', 'Asset Value'
        ]
        
        shap_values, base_value = self.explain(features)
        
        # Create explanation report
        report = {
            'base_value': float(base_value),
            'features': []
        }
        
        for i, (name, value, shap_val) in enumerate(zip(feature_names, features, shap_values)):
            contribution = shap_val * 100  # Scale for interpretability
            
            report['features'].append({
                'name': name,
                'value': float(value),
                'shap_value': float(shap_val),
                'contribution_pct': float(contribution),
                'direction': 'Positive (Increases Approval Chance)' if shap_val > 0 else 'Negative (Reduces Approval Chance)',
                'interpretation': self._interpret_value(name, value, shap_val)
            })
        
        # Sort by absolute SHAP value
        report['features'].sort(key=lambda x: abs(x['shap_value']), reverse=True)
        
        return report
    
    
    def _interpret_value(self, feature_name, value, shap_value):
        """Provide human-readable interpretation of feature contribution"""
        interpretations = {
            'Age': f"Applicant is {int(value)} years old. {'Good age for loan approval' if 25 <= value <= 60 else 'Age may affect approval chance'}",
            'Income': f"Annual income is ${value:,.0f}. {'Strong income level' if value > 50000 else 'Income may be a concern'}",
            'Loan Amount': f"Requested loan of ${value:,.0f}. {'Reasonable loan amount' if value < 100000 else 'Large loan request'}",
            'Credit History': f"{int(value)} years of credit history. {'Established credit' if value >= 5 else 'Limited credit history'}",
            'Employment Years': f"{int(value)} years employment. {'Stable employment' if value >= 3 else 'Recent employment change'}",
            'Existing Debt': f"Current debt obligation: ${value:,.0f}. {'Manageable debt level' if value < 30000 else 'High debt level'}",
            'Asset Value': f"Total assets worth ${value:,.0f}. {'Strong asset position' if value > 100000 else 'Limited collateral'}"
        }
        
        return interpretations.get(feature_name, "")
    
    
    def visualize_explanation(self, features, output_path='explanation_plot.png'):
        """
        Visualize SHAP explanations
        
        Args:
            features: Input features
            output_path: Path to save visualization
        """
        feature_names = [
            'Age', 'Income', 'Loan Amount', 'Credit History',
            'Employment Years', 'Existing Debt', 'Asset Value'
        ]
        
        features_array = np.array(features).reshape(1, -1)
        features_scaled = self.model.scaler.transform(features_array)
        
        shap_values = self.explainer.shap_values(features_scaled)
        
        # Create force plot
        plt.figure(figsize=(12, 4))
        shap.force_plot(
            self.explainer.expected_value,
            shap_values[0],
            features_scaled[0],
            feature_names=feature_names,
            matplotlib=True
        )
        plt.savefig(output_path, bbox_inches='tight', dpi=150)
        print(f"[INFO] Explanation visualization saved to {output_path}")
        plt.close()


def create_explainer_for_model(model):
    """Factory function to create SHAP explainer"""
    return SHAPExplainer(model)
