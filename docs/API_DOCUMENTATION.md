# API Documentation

## Blockchain-Verified Explainable AI - REST API

### Base URL
```
http://localhost:5000
```

---

## Endpoints

### 1. Health Check

**GET** `/api/health`

Check system health and component status.

**Response:**
```json
{
    "status": "healthy",
    "model_loaded": true,
    "explainer_ready": true,
    "blockchain_connected": true,
    "timestamp": "2024-04-08T10:30:45.123456"
}
```

**Status Codes:**
- `200` - System healthy
- `500` - System error

---

### 2. Predict Loan Decision

**POST** `/api/predict`

Generate loan approval decision with SHAP explanations.

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
    "age": 35,
    "income": 50000,
    "loan_amount": 15000,
    "credit_history": 5,
    "employment_years": 3,
    "existing_debt": 5000,
    "asset_value": 30000
}
```

**Field Descriptions:**
- `age` (number): Applicant age in years (20-70)
- `income` (number): Annual income in USD (20000-200000)
- `loan_amount` (number): Requested loan amount in USD (5000-150000)
- `credit_history` (number): Years of credit history (0-10)
- `employment_years` (number): Years of employment (0-40)
- `existing_debt` (number): Current debt obligation in USD (0-50000)
- `asset_value` (number): Total asset value in USD (0-500000)

**Response:**
```json
{
    "decision_id": 1,
    "decision": "APPROVED",
    "probability": 0.87,
    "confidence": 0.87,
    "decision_hash": "a1b2c3d4e5f6...",
    "explanations": {
        "feature_names": [
            "Age",
            "Income",
            "Loan Amount",
            "Credit History",
            "Employment Years",
            "Existing Debt",
            "Asset Value"
        ],
        "shap_values": [0.05, 0.12, -0.03, 0.08, 0.06, -0.02, 0.10],
        "base_value": 0.50
    },
    "blockchain": {
        "verified": true,
        "transaction_hash": "0x1a2b3c4d5e6f7g8h9i0j",
        "timestamp": "2024-04-08T10:30:45.123456"
    }
}
```

**Status Codes:**
- `200` - Prediction successful
- `400` - Missing or invalid fields
- `500` - Server error

**Example Request (cURL):**
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 35,
    "income": 50000,
    "loan_amount": 15000,
    "credit_history": 5,
    "employment_years": 3,
    "existing_debt": 5000,
    "asset_value": 30000
  }'
```

---

### 3. Verify Decision

**GET** `/api/verify/<decision_id>`

Verify a specific decision on blockchain.

**Path Parameters:**
- `decision_id` (integer): ID of the decision to verify

**Response:**
```json
{
    "decision_id": 1,
    "decision": "APPROVED",
    "blockchain_verified": true,
    "blockchain_data": {
        "decision_hash": "a1b2c3d4e5f6...",
        "decision": "APPROVED",
        "probability": 87,
        "timestamp": 1712567445,
        "exists": true
    },
    "timestamp": "2024-04-08T10:30:45.123456"
}
```

**Status Codes:**
- `200` - Verification successful
- `404` - Decision not found
- `500` - Server error

---

### 4. Get Audit Trail

**GET** `/api/audit-trail`

Retrieve decision history with pagination.

**Query Parameters:**
- `page` (integer, optional): Page number (default: 1)
- `limit` (integer, optional): Items per page (default: 100, max: 1000)

**Response:**
```json
{
    "audit_trail": [
        {
            "id": 1,
            "decision": "APPROVED",
            "probability": 0.87,
            "blockchain_verified": true,
            "timestamp": "2024-04-08T10:30:45.123456"
        },
        {
            "id": 2,
            "decision": "REJECTED",
            "probability": 0.35,
            "blockchain_verified": true,
            "timestamp": "2024-04-08T10:25:30.654321"
        }
    ],
    "total": 42,
    "pages": 1,
    "current_page": 1
}
```

**Status Codes:**
- `200` - Success
- `500` - Server error

---

### 5. Get Detailed Explanations

**POST** `/api/explain`

