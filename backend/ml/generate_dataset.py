import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_insurance_dataset(n_samples=5000):
    """
    Generate synthetic insurance fraud dataset
    """
    np.random.seed(42)
    random.seed(42)
    
    data = []
    
    for i in range(n_samples):
        # Generate policy start date (within last 2 years)
        policy_date = datetime.now() - timedelta(days=random.randint(1, 730))
        
        # Generate claim date
        days_after_policy = random.randint(1, 365)
        claim_date = policy_date + timedelta(days=days_after_policy)
        
        # Claim too soon after policy (suspicious)
        claim_too_soon = 1 if days_after_policy < 30 else 0
        
        # Vehicle age (0-15 years)
        vehicle_age = random.randint(0, 15)
        
        # Claim amount
        base_claim = random.uniform(5000, 100000)
        claim_amount = round(base_claim, 2)
        
        # Vehicle value
        vehicle_value = random.uniform(200000, 2000000)
        
        # Claim to value ratio (suspicious if too high)
        claim_to_value_ratio = claim_amount / vehicle_value
        
        # Previous claims (0-5)
        previous_claims = random.randint(0, 5)
        
        # Customer age
        customer_age = random.randint(18, 70)
        
        # Policy tenure in months
        policy_tenure = random.randint(1, 60)
        
        # Missing documents (0 or 1)
        missing_documents = random.choice([0, 0, 0, 1])
        
        # Image manipulation detected (0 or 1)
        image_manipulated = random.choice([0, 0, 0, 0, 1])
        
        # Reused image (0 or 1)
        image_reused = random.choice([0, 0, 0, 0, 1])
        
        # Damage severity score (1-10)
        damage_severity = random.randint(1, 10)
        
        # Damage location mismatch (0 or 1)
        damage_location_mismatch = random.choice([0, 0, 0, 1])
        
        # Old damage detected (0 or 1)
        old_damage_detected = random.choice([0, 0, 0, 1])
        
        # Description length (short descriptions are suspicious)
        description_length = random.randint(10, 500)
        description_too_short = 1 if description_length < 50 else 0
        
        # Weekend claim (slightly more suspicious)
        is_weekend_claim = 1 if claim_date.weekday() >= 5 else 0
        
        # Night time claim (10 PM - 6 AM)
        claim_hour = random.randint(0, 23)
        is_night_claim = 1 if claim_hour >= 22 or claim_hour <= 6 else 0
        
        # Calculate fraud probability based on features
        fraud_score = (
            claim_too_soon * 0.15 +
            (claim_to_value_ratio > 0.5) * 0.2 +
            (previous_claims > 2) * 0.1 +
            missing_documents * 0.15 +
            image_manipulated * 0.3 +
            image_reused * 0.25 +
            damage_location_mismatch * 0.15 +
            old_damage_detected * 0.12 +
            description_too_short * 0.08 +
            (damage_severity < 3 and claim_amount > 50000) * 0.2 +
            is_weekend_claim * 0.03 +
            is_night_claim * 0.05
        )
        
        # Add some randomness
        fraud_score += random.uniform(-0.1, 0.1)
        fraud_score = max(0, min(1, fraud_score))
        
        # Determine if fraud (threshold at 0.4)
        is_fraud = 1 if fraud_score > 0.4 else 0
        
        # Create record
        record = {
            'claim_id': f'CLM{i+1:06d}',
            'customer_age': customer_age,
            'vehicle_age': vehicle_age,
            'policy_tenure_months': policy_tenure,
            'claim_amount': claim_amount,
            'vehicle_value': vehicle_value,
            'claim_to_value_ratio': round(claim_to_value_ratio, 4),
            'previous_claims': previous_claims,
            'days_after_policy': days_after_policy,
            'claim_too_soon': claim_too_soon,
            'missing_documents': missing_documents,
            'damage_severity': damage_severity,
            'damage_location_mismatch': damage_location_mismatch,
            'old_damage_detected': old_damage_detected,
            'image_manipulated': image_manipulated,
            'image_reused': image_reused,
            'description_length': description_length,
            'description_too_short': description_too_short,
            'is_weekend_claim': is_weekend_claim,
            'is_night_claim': is_night_claim,
            'fraud_score': round(fraud_score, 4),
            'is_fraud': is_fraud
        }
        
        data.append(record)
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Print statistics
    print(f"Dataset generated with {n_samples} samples")
    print(f"Fraud cases: {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.2f}%)")
    print(f"Legitimate cases: {(1-df['is_fraud']).sum()} ({(1-df['is_fraud']).mean()*100:.2f}%)")
    
    return df

if __name__ == "__main__":
    # Generate dataset
    df = generate_insurance_dataset(5000)
    
    # Save to CSV
    output_path = '../data/generated_dataset.csv'
    df.to_csv(output_path, index=False)
    print(f"\nDataset saved to {output_path}")
    
    # Display first few rows
    print("\nFirst 5 rows:")
    print(df.head())
    
    # Display statistics
    print("\nDataset Statistics:")
    print(df.describe())