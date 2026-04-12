# Quick Start Guide

## Quick Start - Get Running in 10 Minutes

### 1. Open 4 Terminal Windows

#### Terminal 1: Start Ganache
```bash
ganache-cli --host 0.0.0.0 --port 7545 --accounts 10 --deterministic
```
Leave this running.

#### Terminal 2: Deploy Smart Contracts
```bash
cd blockchain-xai-loan/smart_contracts
npm install
npx hardhat compile
npx hardhat run scripts/deploy.js --network ganache
```

Copy the contract address from output and save it.

#### Terminal 3: Start Backend
```bash
cd blockchain-xai-loan/backend

# First time setup
python -m venv venv
venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # macOS/Linux

pip install -r requirements.txt

# Create .env file with contract info
# (See backend/.env.example for template)

python app.py
```

#### Terminal 4: Start Frontend
```bash
cd blockchain-xai-loan/frontend

npm install
npm start
```

### 2. Test the System

Open `http://localhost:3000` in browser

**Test Case:**
```
Age: 35
Income: 50000
Loan Amount: 15000
Credit History: 5
Employment Years: 3
Existing Debt: 5000
Asset Value: 30000
```

Click "Get Decision & Explanation"

### 3. Expected Output

✅ **Decision**: APPROVED  
✅ **Confidence**: 85%+  
✅ **SHAP Explanations**: Feature importance  
✅ **Blockchain**: Transaction hash shown  
✅ **Verification**: ✓ Verified on Blockchain

---

## Key Features to Explore

1. **Make Predictions** - Test loan decisions
2. **View Explanations** - See SHAP values for each feature
3. **Check Audit Trail** - View all decisions
4. **Verify Blockchain** - Confirm immutability

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 7545 already in use | `ganache-cli --port 7546` |
| Module not found | `pip install -r requirements.txt --upgrade` |
| CORS error | Ensure backend is on `localhost:5000` |
| Contract not found | Copy contract address to `.env` |

---

## Next Steps

1. Read full documentation: `docs/INSTALLATION_GUIDE.md`
2. Understand architecture: `docs/SYSTEM_DESIGN.md`
3. Explore API: `docs/API_DOCUMENTATION.md`
4. Review code documentation

## Project Structure

```
blockchain-xai-loan/
├── backend/              # Flask API
│   ├── app.py           # Main application
│   ├── models/          # ML model
│   ├── explainer.py     # SHAP
│   └── blockchain/      # Ethereum integration
├── frontend/            # React UI
│   └── src/
│       ├── components/  # React components
│       └── App.js       # Main app
├── smart_contracts/     # Solidity contracts
│   └── contracts/
│       └── LoanApprovalLog.sol
├── docs/                # Documentation
└── README.md
```

---

**Enjoy exploring Blockchain-Verified Explainable AI! 🚀**
