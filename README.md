# Blockchain-Verified Explainable AI for Trustworthy Decision Support Systems

## Project Overview

This microproject implements a secure framework integrating **Explainable AI (XAI)** with **Blockchain** technology for trustworthy loan approval decisions. It ensures immutable, verifiable, and transparent decision-making processes.

### Key Features

✅ **Explainable AI (SHAP)**: Provides detailed explanations for each loan decision  
✅ **Ethereum Blockchain**: Immutable record of all decisions  
✅ **Smart Contracts**: Automated decision logging and verification  
✅ **Full-Stack Application**: Flask backend + React frontend  
✅ **Audit Trail**: Complete decision history with blockchain verification  
✅ **API-First Design**: RESTful APIs for easy integration  

## Project Architecture

```
┌─────────────────┐
│  React Frontend │ (Decision Requests, Explanations, Audit Trail)
└────────┬────────┘
         │
┌────────▼──────────────┐
│  Flask Backend        │ (ML Model, SHAP Explainer, Blockchain Integration)
├──────────────────────┤
│ - Credit Score Model │
│ - SHAP Explanations  │
│ - Web3 Integration   │
│ - PostgreSQL DB      │
└────────┬──────────────┘
         │
┌────────▼──────────────────┐
│  Ethereum Blockchain      │ (Smart Contract, Immutable Records)
├───────────────────────────┤
│ - LoanApprovalLog.sol     │
│ - Decision Storage        │
│ - Audit Verification      │
└───────────────────────────┘
```

## Technology Stack

| Component        | Technology          |
|------------------|-------------------|
| **Backend**      | Python 3.9+, Flask |
| **ML Model**     | Scikit-learn       |
| **Explainability** | SHAP             |
| **Blockchain**   | Ethereum, Solidity |
| **Web3**         | Web3.py            |
| **Database**     | PostgreSQL/SQLite  |
| **Frontend**     | React 18+          |
| **Smart Contracts** | Truffle/Hardhat |

## Installation & Setup

### Prerequisites
- Python 3.9+
- Node.js 16+
- npm or yarn
- PostgreSQL (optional, SQLite used by default)
- Ganache or Infura (for Ethereum)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start Flask server
python app.py
```

### Smart Contracts Setup

```bash
cd smart_contracts
npm install
# Configure network in hardhat.config.js
npx hardhat compile
npx hardhat deploy --network ganache  # or your preferred network
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

## Project Components

### 1. **Backend** (`/backend`)
- `app.py` - Flask application
- `models/` - ML model training and inference
- `blockchain/` - Web3 integration
- `explainer.py` - SHAP explanations
- `database.py` - Database operations

### 2. **Smart Contracts** (`/smart_contracts`)
- `LoanApprovalLog.sol` - Main contract for storing decisions
- `AuditTrail.sol` - Verification and audit functionality

### 3. **Frontend** (`/frontend`)
- React components for decision requests
- SHAP explanation visualization
- Blockchain verification UI
- Audit trail explorer

### 4. **Documentation** (`/docs`)
- System Design Document
- API Documentation
- Deployment Guide
- Research Paper Template

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/predict` | POST | Get loan decision with SHAP explanations |
| `/api/verify` | GET | Verify decision on blockchain |
| `/api/audit-trail` | GET | Retrieve decision history |
| `/api/explain` | GET | Get detailed SHAP explanations |
| `/api/blockchain/status` | GET | Check blockchain connection |

## Workflow

1. **User submits loan application** via React frontend
2. **Backend processes request** using ML model
3. **SHAP generates explanations** for decision
4. **Decision logged on blockchain** via smart contract
5. **Immutable record created** with hash and timestamp
6. **User receives decision + explanation + blockchain proof**

## Dataset Used

The project uses a **Loan Approval Dataset** with features like:
- Age, Income, Loan Amount
- Credit History, Employment Years
- Existing Debt, Asset Value

## Evaluation Metrics

- **Model Accuracy**: Classification metrics (Precision, Recall, F1-Score)
- **Explainability**: SHAP value coverage
- **Blockchain Verification**: Transaction confirmation rate
- **System Performance**: Response time, throughput

## Key Research Contributions

1. **Integration of XAI + Blockchain** for trustworthy decisions
2. **SHAP-based explanations** stored immutably on blockchain
3. **Audit trail mechanism** for regulatory compliance
4. **Smart contract-based automated logging**

## How to Run Complete System

```bash
# Terminal 1: Start Ganache (Local Ethereum)
ganache-cli

# Terminal 2: Deploy Smart Contracts
cd smart_contracts && npx hardhat deploy --network ganache

# Terminal 3: Start Flask Backend
cd backend && python app.py

# Terminal 4: Start React Frontend
cd frontend && npm start
```

Access at: `http://localhost:3000`

## References

- SHAP Documentation: https://shap.readthedocs.io/
- Web3.py: https://web3py.readthedocs.io/
- Ethereum Docs: https://ethereum.org/developers
- Flask: https://flask.palletsprojects.com/

## License

MIT License - Feel free to use and modify

## Author

M.Tech AIDS Microproject - Blockchain-Verified XAI
