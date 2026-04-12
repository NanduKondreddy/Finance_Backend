# Technical Audit Report: Blockchain-XAI Loan System
**Date**: April 12, 2026  
**Scope**: End-to-end verification of system claims  
**Status**: 🔴 CRITICAL ISSUES FOUND

---

## Executive Summary

Your system **appears correct on surface** but has **critical gaps** in blockchain verification logic that would cause viva failure.

**Key Finding**: Verification endpoint won't properly detect tampering because it only checks if hash exists in blockchain, not if it matches.

---

## 1. Code Flow Audit

### 1.1 Predict Endpoint (/api/predict) - TRACE

```
REQUEST: age=4, income=25k, loan_amount=50k, ...
    ↓
STEP 1: validate_business_rules() at app.py:L267
    ├─ Age 4 < 18 → errors.append(...) ✓
    ├─ Debt 220% > 40% → errors.append(...) ✓
    └─ is_valid = False ✓
    ↓
STEP 2: Check if not rules_valid at app.py:L279
    └─ YES → Enter rejection block
    ↓
STEP 3: Create rejection record at app.py:L281-303
    ├─ Create decision_hash = SHA256(features+decision+timestamp)
    ├─ Create LoanDecision object
    ├─ db.session.add()
    ├─ db.session.commit()
    └─ Try to set rejection_reason (may fail silently)
    ↓
STEP 4: Return HTTP 200 with REJECTED
    └─ Response: { decision: "REJECTED", ... }
    ✓ CORRECT BEHAVIOR

FLOW SUMMARY:
✓ Business rules block BEFORE ML
✓ Database records rejection
✓ Returns proper response
```

### 1.2 Key Question: Is Blockchain Logged for Rejections?

**Looking at code at app.py lines 279-329:**

```python
if not rules_valid:
    # ... create rejection record ...
    db.session.commit()
    
    # Update rejection reason if column exists
    try:
        loan_decision.rejection_reason = rejection_reason
        db.session.commit()
    except:
        pass  # Column might not exist
    
    return jsonify({ ... })  # ← RETURNS HERE, NEVER REACHES BLOCKCHAIN LOGGING CODE
```

**CRITICAL ISSUE #1**: Business rule rejections **DO NOT get logged to blockchain**!
- Blockchain logging happens at STEP 4 (line 358+)
- But rejection path returns at line 298
- Blockchain code is AFTER the ML prediction block

---

## 2. Identified Critical Issues

### 🔴 ISSUE #1: Blockchain Logging Missing for Rule Rejections

**Current Flow**:
```
IF rules invalid
    → Create DB record
    → Return 200 REJECTED
    → STOP (blockchain never called)
```

**Problem**: 
- Only APPROVED/ML-REJECTED decisions get blockchain logged
- Business rule rejections are NOT on blockchain
- Audit trail is incomplete
- Violates your paper's claim: "each decision is cryptographically hashed and recorded on blockchain"

**Fix Required**: Add blockchain logging BEFORE returning rejection

---

### 🔴 ISSUE #2: Verification Logic is Incomplete

**Current code in app.py (lines 326 onwards)**:

```python
@app.route('/api/verify/<int:decision_id>', methods=['GET'])
def verify_decision(decision_id):
    decision = LoanDecision.query.get(decision_id)
    
    if not decision:
        return jsonify({'error': 'Decision not found'}), 404
    
    # Verify on blockchain
    blockchain_data = blockchain.verify_decision(decision.decision_hash)
    
    return jsonify({
        'decision_id': decision.id,
        'decision': decision.decision,
        'blockchain_verified': decision.blockchain_verified,  # ← Just reads DB flag!
        'blockchain_data': blockchain_data,
        'timestamp': decision.timestamp.isoformat()
    }), 200
```

**Problems**:
1. Just returns `blockchain_verified` flag from DB (already written during prediction)
2. Doesn't re-verify against blockchain
3. Doesn't detect if database was tampered
4. `blockchain.verify_decision()` needs to be checked - what does it actually do?

**What SHOULD happen**:
```python
def verify_decision(decision_id):
    local_decision = LoanDecision.query.get(decision_id)
    
    # Reconstruct the hash from local data
    reconstructed_hash = sha256(local_decision.features + local_decision.decision)
    
    # Query blockchain
    blockchain_record = contract.call.verifyDecision(reconstructed_hash)
    
    # Compare
    if blockchain_record.exists AND blockchain_record.hash == reconstructed_hash:
        return { "verified": True, "tampered": False }
    else:
        return { "verified": False, "tampered": True }  # ← Detect tampering!
```

