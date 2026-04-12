# Installation & Deployment Guide

## Blockchain-Verified Explainable AI for Loan Approval System

---

## Prerequisites

### System Requirements
- **OS**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **RAM**: 8GB minimum
- **Storage**: 10GB free space
- **Processor**: Intel i5 / AMD Ryzen 5 equivalent

### Software Requirements
- **Python**: 3.9 or higher
- **Node.js**: 16.x or higher
- **npm**: 8.x or higher
- **Git**: 2.30 or higher

### Optional Tools
- **Docker**: For containerized deployment
- **PostgreSQL**: For production database

---

## Step 1: Clone/Setup Project

```bash
# Navigate to your workspace
cd c:\Users\knkre\OneDrive\Desktop\Micro

# Create project directory
mkdir blockchain-xai-loan
cd blockchain-xai-loan

# Initialize git (optional)
git init
```

---

## Step 2: Backend Setup

### 2.1 Install Python Dependencies

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### 2.2 Create Environment File

Create `.env` file in the `backend/` directory:

```bash
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
PORT=5000

# Database Configuration
DATABASE_URL=sqlite:///decisions.db
# For PostgreSQL: DATABASE_URL=postgresql://user:password@localhost/dbname

# Blockchain Configuration
WEB3_PROVIDER_URL=http://localhost:7545
# For Infura: WEB3_PROVIDER_URL=https://sepolia.infura.io/v3/YOUR_INFURA_KEY

# Smart Contract Configuration
CONTRACT_ADDRESS=0x...  # Fill after deployment
CONTRACT_ABI=[]         # Fill after deployment

# Account Configuration
PRIVATE_KEY=0x...       # Fill with your private key (Ganache/Infura)

# Optional
LOG_LEVEL=INFO
```

### 2.3 Test Backend

```bash
# Run Flask development server
python app.py

# Expected output:
# [INFO] Initializing components...
# [INFO] ML Model loaded and trained
# [INFO] SHAP Explainer initialized
# [INFO] Blockchain Handler initialized
# Running on http://0.0.0.0:5000
```

---

## Step 3: Blockchain Setup

### 3.1 Install Ganache (Local Ethereum)

**Option A: Ganache CLI**

```bash
# Install Ganache globally
npm install -g ganache-cli

# Run Ganache
ganache-cli --host 0.0.0.0 --port 7545

# Run Ganache with specific accounts
ganache-cli --host 0.0.0.0 --port 7545 --accounts 10 --deterministic
```

**Option B: Ganache GUI Application**

Download from: https://www.trufflesuite.com/ganache

---

### 3.2 Deploy Smart Contracts

```bash
# Navigate to smart_contracts directory
cd smart_contracts

# Install npm dependencies
npm install

# Compile contracts
npx hardhat compile

# Deploy to Ganache
npx hardhat run scripts/deploy.js --network ganache

# Expected output:
# Deploying LoanApprovalLog contract...
# LoanApprovalLog deployed to: 0x1234...
# Deployment info saved to: deployment-info.json
```

### 3.3 Update Backend Configuration

After deployment, update `.env` file:

```bash
# Copy from deployment-info.json
CONTRACT_ADDRESS=0x...
CONTRACT_ABI=[...]
PRIVATE_KEY=0x...  # From Ganache accounts
```

---

## Step 4: Frontend Setup

