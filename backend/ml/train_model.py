import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import pickle
import os

def train_fraud_detection_model():
    """
    Train a Random Forest model for fraud detection
    """
    print("Loading dataset...")
    df = pd.read_csv('../data/generated_dataset.csv')
    
    # Select features for training
    feature_columns = [
        'customer_age',
        'vehicle_age',
        'policy_tenure_months',
        'claim_amount',
        'vehicle_value',
        'claim_to_value_ratio',
        'previous_claims',
        'days_after_policy',
        'claim_too_soon',
        'missing_documents',
        'damage_severity',
        'damage_location_mismatch',
        'old_damage_detected',
        'image_manipulated',
        'image_reused',
        'description_length',
        'description_too_short',
        'is_weekend_claim',
        'is_night_claim'
    ]
    
    X = df[feature_columns]
    y = df['is_fraud']
    
    print(f"Features: {len(feature_columns)}")
    print(f"Total samples: {len(X)}")
    print(f"Fraud cases: {y.sum()} ({y.mean()*100:.2f}%)")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"\nTraining set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Scale features
    print("\nScaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest model
    print("\nTraining Random Forest model...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Evaluate model
    print("\nEvaluating model...")
    y_pred = model.predict(X_test_scaled)
    
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nAccuracy: {accuracy*100:.2f}%")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\nTop 10 Most Important Features:")
    print(feature_importance.head(10))
    
    # Save model and scaler
    print("\nSaving model and scaler...")
    model_dir = 'saved_models'
    os.makedirs(model_dir, exist_ok=True)
    
    with open(f'{model_dir}/fraud_detector.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    with open(f'{model_dir}/scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
    
    with open(f'{model_dir}/feature_columns.pkl', 'wb') as f:
        pickle.dump(feature_columns, f)
    
    print(f"Model saved to {model_dir}/fraud_detector.pkl")
    print(f"Scaler saved to {model_dir}/scaler.pkl")
    print(f"Feature columns saved to {model_dir}/feature_columns.pkl")
    
    return model, scaler, feature_columns

if __name__ == "__main__":
    train_fraud_detection_model()