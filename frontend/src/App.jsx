import { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [formData, setFormData] = useState({
    customer_name: '',
    vehicle_number: '',
    policy_number: '',
    claim_amount: '',
    accident_description: '',
    customer_age: '',
    vehicle_age: '',
    policy_tenure_months: '',
    vehicle_value: '',
    previous_claims: '',
    days_after_policy: ''
  });
  
  const [image, setImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setImage(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setImagePreview(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const formDataToSend = new FormData();
      
      Object.keys(formData).forEach(key => {
        formDataToSend.append(key, formData[key]);
      });
      
      formDataToSend.append('image', image);

      const response = await axios.post(
        'http://localhost:8000/api/submit-claim',
        formDataToSend,
        {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        }
      );

      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error submitting claim. Please try again.');
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      customer_name: '',
      vehicle_number: '',
      policy_number: '',
      claim_amount: '',
      accident_description: '',
      customer_age: '',
      vehicle_age: '',
      policy_tenure_months: '',
      vehicle_value: '',
      previous_claims: '',
      days_after_policy: ''
    });
    setImage(null);
    setImagePreview(null);
    setResult(null);
    setError(null);
  };

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <h1>🚗 Vehicle Insurance Fraud Detection</h1>
          <p>Submit your insurance claim for automated fraud detection analysis</p>
        </header>

        {!result ? (
          <form onSubmit={handleSubmit} className="claim-form">
            <div className="form-section">
              <h2>Customer Information</h2>
              <div className="form-row">
                <div className="form-group">
                  <label>Customer Name *</label>
                  <input
                    type="text"
                    name="customer_name"
                    value={formData.customer_name}
                    onChange={handleInputChange}
                    required
                    placeholder="John Doe"
                  />
                </div>
                <div className="form-group">
                  <label>Customer Age *</label>
                  <input
                    type="number"
                    name="customer_age"
                    value={formData.customer_age}
                    onChange={handleInputChange}
                    required
                    min="18"
                    max="100"
                    placeholder="35"
                  />
                </div>
              </div>
            </div>

            <div className="form-section">
              <h2>Vehicle & Policy Details</h2>
              <div className="form-row">
                <div className="form-group">
                  <label>Vehicle Number *</label>
                  <input
                    type="text"
                    name="vehicle_number"
                    value={formData.vehicle_number}
                    onChange={handleInputChange}
                    required
                    placeholder="KA01AB1234"
                  />
                </div>
                <div className="form-group">
                  <label>Policy Number *</label>
                  <input
                    type="text"
                    name="policy_number"
                    value={formData.policy_number}
                    onChange={handleInputChange}
                    required
                    placeholder="POL123456"
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Vehicle Age (years) *</label>
                  <input
                    type="number"
                    name="vehicle_age"
                    value={formData.vehicle_age}
                    onChange={handleInputChange}
                    required
                    min="0"
                    max="30"
                    placeholder="5"
                  />
                </div>
                <div className="form-group">
                  <label>Vehicle Value (₹) *</label>
                  <input
                    type="number"
                    name="vehicle_value"
                    value={formData.vehicle_value}
                    onChange={handleInputChange}
                    required
                    min="1"
                    placeholder="500000"
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>Policy Tenure (months) *</label>
                  <input
                    type="number"
                    name="policy_tenure_months"
                    value={formData.policy_tenure_months}
                    onChange={handleInputChange}
                    required
                    min="1"
                    placeholder="12"
                  />
                </div>
                <div className="form-group">
                  <label>Days After Policy Start *</label>
                  <input
                    type="number"
                    name="days_after_policy"
                    value={formData.days_after_policy}
                    onChange={handleInputChange}
                    required
                    min="0"
                    placeholder="45"
                  />
                </div>
              </div>
            </div>

            <div className="form-section">
              <h2>Claim Information</h2>
              <div className="form-row">
                <div className="form-group">
                  <label>Claim Amount (₹) *</label>
                  <input
                    type="number"
                    name="claim_amount"
                    value={formData.claim_amount}
                    onChange={handleInputChange}
                    required
                    min="1"
                    placeholder="50000"
                  />
                </div>
                <div className="form-group">
                  <label>Previous Claims *</label>
                  <input
                    type="number"
                    name="previous_claims"
                    value={formData.previous_claims}
                    onChange={handleInputChange}
                    required
                    min="0"
                    placeholder="0"
                  />
                </div>
              </div>

              <div className="form-group full-width">
                <label>Accident Description *</label>
                <textarea
                  name="accident_description"
                  value={formData.accident_description}
                  onChange={handleInputChange}
                  required
                  rows="4"
                  placeholder="Describe the accident in detail (minimum 10 characters)..."
                />
              </div>
            </div>

            <div className="form-section">
              <h2>Damaged Vehicle Image</h2>
              <div className="form-group full-width">
                <label>Upload Image *</label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={handleImageChange}
                  required
                />
                {imagePreview && (
                  <div className="image-preview">
                    <img src={imagePreview} alt="Preview" />
                  </div>
                )}
              </div>
            </div>

            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            <button type="submit" className="submit-btn" disabled={loading}>
              {loading ? 'Analyzing Claim...' : 'Submit Claim for Analysis'}
            </button>
          </form>
        ) : (
          <div className="result-container">
            <div className={`result-card ${result.risk_level.toLowerCase()}`}>
              <h2>Analysis Results</h2>
              
              <div className="result-header">
                <div className="claim-id">
                  <strong>Claim ID:</strong> {result.claim_id}
                </div>
                <div className={`risk-badge ${result.risk_level.toLowerCase()}`}>
                  {result.risk_level} RISK
                </div>
              </div>

              <div className="result-status">
                <div className="status-icon">
                  {result.is_fraud ? '⚠️' : '✓'}
                </div>
                <p className="status-message">{result.message}</p>
              </div>

              <div className="result-details">
                <div className="detail-item">
                  <strong>Fraud Prediction:</strong>
                  <span className={result.is_fraud ? 'fraud' : 'legitimate'}>
                    {result.is_fraud ? 'FRAUDULENT' : 'LEGITIMATE'}
                  </span>
                </div>
                <div className="detail-item">
                  <strong>Fraud Probability:</strong>
                  <span>{(result.fraud_probability * 100).toFixed(2)}%</span>
                </div>
              </div>

              <div className="image-analysis">
                <h3>Image Analysis</h3>
                <div className="analysis-grid">
                  <div className="analysis-item">
                    <strong>Damage Severity:</strong>
                    <span>{result.image_analysis.damage_severity}/10</span>
                  </div>
                  <div className="analysis-item">
                    <strong>Manipulation Detected:</strong>
                    <span className={result.image_analysis.manipulation_detected ? 'warning' : 'safe'}>
                      {result.image_analysis.manipulation_detected ? 'Yes' : 'No'}
                    </span>
                  </div>
                  <div className="analysis-item">
                    <strong>Image Reused:</strong>
                    <span className={result.image_analysis.image_reused ? 'warning' : 'safe'}>
                      {result.image_analysis.image_reused ? 'Yes' : 'No'}
                    </span>
                  </div>
                  <div className="analysis-item">
                    <strong>ELA Score:</strong>
                    <span>{result.image_analysis.ela_score.toFixed(3)}</span>
                  </div>
                </div>
              </div>

              {(result.factors.high_risk_factors.length > 0 || 
                result.factors.medium_risk_factors.length > 0) && (
                <div className="risk-factors">
                  <h3>Risk Factors Detected</h3>
                  
                  {result.factors.high_risk_factors.length > 0 && (
                    <div className="factor-section high">
                      <h4>🔴 High Risk</h4>
                      <ul>
                        {result.factors.high_risk_factors.map((factor, index) => (
                          <li key={index}>{factor}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  
                  {result.factors.medium_risk_factors.length > 0 && (
                    <div className="factor-section medium">
                      <h4>🟡 Medium Risk</h4>
                      <ul>
                        {result.factors.medium_risk_factors.map((factor, index) => (
                          <li key={index}>{factor}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}

              <button onClick={resetForm} className="submit-btn">
                Analyze Another Claim
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;