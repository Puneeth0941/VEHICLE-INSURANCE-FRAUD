from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import shutil
import os
from datetime import datetime
import uuid

from app.ml_model import FraudDetectionModel
from app.image_analyzer import ImageAnalyzer
from app.schemas import ClaimResponse

# Initialize FastAPI app
app = FastAPI(title="Vehicle Insurance Fraud Detection API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML model and image analyzer
fraud_model = FraudDetectionModel()
image_analyzer = ImageAnalyzer()

# Create uploads directory
os.makedirs("uploads", exist_ok=True)

@app.get("/")
def read_root():
    return {
        "message": "Vehicle Insurance Fraud Detection API",
        "status": "running",
        "endpoints": {
            "submit_claim": "/api/submit-claim",
            "health": "/health"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/submit-claim", response_model=ClaimResponse)
async def submit_claim(
    image: UploadFile = File(...),
    customer_name: str = Form(...),
    vehicle_number: str = Form(...),
    policy_number: str = Form(...),
    claim_amount: float = Form(...),
    accident_description: str = Form(...),
    customer_age: int = Form(...),
    vehicle_age: int = Form(...),
    policy_tenure_months: int = Form(...),
    vehicle_value: float = Form(...),
    previous_claims: int = Form(...),
    days_after_policy: int = Form(...)
):
    try:
        # Validate inputs
        if claim_amount <= 0:
            raise HTTPException(status_code=400, detail="Claim amount must be positive")
        
        if vehicle_value <= 0:
            raise HTTPException(status_code=400, detail="Vehicle value must be positive")
        
        if customer_age < 18 or customer_age > 100:
            raise HTTPException(status_code=400, detail="Invalid customer age")
        
        if len(accident_description) < 10:
            raise HTTPException(status_code=400, detail="Accident description too short")
        
        # Generate unique claim ID
        claim_id = f"CLM{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"
        
        # Save uploaded image
        file_extension = os.path.splitext(image.filename)[1]
        image_filename = f"{claim_id}{file_extension}"
        image_path = os.path.join("uploads", image_filename)
        
        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        
        # Analyze image
        print("Analyzing image...")
        image_analysis = image_analyzer.full_analysis(image_path)
        
        # Prepare claim data
        claim_data = {
            'customer_name': customer_name,
            'vehicle_number': vehicle_number,
            'policy_number': policy_number,
            'claim_amount': claim_amount,
            'accident_description': accident_description,
            'customer_age': customer_age,
            'vehicle_age': vehicle_age,
            'policy_tenure_months': policy_tenure_months,
            'vehicle_value': vehicle_value,
            'previous_claims': previous_claims,
            'days_after_policy': days_after_policy
        }
        
        # Predict fraud
        print("Predicting fraud...")
        is_fraud, fraud_probability, risk_factors = fraud_model.predict(
            claim_data, image_analysis
        )
        
        # Get risk level
        risk_level = fraud_model.get_risk_level(fraud_probability)
        
        # Prepare response message
        if is_fraud:
            message = f"⚠️ HIGH RISK: This claim shows strong indicators of fraud. Fraud probability: {fraud_probability*100:.1f}%"
        elif risk_level == "MEDIUM":
            message = f"⚠️ MEDIUM RISK: This claim requires additional verification. Fraud probability: {fraud_probability*100:.1f}%"
        else:
            message = f"✓ LOW RISK: This claim appears legitimate. Fraud probability: {fraud_probability*100:.1f}%"
        
        # Combine all factors
        all_factors = {
            'high_risk_factors': risk_factors['high_risk'],
            'medium_risk_factors': risk_factors['medium_risk'],
            'low_risk_factors': risk_factors['low_risk'],
            'total_risk_factors': len(risk_factors['high_risk']) + len(risk_factors['medium_risk'])
        }
        
        response = ClaimResponse(
            claim_id=claim_id,
            is_fraud=is_fraud,
            fraud_probability=round(fraud_probability, 4),
            risk_level=risk_level,
            factors=all_factors,
            message=message,
            image_analysis={
                'damage_severity': image_analysis['damage_severity'],
                'manipulation_detected': image_analysis['manipulation_detected'],
                'image_reused': image_analysis['image_reused'],
                'ela_score': image_analysis['ela_score']
            }
        )
        
        return response
    
    except Exception as e:
        print(f"Error processing claim: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing claim: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)