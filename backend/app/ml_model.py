import pickle
import numpy as np
from typing import Dict, Tuple

class FraudDetectionModel:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.load_model()
    
    def load_model(self):
        """Load the trained model, scaler, and feature columns"""
        try:
            with open('ml/saved_models/fraud_detector.pkl', 'rb') as f:
                self.model = pickle.load(f)
            
            with open('ml/saved_models/scaler.pkl', 'rb') as f:
                self.scaler = pickle.load(f)
            
            with open('ml/saved_models/feature_columns.pkl', 'rb') as f:
                self.feature_columns = pickle.load(f)
            
            print("Model loaded successfully!")
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def prepare_features(self, data: Dict, image_analysis: Dict) -> np.ndarray:
        """Prepare features from claim data and image analysis"""
        
        # Calculate derived features
        claim_to_value_ratio = data['claim_amount'] / data['vehicle_value']
        claim_too_soon = 1 if data['days_after_policy'] < 30 else 0
        description_length = len(data['accident_description'])
        description_too_short = 1 if description_length < 50 else 0
        
        # Assume weekend and night claims (in real app, use actual timestamp)
        is_weekend_claim = 0  # Default
        is_night_claim = 0    # Default
        
        # Check for missing documents (simulate)
        missing_documents = 0  # In real app, check uploaded docs
        
        # Damage location mismatch (simulate - in real app, use image processing)
        damage_location_mismatch = 0
        
        # Old damage detected (from image analysis or manual inspection)
        old_damage_detected = 0
        
        # Create feature dictionary
        features = {
            'customer_age': data['customer_age'],
            'vehicle_age': data['vehicle_age'],
            'policy_tenure_months': data['policy_tenure_months'],
            'claim_amount': data['claim_amount'],
            'vehicle_value': data['vehicle_value'],
            'claim_to_value_ratio': claim_to_value_ratio,
            'previous_claims': data['previous_claims'],
            'days_after_policy': data['days_after_policy'],
            'claim_too_soon': claim_too_soon,
            'missing_documents': missing_documents,
            'damage_severity': image_analysis['damage_severity'],
            'damage_location_mismatch': damage_location_mismatch,
            'old_damage_detected': old_damage_detected,
            'image_manipulated': 1 if image_analysis['manipulation_detected'] else 0,
            'image_reused': 1 if image_analysis['image_reused'] else 0,
            'description_length': description_length,
            'description_too_short': description_too_short,
            'is_weekend_claim': is_weekend_claim,
            'is_night_claim': is_night_claim
        }
        
        # Create feature array in correct order
        feature_array = np.array([[features[col] for col in self.feature_columns]])
        
        return feature_array, features
    
    def predict(self, data: Dict, image_analysis: Dict) -> Tuple[bool, float, Dict]:
        """
        Predict if claim is fraudulent
        Returns: (is_fraud, fraud_probability, risk_factors)
        """
        # Prepare features
        feature_array, features = self.prepare_features(data, image_analysis)
        
        # Scale features
        feature_scaled = self.scaler.transform(feature_array)
        
        # Get prediction and probability
        prediction = self.model.predict(feature_scaled)[0]
        probability = self.model.predict_proba(feature_scaled)[0][1]
        
        # Identify risk factors
        risk_factors = self._identify_risk_factors(features, image_analysis)
        
        return bool(prediction), float(probability), risk_factors
    
    def _identify_risk_factors(self, features: Dict, image_analysis: Dict) -> Dict:
        """Identify specific risk factors present in the claim"""
        factors = {
            'high_risk': [],
            'medium_risk': [],
            'low_risk': []
        }
        
        # High risk factors
        if features['image_manipulated']:
            factors['high_risk'].append("Image manipulation detected")
        
        if features['image_reused']:
            factors['high_risk'].append("Image has been used in previous claim")
        
        if features['claim_to_value_ratio'] > 0.7:
            factors['high_risk'].append("Claim amount very high relative to vehicle value")
        
        # Medium risk factors
        if features['claim_too_soon']:
            factors['medium_risk'].append("Claim filed very soon after policy start")
        
        if features['previous_claims'] > 2:
            factors['medium_risk'].append("Customer has multiple previous claims")
        
        if features['damage_severity'] < 3 and features['claim_amount'] > 50000:
            factors['medium_risk'].append("Claim amount doesn't match damage severity")
        
        if features['description_too_short']:
            factors['medium_risk'].append("Accident description is too brief")
        
        if image_analysis['metadata_suspicious']:
            factors['medium_risk'].append("Image metadata is suspicious or missing")
        
        # Low risk factors
        if features['claim_to_value_ratio'] > 0.4:
            factors['low_risk'].append("Claim amount is relatively high")
        
        if features['vehicle_age'] > 10:
            factors['low_risk'].append("Vehicle is quite old")
        
        if image_analysis['ela_score'] > 0.4:
            factors['low_risk'].append("Some image inconsistencies detected")
        
        return factors
    
    def get_risk_level(self, probability: float) -> str:
        """Determine risk level based on fraud probability"""
        if probability < 0.3:
            return "LOW"
        elif probability < 0.6:
            return "MEDIUM"
        else:
            return "HIGH"