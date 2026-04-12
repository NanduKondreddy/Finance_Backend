# System Design Document

## Blockchain-Verified Explainable AI for Trustworthy Decision Support Systems

### 1. Executive Summary

This microproject implements a comprehensive system that integrates **Explainable AI (XAI)** with **Blockchain** technology to create trustworthy, verifiable, and immutable loan approval decisions. The system addresses critical challenges in AI-based decision systems:

- **Transparency**: SHAP explanations provide insights into model decisions
- **Auditability**: Blockchain creates an immutable audit trail
- **Integrity**: Cryptographic verification ensures data hasn't been tampered with
- **Accountability**: Complete traceability of all decisions
- **Compliance**: Support for regulatory requirements (GDPR, Fair Lending, etc.)

---

### 2. Problem Statement

#### Challenges with Current AI Decision Systems:

1. **Lack of Transparency**: Users don't understand why they were approved/rejected
2. **No Auditability**: Decisions can be modified retrospectively
3. **Vulnerability to Tampering**: Centralized databases are vulnerable
4. **Regulatory Non-Compliance**: Difficult to prove fairness and non-discrimination
5. **Lost Accountability**: No clear audit trail

#### Proposed Solution:

Combine XAI (SHAP) + Blockchain (Ethereum) to create:
- **Understandable Decisions**: SHAP explains feature contributions
- **Immutable Records**: Blockchain ensures permanence
- **Verifiable Authenticity**: Cryptographic proofs
- **Complete Audit Trail**: Every decision action is recorded
- **Regulatory Compliance**: Data integrity guarantees

---

### 3. System Architecture

#### 3.1 Overall Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                   End User Layer                        │
│  (React Frontend - Browser Interface)                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ REST API (HTTP/JSON)
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Application Layer                          │
│  (Flask Backend - Business Logic)                       │
├─────────────┬──────────────┬───────────────┬───────────┤
│ ML Model    │ SHAP         │ Web3 Handler  │ Database  │
│ (Credit     │ Explainer    │ (Ethereum)    │ (SQLite   │
│ Scoring)    │ (XAI)        │               │ /Postgres)│
└─────────────┴──────────────┴───────────────┴─────┬─────┘
                                                   │
                                    ┌──────────────┴─────────────┐
                                    ▼                            ▼
                    ┌──────────────────────────┐  ┌────────────────────┐
                    │  Local Database          │  │  Ethereum Network  │
                    │  (Decision Storage)      │  │  (Smart Contract)  │
                    └──────────────────────────┘  └────────────────────┘
```

#### 3.2 Component Details

##### **Frontend Layer** (React)
- `LoanDecisionForm.js` - Applicant data input
- `DecisionDisplay.js` - Shows decision + SHAP explanations
- `AuditTrail.js` - Decision history and verification
- Dashboard and visualization

##### **Backend Layer** (Python Flask)
- `models/credit_model.py` - ML model for loan decisions
- `explainer.py` - SHAP explanations engine
- `blockchain/web3_handler.py` - Ethereum integration
- `app.py` - REST API endpoints
- `database.py` - Decision storage

##### **Blockchain Layer** (Ethereum)
- `LoanApprovalLog.sol` - Smart contract
- Immutable decision records
- Event logging and verification

##### **Data Layer** (Database)
- Local decisions database
- Blockchain transaction records
- Audit trail information

---

### 4. Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 18+ | User interface |
| **Styling** | CSS3 | Responsive design |
| **Communication** | Axios, Fetch API | API calls |
| **Backend** | Flask 2.3+ | REST API server |
| **Database** | SQLAlchemy, SQLite | Data persistence |
| **ML Model** | Scikit-learn | Random Forest classification |
| **Explainability** | SHAP 0.42+ | XAI explanations |
| **Blockchain** | Ethereum | Distributed ledger |
| **Smart Contracts** | Solidity 0.8+ | Decision logging |
| **Web3 Integration** | Web3.py 6.9+ | Ethereum interaction |
| **Local Testnet** | Ganache | Development environment |
| **Smart Contract Dev** | Hardhat | Solidity compilation/deployment |

---

### 5. Data Flow

#### 5.1 Credit Decision Request Flow

```
┌─────────────────────────────────────────────────────────┐
│ Step 1: User submits loan application form              │
│ (Age, Income, Loan Amount, Credit History, etc.)        │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
    ┌────────────────────────────────────────────┐
    │ Step 2: Backend receives and validates     │
    │ form data                                  │
    └────────────────────┬───────────────────────┘
                         │
                         ▼
        ┌──────────────────────────────────────┐
        │ Step 3: ML model predicts decision   │
        │ (APPROVED/REJECTED)                  │
        └──────────────────┬───────────────────┘
                           │
                           ▼
            ┌──────────────────────────────────┐
            │ Step 4: SHAP generates          │
            │ feature explanations            │
            └──────────────────┬───────────────┘
                               │
                               ▼
                ┌──────────────────────────────┐
                │ Step 5: Decision hash        │
                │ computed (SHA256)            │
                └──────────────────┬───────────┘
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │ Step 6: Log on blockchain│
                    │ via smart contract       │
                    └──────────────────┬───────┘
                                       │
                                       ▼
                        ┌──────────────────────────┐
                        │ Step 7: Return result to │
                        │ user with proofs        │
                        └──────────────────────────┘