### 4.1 Install Node Dependencies

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Verify installation
npm list react react-dom
```

### 4.2 Configure API Endpoint

Ensure frontend can reach backend API. Update `frontend/src/components/LoanDecisionForm.js` if needed:

```javascript
// Should point to your backend
const response = await fetch('http://localhost:5000/api/predict', {
```

### 4.3 Start React Development Server

```bash
# Start frontend server
npm start

# Expected output:
# Compiled successfully!
# You can now view blockchain-xai-loan-frontend in the browser.
# Local: http://localhost:3000
```

---

## Step 5: Run Complete System

### Setup Multiple Terminals

**Terminal 1: Ganache (Ethereum Local Network)**
```bash
ganache-cli --host 0.0.0.0 --port 7545 --accounts 10 --deterministic
```

**Terminal 2: Smart Contracts Deployment** (one-time)
```bash
cd smart_contracts
npx hardhat run scripts/deploy.js --network ganache
# Copy contract address and ABI to backend's .env
```

**Terminal 3: Backend Server**
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python app.py
```

**Terminal 4: Frontend Server**
```bash
cd frontend
npm start
```

### Verify All Components

1. **Backend Health Check**
   ```bash
   curl http://localhost:5000/api/health
   ```

2. **Frontend Access**
   Open browser: `http://localhost:3000`

3. **Make Test Prediction**
   Use frontend form to submit test data

---

## Database Setup

### SQLite (Development - Default)

```bash
# Database file created automatically
# Located at: backend/decisions.db
```

### PostgreSQL (Production)

```bash
# Install PostgreSQL
# Create database
createdb blockchain_xai

# Update .env file
DATABASE_URL=postgresql://user:password@localhost/blockchain_xai

# Run migrations (if using Flask-Migrate)
# flask db init
# flask db migrate
# flask db upgrade
```

---

## Environment Configuration

### Development
```bash
FLASK_ENV=development
FLASK_DEBUG=True
```

### Production
```bash
FLASK_ENV=production
FLASK_DEBUG=False
```

---

## Docker Deployment (Optional)

### Create Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY backend/ .

EXPOSE 5000

CMD ["python", "app.py"]
```

### Build and Run

```bash
# Build image
docker build -t blockchain-xai-backend .

# Run container
docker run -p 5000:5000 \
  -e WEB3_PROVIDER_URL=http://blockchain:7545 \
  blockchain-xai-backend
```

---

## Testing

### Backend Tests

```bash
# Run tests (create tests/test_app.py first)
pytest backend/tests/

# Coverage report
pytest --cov=backend backend/tests/
```

### Smart Contract Tests

```bash
cdcd smart_contracts
npx hardhat test
```

### End-to-End Tests

```bash
# Test complete workflow from frontend to blockchain
pytest backend/tests/test_e2e.py -v
```

---

## Troubleshooting

### Issue: "Cannot connect to Ganache"
**Solution:**
- Ensure Ganache is running on port 7545
- Check firewall settings
- Verify `WEB3_PROVIDER_URL` in `.env`

### Issue: "Module not found" errors
**Solution:**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

npm install --force
```

### Issue: "CORS error in browser"
**Solution:**
- Backend already has CORS enabled via Flask-CORS
- Check that backend is serving on correct URL

### Issue: "Transaction failed on blockchain"
**Solution:**
- Check gas price and gas limit in smart contract
- Verify account has sufficient funds (Ganache)
- Check contract deployment status

### Issue: "ML model not training"
**Solution:**
```bash
# Verify scikit-learn installation
python -c "import sklearn; print(sklearn.__version__)"

# Reinstall if needed
pip install scikit-learn --upgrade
```

---

## Performance Optimization

### Backend
- Enable Flask caching for predictions
- Use model quantization
- Implement Redis for session management

### Frontend
- Enable gzip compression
- Minify JavaScript/CSS
- Optimize images

### Blockchain
- Use Polygon/Optimism for lower gas fees
- Implement batch recording of decisions

---

## Security Checklist

- [ ] Change default Ganache accounts in production
- [ ] Secure private keys (use environment variables)
- [ ] Enable HTTPS for production
- [ ] Implement authentication on API
- [ ] Validate all user inputs
- [ ] Use secure database credentials
- [ ] Enable smart contract audit

---

## Deployment to Production

### AWS EC2 Deployment

```bash
# SSH into instance
ssh -i key.pem ec2-user@instance-ip

# Install dependencies
sudo apt-get update
sudo apt-get install python3.9 nodejs npm

# Clone project
git clone <repo-url>
cd blockchain-xai-loan

# Setup backend with systemd
sudo cp backend.service /etc/systemd/system/
sudo systemctl start blockchain-xai-backend

# Setup frontend with Nginx
sudo apt-get install nginx
sudo cp frontend.nginx /etc/nginx/sites-available/default
sudo systemctl restart nginx
```

### Monitoring

```bash
# Monitor Flask logs
tail -f /var/log/blockchain-xai-backend.log

# Monitor system resources
htop
```

---

## Maintenance

### Regular Updates

```bash
# Update Python packages
pip install -r requirements.txt --upgrade

# Update Node packages
npm update

# Update smart contracts (test on Sepolia first)
npx hardhat run scripts/deploy.js --network sepolia
```

### Database Backup

```bash
# SQLite backup
cp backend/decisions.db decisions.db.backup

# PostgreSQL backup
pg_dump blockchain_xai > backup.sql
```

---

## Uninstallation

```bash
# Remove virtual environment
rm -rf backend/venv

# Remove node_modules
rm -rf frontend/node_modules smart_contracts/node_modules

# Remove database
rm backend/decisions.db

# Deactivate Ganache
pkill ganache-cli
```

---

## Support & Documentation

- **API Docs**: See `docs/API_DOCUMENTATION.md`
- **System Design**: See `docs/SYSTEM_DESIGN.md`
- **README**: See `README.md`
- **Smart Contract Code**: See `smart_contracts/contracts/LoanApprovalLog.sol`

---

## License

MIT License - See LICENSE file