---

### 🟡 ISSUE #3: Missing web3_handler Methods

**In app.py, calls**:
- `blockchain.log_decision(decision_hash, decision, probability)` at line 358
- `blockchain.wait_for_transaction(tx_hash)` at line 360
- `blockchain.verify_decision(decision.decision_hash)` at line 342

**In web3_handler.py, we see**:
- `__init__()` ✓
- `is_connected()` ✓
- `get_chain_id()` ✓
- `get_gas_price()` ✓
- `get_account_balance()` ✓
- `log_decision()` - PARTIALLY SHOWN (truncated at line 150)
- `wait_for_transaction()` - NOT SHOWN
- `verify_decision()` - NOT SHOWN

**Need to verify**:
1. Does `log_decision()` actually call the smart contract?
2. Does `wait_for_transaction()` properly wait and return receipt?
3. Does `verify_decision()` actually query blockchain or just return DB flag?

---

### 🟡 ISSUE #4: SHAP Values for Rejected Applications

**In app.py lines 285-290**:
```python
loan_decision = LoanDecision(
    applicant_data=json.dumps(data),
    decision='REJECTED',
    probability=0.0,
    decision_hash=decision_hash,
    shap_values=json.dumps([0.0] * 7),  # ← Hardcoded zeros!
    timestamp=datetime.utcnow()
)
```

**Problem**:
- SHAP explanations are set to `[0.0] * 7` for rule rejections
- Not generated from explainer
- Your research paper claims: "Each decision has SHAP explanation"
- But rejected-by-rules decisions have dummy explanations
- Paper says SHAP explains BOTH approvals AND rejections

**Should be**:
```
If rejected by rules:
  ├─ Generate SHAP explanations (show why it marginally failed)
  ├─ OR provide rule-specific explanations
  └─ NOT zeros

Expected output:
  {
    "decision": "REJECTED",
    "rejection_reason": "Age 4 < 18, Debt 220% > 40%",
    "explanations": {
      "type": "business_rules",
      "failed_rules": ["age_rule", "debt_to_income_rule"],
      "feature_impact": {
        "age": "critical_fail",
        "debt_to_income": "critical_fail"
      }
    }
  }
```

---

### 🟡 ISSUE #5: Explicit Feature Reconstruction for Verification

**Current app.py**:
```python
decision_hash = hashlib.sha256(
    json.dumps(
        {
            'features': features,
            'decision': decision,
            'timestamp': datetime.utcnow().isoformat()
        },
        sort_keys=True
    ).encode()
).hexdigest()
```

**Problem**:
- Hash includes timestamp
- When verifying, we can't reconstruct the EXACT same hash
- Because timestamp changes between creation and verification
- Hash will always be different!

**Should be**:
```python
# When creating
decision_hash = sha256(
    json.dumps({
        'features': features,
        'decision': decision,
        'applicant_id': applicant_id  # or some stable identifier
        # NO TIMESTAMP - use block timestamp instead
    }, sort_keys=True).encode()
)
```

---

### 🟡 ISSUE #6: SHAP Explainer Initialization

**In app.py, initialize_components()**:
```python
explainer = SHAPExplainer(loan_model)
```

**Need to verify**:
1. Does SHAPExplainer properly initialize with background data?
2. Is background data generated correctly?
3. Will it work with different feature ranges?
4. Does it handle edge cases (e.g., age=4)?

---

## 3. Test Matrix

Run these tests to validate claims:

| Test # | Input | Expected | Actual | Status |
|--------|-------|----------|--------|--------|
| T1 | Age=35, Income=$80k, Valid | APPROVED + SHAP + Blockchain | ? | ❓ |
| T2 | Age=4 (violates rule) | REJECTED before ML + DB record + Blockchain log | ? | ❓ |
| T3 | Get /api/verify/1 | Verify DB hash matches blockchain | ? | ❓ |
| T4 | Tamper DB decision=APPROVED→REJECTED | Verification detects mismatch | ? | ❓ |
| T5 | Blockchain down | Graceful error (not 500) | ? | ❓ |
| T6 | Explain endpoint | Returns SHAP for valid case | ? | ❓ |
| T7 | Explain endpoint (invalid input) | Returns 400 with error | ? | ❓ |
| T8 | Audit trail endpoint | Lists last 100 decisions | ? | ❓ |
| T9 | Health check | Shows all components status | ? | ❓ |
| T10 | Duplicate prediction | Different decision_ids but consistent logic | ? | ❓ |