Get detailed SHAP explanations for features.

**Request Body:**
```json
{
    "age": 35,
    "income": 50000,
    "loan_amount": 15000,
    "credit_history": 5,
    "employment_years": 3,
    "existing_debt": 5000,
    "asset_value": 30000
}
```

**Response:**
```json
{
    "base_value": 0.50,
    "feature_importance": [
        {
            "feature": "Income",
            "shap_value": 0.12,
            "contribution": "Positive"
        },
        {
            "feature": "Asset Value",
            "shap_value": 0.10,
            "contribution": "Positive"
        },
        {
            "feature": "Existing Debt",
            "shap_value": -0.02,
            "contribution": "Negative"
        }
    ],
    "total_features": 7
}
```

**Status Codes:**
- `200` - Success
- `400` - Invalid input
- `500` - Server error

---

### 6. Blockchain Status

**GET** `/api/blockchain/status`

Check blockchain connection and status.

**Response:**
```json
{
    "connected": true,
    "chain_id": 5777,
    "gas_price": "2000000000",
    "timestamp": "2024-04-08T10:30:45.123456"
}
```

**Status Codes:**
- `200` - Success
- `500` - Connection error

---

## Error Responses

### Standard Error Format

```json
{
    "error": "Error message describing what went wrong"
}
```

### Common Error Codes

| Status | Error | Cause |
|--------|-------|-------|
| 400 | Missing required fields | Invalid request body |
| 400 | Invalid hash format | Decision hash incorrect length |
| 404 | Decision not found | Decision ID doesn't exist |
| 500 | Internal server error | Unexpected server error |
| 500 | Blockchain connection failed | Network unreachable |

---

## Request Examples

### Python

```python
import requests
import json

BASE_URL = "http://localhost:5000"

# Make prediction
payload = {
    "age": 35,
    "income": 50000,
    "loan_amount": 15000,
    "credit_history": 5,
    "employment_years": 3,
    "existing_debt": 5000,
    "asset_value": 30000
}

response = requests.post(f"{BASE_URL}/api/predict", json=payload)
result = response.json()

print(f"Decision: {result['decision']}")
print(f"Probability: {result['probability']}")
print(f"Blockchain Verified: {result['blockchain']['verified']}")
```

### JavaScript/Node.js

```javascript
const axios = require('axios');

const BASE_URL = "http://localhost:5000";

const payload = {
    age: 35,
    income: 50000,
    loan_amount: 15000,
    credit_history: 5,
    employment_years: 3,
    existing_debt: 5000,
    asset_value: 30000
};

axios.post(`${BASE_URL}/api/predict`, payload)
    .then(response => {
        console.log(`Decision: ${response.data.decision}`);
        console.log(`Probability: ${response.data.probability}`);
        console.log(`Blockchain Verified: ${response.data.blockchain.verified}`);
    })
    .catch(error => {
        console.error('Error:', error.message);
    });
```

### cURL

```bash
# Health check
curl http://localhost:5000/api/health

# Make prediction
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"age":35,"income":50000,"loan_amount":15000,"credit_history":5,"employment_years":3,"existing_debt":5000,"asset_value":30000}'

# Get audit trail
curl "http://localhost:5000/api/audit-trail?page=1&limit=50"

# Verify decision
curl "http://localhost:5000/api/verify/1"
```

---

## Authentication (Future)

Currently, the API doesn't require authentication. In production, implement:

- JWT Bearer tokens
- API keys
- OAuth2

---

## Rate Limiting (Future)

Recommended rate limits per IP:
- 100 requests per minute for `/api/predict`
- 1000 requests per minute for other endpoints

---

## CORS Headers

Requests from different origins (like React frontend on port 3000):

```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, OPTIONS
Access-Control-Allow-Headers: Content-Type
```

---

## Changelog

### Version 1.0 (Current)
- Initial API release
- Prediction, verification, audit trail endpoints
- Blockchain integration

---

## Support

For issues or questions, refer to:
- System Design Document: `docs/SYSTEM_DESIGN.md`
- README: `README.md`