```

---

### 6. Database Schema

#### LoanDecision Table
```sql
CREATE TABLE loan_decisions (
    id INTEGER PRIMARY KEY,
    applicant_data JSON NOT NULL,
    decision VARCHAR(50) NOT NULL,
    probability FLOAT NOT NULL,
    decision_hash VARCHAR(255) UNIQUE NOT NULL,
    shap_values JSON,
    blockchain_hash VARCHAR(255),
    blockchain_verified BOOLEAN DEFAULT FALSE,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### BlockchainRecord Table
```sql
CREATE TABLE blockchain_records (
    id INTEGER PRIMARY KEY,
    decision_id INTEGER FOREIGN KEY,
    transaction_hash VARCHAR(255) UNIQUE NOT NULL,
    block_number INTEGER,
    gas_used INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50)
);
```

---

### 7. API Endpoints

### POST `/api/predict`
Get loan decision with SHAP explanations

**Request:**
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
    "decision_id": 1,
    "decision": "APPROVED",
    "probability": 0.85,
    "explanations": {
        "feature_names": ["Age", "Income", ...],
        "shap_values": [0.1, 0.2, ...],
        "base_value": 0.5
    },
    "blockchain": {
        "verified": true,
        "transaction_hash": "0x..."
    }
}
```

### GET `/api/verify/<decision_id>`
Verify decision on blockchain

### GET `/api/audit-trail?page=1&limit=100`
Retrieve decision history

### POST `/api/explain`
Get detailed SHAP explanations

### GET `/api/health`
Check system status

---

### 8. Smart Contract Details

#### Key Functions

**`logDecision(decisionHash, decision, probability)`**
- Records decision immutably
- Requires authorization
- Emits `DecisionLogged` event

**`getDecision(decisionHash)`**
- Retrieves decision from blockchain
- Returns decision, probability, timestamp

**`verifyDecision(decisionHash)`**
- Verifies decision integrity
- Adds audit trail entry
- Emits `DecisionVerified` event

**`getAuditTrail(decisionHash)`**
- Returns complete verification history
- Shows who verified and when

---

### 9. SHAP Explanation Mechanism

#### How SHAP Works in This System:

1. **Background Data Preparation**
   - Generate 100 representative samples
   - Reflect realistic applicant profiles

2. **Shapley Value Calculation**
   - Compute contribution of each feature
   - Use KernelExplainer for model-agnostic approach

3. **Feature Importance Ranking**
   - Sort features by absolute SHAP value
   - Display visual representation

4. **Interpretation**
   - Convert raw values to human-readable text
   - Example: "Income is strong factor for approval"

#### Example Output:
```
Base Value: 0.45
Feature Contributions:
- Income: +0.15 (Positive - increases approval chance)
- Credit History: +0.12 (Positive)
- Age: +0.08 (Positive)
- Existing Debt: -0.10 (Negative - reduces approval chance)
```

---

### 10. Security Considerations

1. **Data Integrity**
   - SHA256 hashing for decision verification
   - Blockchain immutability guarantee

2. **Access Control**
   - Authorization checks on blockchain
   - Flask authentication (can be extended)

3. **Data Privacy**
   - Hash sensitive data before blockchain storage
   - Keep detailed records in database only

4. **Smart Contract Security**
   - Input validation on all functions
   - Access control modifiers
   - Safe integer operations

---

### 11. Testing Recommendations

#### Unit Tests
- ML model prediction accuracy
- SHAP explanation generation
- Blockchain transaction handling
- API endpoint functionality

#### Integration Tests
- End-to-end decision flow
- Database operations
- Smart contract interactions

#### System Tests
- Load testing for multiple concurrent requests
- Blockchain network reliability
- Frontend-backend communication

---

### 12. Deployment Architecture

### Development Setup
```
Local Machine
├── Ganache (Ethereum local testnet)
├── Backend (Flask on localhost:5000)
├── Frontend (React on localhost:3000)
└── Database (SQLite)
```

### Production Setup (Future)
```
Cloud Infrastructure
├── Ethereum Mainnet/Testnet
├── Backend Server (AWS/Azure)
├── Frontend CDN
├── PostgreSQL Database
└── Load Balancer
```

---

### 13. Performance Metrics

| Metric | Target | Unit |
|--------|--------|------|
| Prediction Time | < 500 | ms |
| Blockchain Confirmation | < 30 | seconds |
| API Response Time | < 1000 | ms |
| SHAP Generation | < 2000 | ms |
| System Accuracy | > 85% | % |
| Audit Trail Query | < 100 | ms |

---

### 14. Future Enhancements

1. **Multi-Model Support**
   - Support different ML models
   - Ensemble decision making

2. **Advanced XAI**
   - Counterfactual explanations
   - Influence functions
   - Decision trees visualization

3. **Privacy Features**
   - Zero-knowledge proofs
   - Differential privacy integration

4. **Scalability**
   - Layer 2 solutions (Polygon/Optimism)
   - Off-chain data storage (IPFS)

5. **Compliance**
   - GDPR right to be forgotten
   - Fair lending audit reports
   - Regulatory dashboards

---

### 15. Conclusion

This system demonstrates the practical integration of **Explainable AI** and **Blockchain** to create trustworthy decision-making systems. By combining:

- **SHAP** for transparency
- **Blockchain** for immutability
- **Smart Contracts** for automation
- **Modern Frontend** for user experience

We achieve a comprehensive solution for regulatory-compliant, auditable, and transparent loan approval decisions.