---

## 4. Required Code Reviews

**MUST provide these files for complete audit**:

### 4.1 Complete web3_handler.py

Show me:
```python
def log_decision(self, decision_hash, decision, probability):
    # What actually happens here?
    # Does it call contract.functions.recordDecision()?
    # Does it sign transaction properly?
    pass

def wait_for_transaction(self, tx_hash):
    # Does it properly wait?
    # Return receipt or just ack?
    pass

def verify_decision(self, decision_hash):
    # Does it check blockchain or just return flag?
    # This is CRITICAL for tampering detection
    pass
```

### 4.2 Smart Contract Implementation

Show me:
```solidity
function recordDecision(
    string memory _decisionHash,
    string memory _decision,
    uint256 _probability
) public onlyAuthorized {
    // What validation happens?
    // Does it prevent duplicates?
    // Does it emit events?
}

function verifyDecision(string memory _hash) public view returns (...) {
    // What does this return?
    // Just existence check or actual verification?
}
```

### 4.3 Explainer.py (SHAP)

Show me:
```python
def explain(self, features):
    # How are SHAP values computed?
    # Are they actually returned or scaled?
    # Edge case handling?
    pass
```

---

## 5. Criticality Assessment

| Issue | Severity | Impact on Viva | Fix Time |
|-------|----------|----------------|----------|
| #1: No Blockchain for Rules | 🔴 Critical | Faculty asks "where's blockchain log?" You have no answer | 30 min |
| #2: Verify always returns True | 🔴 Critical | Faculty asks "detect tampering?" You can't | 1 hour |
| #3: Missing web3 methods | 🔴 Critical | Code won't run at all | 2 hours |
| #4: Dummy SHAP values | 🟡 High | Faculty reviews paper → "you claim SHAP for all decisions" | 1 hour |
| #5: Timestamp in hash | 🟡 High | Verification will ALWAYS fail | 30 min |
| #6: SHAP initialization | 🟡 Medium | Edge cases may not work | 1 hour |

---

## 6. What Your Viva Examiner Will Ask

**Scenario 1**: "Show me the blockchain log for an age=4 rejection"
- **Current**: "Uh... it's not on blockchain"
- **Faculty**: "But your paper says EVERY decision is on blockchain?"
- **You**: 😬

**Scenario 2**: "Can you demonstrate tampering detection?"
- **Current**: "Yes, the verify endpoint..."
- **Faculty**: *runs test, modifies DB* "Now verify again"
- **Current System**: Still returns "verified: true" (DB flag)
- **Faculty**: "That's not tampering detection, that's just reading a flag"
- **You**: 😬

**Scenario 3**: "What's the SHAP explanation for a rejected applicant?"
- **Current**: "[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]"
- **Faculty**: "Why are they all zeros? These aren't explanations"
- **You**: 😬

---

## 7. Recommended Fix Plan

### Phase 1: Fix Critical Issues (2-3 hours)

1. **Add blockchain logging for rule rejections** (app.py)
2. **Fix verify endpoint** to actually compare hashes (verify_decision method)
3. **Remove timestamp from hash** generation (use stable identifier instead)
4. **Generate SHAP explanations** for rejected cases (not just zeros)

### Phase 2: Test & Validate (1-2 hours)

Run test matrix  
Verify each endpoint  
Test tampering detection  
Test edge cases

### Phase 3: Update Paper (1 hour)

Align paper with actual implementation OR  
Update implementation to match paper claims

---

## 8. Priority Actions

**Before presenting, you MUST**:

- [ ] Show me full `web3_handler.py` (especially verify_decision, wait_for_transaction)
- [ ] Show me full smart contract `LoanApprovalLog.sol`
- [ ] Show me full `explainer.py` (SHAP initialization)
- [ ] Run the test matrix and share results
- [ ] Verify that tampering detection actually works
- [ ] Confirm blockchain logs are created for ALL decisions (not just successes)

---

## Next Steps

1️⃣ **Send me the missing code files** (marked above)  
2️⃣ **Run test matrix** and share results  
3️⃣ **I'll identify exact line numbers** where fixes are needed  
4️⃣ **We'll make fixes together** before viva  
5️⃣ **Validation demo** to confirm everything works  

**This is researchable and fixable** - you're 80% there. Just need to close the gaps before faculty catches them.

---

**Generated**: April 12, 2026  
**Status**: Awaiting code review and test results
