# Quick Fix Checklist

Use this to track implementation progress.

---

## Before Starting

- [ ] Read `FIX_PLAN.md` completely
- [ ] Back up `backend/app.py` 
- [ ] Back up `backend/database.py`
- [ ] Understand the 6 issues listed in `TECHNICAL_AUDIT_REPORT.md`

---

## Phase 1: Issue #1 - Blockchain Logging for Rule Rejections (30 min)

**File**: `backend/app.py`  
**Location**: Lines 279-298 (the rejection block)

### Tasks

- [ ] Find the section: `if not rules_valid:`
- [ ] After `db.session.commit()` call, add blockchain logging code (see FIX_PLAN.md)
- [ ] Test with: `age=4` should now show `blockchain.transaction_hash` NOT NULL
- [ ] Verify blockchain hash appears in response

**Validation Test**:
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 4,
    "income": 25000,
    "loan_amount": 50000,
    "credit_history": 1,
    "employment_years": 0,
    "existing_debt": 5000,
    "asset_value": 30000
  }'
```

Expected: 
- `"blockchain": { "transaction_hash": "0x...", "verified": true }`
- NOT NULL

---

## Phase 2: Issue #5 - Fix Hash Generation (20 min)

**File**: `backend/app.py`  
**Locations**: Lines 266-272 AND 316-322

### Tasks

- [ ] Find all instances of hash generation: `hashlib.sha256(json.dumps({...})`
- [ ] Remove `'timestamp': datetime.utcnow().isoformat()` from the data
- [ ] Replace with stable fields (features, decision, applicant_id)
- [ ] **DO NOT REMOVE THE HASH GENERATION - just change what goes into it**

**Example Change**:
```python
# BEFORE:
json.dumps({
    'features': features,
    'decision': decision,
    'timestamp': datetime.utcnow().isoformat()  # ← DELETE THIS LINE
}, sort_keys=True)

# AFTER:
json.dumps({
    'features': features,
    'decision': decision
    # timestamp removed
}, sort_keys=True)
```

---

## Phase 3: Issue #2 - Fix Verify Endpoint (40 min)

**File**: `backend/app.py`  
**Location**: Lines 326-343 (the verify_decision route)

### Tasks

- [ ] Replace the entire `verify_decision()` function with code from FIX_PLAN.md
- [ ] Add logic to reconstruct hash from local data
- [ ] Add comparison: `blockchain_hash == reconstructed_hash`
- [ ] Return explicit `tamper_detected` flag
- [ ] Test tampering scenario

**Validation Test - Tampering Detection**:

```bash
# Step 1: Make a prediction
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"age": 35, "income": 80000, "loan_amount": 15000, "credit_history": 5, "employment_years": 3, "existing_debt": 5000, "asset_value": 50000}' \
  | grep decision_id

# Note the decision_id (e.g., 42)

# Step 2: Call verify (should show verified: true)
curl http://localhost:5000/api/verify/42

# Step 3: Manually tamper with database:
# Using Python:
from backend.database import LoanDecision, db
decision = LoanDecision.query.get(42)
decision.decision = 'APPROVED'  # Change from REJECTED to APPROVED
db.session.commit()

# Step 4: Verify again
curl http://localhost:5000/api/verify/42
```

Expected: 
- Before tampering: `"tamper_detected": false`
- After tampering: `"tamper_detected": true`

---

## Phase 4: Issue #4 - Real SHAP Explanations (30 min)

**File**: `backend/app.py`  
**Locations**: Lines 285-290 (business rule rejection) AND after ML prediction

### Tasks

- [ ] For rule rejections: Replace `[0.0] * 7` with actual rule violations
- [ ] Create dictionary of failed rules and their status
- [ ] Return both:
  - `shap_values`: For ML decisions
  - `rule_violations`: For rule-rejected decisions

**Example**:
```python
# Rule rejection explanations
rule_explanations = {}
for rule_name, rule_status in validation_details.items():
    if rule_status != 'PASSED':
        rule_explanations[rule_name] = rule_status

# Store in database
shap_values=json.dumps(rule_explanations)
```

---

## Phase 5: Issue #6 - Ensure Hashes in Response (20 min)

**File**: `backend/app.py`  
**Locations**: All response sections (lines ~200, ~300, ~370)

### Tasks

- [ ] In every response, ensure `decision_hash` is included
- [ ] Add `blockchain_hash` field
- [ ] Add comparison object:
  ```python
  'validity_check': {
      'hashes_match': decision_hash == blockchain_address,
      'tamper_detected': decision_hash != blockchain_address
  }
  ```

---

## Phase 6: Verify No Regressions (20 min)

**File**: Run all tests

### Tasks

- [ ] Test 1: Valid applicant (age 35) → Should APPROVE or REJECT based on ML
- [ ] Test 2: Invalid age (age 4) → Should REJECT with blockchain hash
- [ ] Test 3: Verify endpoint on valid decision → Should show verified
- [ ] Test 4: Tamper database, verify again → Should show tampered
- [ ] Test 5: Audit trail → Should show all decisions
- [ ] Test 6: Explain endpoint → Should return SHAP values (not zeros)
- [ ] Test 7: Health check → Should show all components

**Quick Test Script**:
```bash
# Run all tests
cd blockchain-xai-loan

# Test 1: Health
curl http://localhost:5000/api/health

# Test 2: Valid prediction
curl -X POST http://localhost:5000/api/predict -H "Content-Type: application/json" \
  -d '{"age": 35, "income": 80000, "loan_amount": 15000, "credit_history": 5, "employment_years": 3, "existing_debt": 5000, "asset_value": 50000}'

# Test 3: Invalid prediction
curl -X POST http://localhost:5000/api/predict -H "Content-Type: application/json" \
  -d '{"age": 4, "income": 25000, "loan_amount": 50000, "credit_history": 1, "employment_years": 0, "existing_debt": 5000, "asset_value": 30000}'

# Test 4: Audit trail
curl http://localhost:5000/api/audit-trail

# Test 5: Verify
curl http://localhost:5000/api/verify/1
```

---

## What NOT to Change

- ✅ DO NOT modify smart contract (already correct)
- ✅ DO NOT modify web3_handler.py (already correct)
- ✅ DO NOT modify database.py schema (current schema is fine)
- ✅ DO NOT modify explainer.py (SHAP already works)
- ✅ DO NOT modify ML model (accuracy already good)

---

## Success Criteria

After ALL fixes complete:

- [ ] Rule rejections logged to blockchain
- [ ] Tampering Detected: YES (when DB modified, verify shows tampered)
- [ ] SHAP explanations are real numbers, not [0,0,0,0,0,0,0]
- [ ] All responses include decision_hash AND blockchain_hash
- [ ] Audit trail shows ALL decisions
- [ ] Health check shows all components healthy
- [ ] No HTTP 500 errors on valid/invalid input

---

## Estimated Timeline

| Phase | Task | Time | Status |
|-------|------|------|--------|
| 1 | Blockchain logging for rules | 30 min | ⏳ |
| 2 | Fix hash generation | 20 min | ⏳ |
| 3 | Fix verify endpoint | 40 min | ⏳ |
| 4 | Real SHAP explanations | 30 min | ⏳ |
| 5 | Response format | 20 min | ⏳ |
| 6 | Testing & validation | 30 min | ⏳ |
| **TOTAL** | | **2.5 hours** | |

---

## Next Steps

1. **Option A**: I implement all fixes in your code
2. **Option B**: You implement using this checklist, I review
3. **Option C**: We pair-code and do it together

**Recommendation**: Option A (I implement) to save time before viva

Let me know! 🚀

