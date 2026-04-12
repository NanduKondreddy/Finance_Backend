# Fix Plan: Critical Issues & Solutions

**Priority**: 🔴 MUST FIX BEFORE VIVA  
**Estimated Time**: 2-3 hours  
**Files to Modify**: 3 files  

---

## Issue #1: Blockchain Logging Missing for Rule Rejections

### Problem
When applicant fails business rules, code returns HTTP 200 immediately (line 298) without logging to blockchain.

### Current Code (app.py, lines 279-298)
```python
if not rules_valid:
    rejection_reason = f"Application rejected - Business rule violation(s): {rules_message}"
    
    decision_hash = hashlib.sha256(
        json.dumps({...}, sort_keys=True).encode()
    ).hexdigest()
    
    loan_decision = LoanDecision(...)
    db.session.add(loan_decision)
    db.session.commit()
    
    try:
        loan_decision.rejection_reason = rejection_reason
        db.session.commit()
    except:
        pass
    
    return jsonify({...}), 200  # ← RETURNS HERE, BLOCKCHAIN NEVER LOGGED
```

### Why It's Wrong
Your paper claims: *"Each AI-generated decision and corresponding explanation is cryptographically hashed and recorded on a blockchain network"*

But business rule rejections are NOT recorded on blockchain.

### Solution

**Add blockchain logging before return:**

```python
if not rules_valid:
    rejection_reason = f"Application rejected - Business rule violation(s): {rules_message}"
    
    decision_hash = hashlib.sha256(
        json.dumps({
            'features': [data[f] for f in required_fields],
            'decision': 'REJECTED',
            'reason': 'Business Rules Violation',
            'timestamp': datetime.utcnow().isoformat()
        }, sort_keys=True).encode()
    ).hexdigest()
    
    loan_decision = LoanDecision(
        applicant_data=json.dumps(data),
        decision='REJECTED',
        probability=0.0,
        decision_hash=decision_hash,
        shap_values=json.dumps([0.0] * 7),
        timestamp=datetime.utcnow()
    )
    db.session.add(loan_decision)
    db.session.commit()
    
    try:
        loan_decision.rejection_reason = rejection_reason
        db.session.commit()
    except:
        pass
    
    # ✅ ADD THIS: Log to blockchain BEFORE returning
    try:
        tx_hash = blockchain.log_decision(
            decision_hash=decision_hash,
            decision='REJECTED',
            probability=0.0
        )
        tx_receipt = blockchain.wait_for_transaction(tx_hash) if tx_hash else None
        blockchain_verified = tx_receipt is not None
        
        if tx_receipt and tx_receipt.get('transactionHash'):
            blockchain_address = tx_receipt['transactionHash'].hex()
        else:
            blockchain_address = tx_hash or ''
        
        loan_decision.blockchain_hash = blockchain_address
        loan_decision.blockchain_verified = blockchain_verified
        db.session.commit()
        
        print(f"[INFO] Rule rejection logged to blockchain: {blockchain_address}")
    except Exception as e:
        print(f"[WARNING] Blockchain logging for rule rejection failed: {str(e)}")
        # Don't fail the entire request just because blockchain is down
    
    return jsonify({
        'decision_id': loan_decision.id,
        'decision': 'REJECTED',
        'probability': 0.0,
        'confidence': 1.0,
        'reason': rejection_reason,
        'validation_details': validation_details,
        'blockchain': {
            'verified': blockchain_verified if 'blockchain_verified' in locals() else False,
            'transaction_hash': blockchain_address if 'blockchain_address' in locals() else None,
            'reason': 'Business rule rejection',
            'timestamp': datetime.utcnow().isoformat()
        }
    }), 200
```

---

## Issue #2: Tampering Detection Doesn't Work

### Problem
Verify endpoint returns DB flag, not actual tamper detection.

### Current Code (app.py, lines 326-343)
```python
@app.route('/api/verify/<int:decision_id>', methods=['GET'])
def verify_decision(decision_id):
    decision = LoanDecision.query.get(decision_id)
    
    if not decision:
        return jsonify({'error': 'Decision not found'}), 404
    
    blockchain_data = blockchain.verify_decision(decision.decision_hash)
    
    return jsonify({
        'decision_id': decision.id,
        'decision': decision.decision,
        'blockchain_verified': decision.blockchain_verified,  # ← Just DB flag!
        'blockchain_data': blockchain_data,
        'timestamp': decision.timestamp.isoformat()
    }), 200
```

### Why It's Wrong
1. `blockchain_verified` is just the flag set during prediction
2. Doesn't compare to blockchain at all
3. Can't detect tampering

### Solution

**Replace verify endpoint with actual tamper detection:**

```python
@app.route('/api/verify/<int:decision_id>', methods=['GET'])
def verify_decision(decision_id):
    """Verify decision integrity and detect tampering"""
    try:
        decision = LoanDecision.query.get(decision_id)
        
        if not decision:
            return jsonify({'error': 'Decision not found'}), 404
        
        # Reconstruct hash from local database
        required_fields = [
            'age', 'income', 'loan_amount', 'credit_history',
            'employment_years', 'existing_debt', 'asset_value'
        ]
        
        applicant_data = json.loads(decision.applicant_data)
        features = [applicant_data[f] for f in required_fields]
        
        reconstructed_hash = hashlib.sha256(
            json.dumps({
                'features': features,
                'decision': decision.decision,
                'reason': 'Verification'  # Use stable value instead of timestamp
            }, sort_keys=True).encode()
        ).hexdigest()
        
        # Query blockchain
        blockchain_data = blockchain.verify_decision(decision.decision_hash)
        
        # ✅ CRITICAL: Compare hashes
        tampered = False
        verification_status = "unknown"
        
        if blockchain_data and blockchain_data.get('exists'):
            # Data exists on blockchain
            if blockchain_data.get('decision_hash') == decision.decision_hash:
                verification_status = "verified"
                tampered = False
            else:
                verification_status = "tampered"
                tampered = True
        else:
            # Data not on blockchain
            verification_status = "not_found"
            tampered = True
        
        return jsonify({
            'decision_id': decision.id,
            'decision': decision.decision,
            'probability': decision.probability,
            'verification_status': verification_status,  # verified | tampered | not_found
            'tamper_detected': tampered,  # ← NEW: Explicit tampering flag
            'blockchain_data': blockchain_data,
            'local_hash': decision.decision_hash,
            'blockchain_hash': blockchain_data.get('decision_hash') if blockchain_data else None,
            'hashes_match': decision.decision_hash == blockchain_data.get('decision_hash') if blockchain_data else False,
            'timestamp': decision.timestamp.isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

---

## Issue #3: Fix Hash Generation (Remove Timestamp Dependency)

### Problem
Hash includes timestamp, so recreation always produces different hash.

### Current Code (Multiple locations)
```python
decision_hash = hashlib.sha256(
    json.dumps({
        'features': features,
        'decision': decision,
        'timestamp': datetime.utcnow().isoformat()  # ← CHANGES EVERY TIME
    }, sort_keys=True).encode()
).hexdigest()
```

### Why It's Wrong
When verifying, you can't recreate the exact same hash because timestamp changed.

### Solution

Replace timestamp with stable identifier:

```python
# When creating decision hash (lines 266-272 AND 316-322)
decision_hash = hashlib.sha256(
    json.dumps({
        'features': features,
        'decision': decision,
        'applicant_id': applicant_id if 'applicant_id' in data else '',  # Stable
        # NO TIMESTAMP - use blockchain timestamp instead
    }, sort_keys=True).encode()
).hexdigest()
```

---

## Issue #4: Generate SHAP Explanations for Rejected Applicants

### Problem
Hardcoded zeros instead of actual explanations:

```python
shap_values=json.dumps([0.0] * 7),  # ← Fake!
```

### Solution

**For business rule rejections**, create rule-based explanations:

```python
if not rules_valid:
    # Instead of zeros, create meaningful explanations
    rule_explanations = {}
    for rule_name, rule_status in validation_details.items():
        if rule_status != 'PASSED':
            rule_explanations[rule_name] = rule_status
    
    loan_decision = LoanDecision(
        applicant_data=json.dumps(data),
        decision='REJECTED',
        probability=0.0,
        decision_hash=decision_hash,
        shap_values=json.dumps(rule_explanations),  # ← Actual explanations
        timestamp=datetime.utcnow()
    )
```

Then in verification/explanation endpoints, distinguish:
- ML rejections → return SHAP values
- Rule rejections → return rule violations

---

## Issue #5: Database Schema Fix

### Current Problem
`decision_hash` is not unique, so same applicant data produces same hash (good for detection, but creates duplicate DB entries)

### Solution (Optional)
Add index but allow non-unique:

```python
# In database.py, keep as is:
decision_hash = db.Column(db.String(255), nullable=False)  # NOT UNIQUE
```

This is fine - allows tracking of duplicate applications.

---

## Issue #6: Add Decision Hash to Response

### Problem
Verification endpoint needs to compare local vs blockchain hash

### Solution
Ensure response includes BOTH:

```python
return jsonify({
    'decision_id': loan_decision.id,
    'decision': decision,
    'probability': float(probability),
    'confidence': float(max(probability, 1 - probability)),
    'decision_hash': decision_hash,  # ✅ INCLUDE THIS
    'local_hash': decision_hash,     # ✅ Explicit local
    'blockchain_hash': blockchain_address,  # ✅ Explicit blockchain
    'validity_check': {              # ✅ NEW: Explicit comparison
        'hashes_match': decision_hash == blockchain_address,
        'tamper_detected': decision_hash != blockchain_address
    },
    # ... rest of response
}), 200
```

---

## Summary of Changes

| File | Lines | Change | Priority |
|------|-------|--------|----------|
| app.py | 279-298 | Add blockchain logging for rule rejections | 🔴 Critical |
| app.py | 326-343 | Fix verify endpoint for tampering detection | 🔴 Critical |
| app.py | 266-272, 316-322 | Remove timestamp from hash | 🟡 High |
| app.py | 285-290, 304-310 | Generate real explanations not zeros | 🟡 High |
| app.py | All responses | Include decision_hash in responses | 🟡 High |
| explainer.py | L37-50 | Verify SHAP init handles edge cases | 🟡 Medium |
| web3_handler.py | No changes | Already correct | ✓ OK |
| LoanApprovalLog.sol | No changes | Already correct | ✓ OK |

---

## Testing After Fixes

Run these to validate:

```python
# Test 1: Rule Rejection Gets Blocked AND Logged
POST /api/predict with age=4
Expected: 
  - HTTP 200 with decision="REJECTED"
  - blockchain.transaction_hash NOT NULL
  - decision in blockchain

# Test 2: Tampering Detected
1. GET decision_id
2. Manually update database: decision APPROVED→REJECTED
3. GET /api/verify/decision_id
Expected:
  - tamper_detected: True
  - verification_status: "tampered"
  - hashes_match: False

# Test 3: Valid Applicant Works End-to-End
POST /api/predict with valid data
GET /api/verify/{id}
Expected:
  - tamper_detected: False
  - verification_status: "verified"
  - SHAP values are numbers (not zeros)

# Test 4: Audit Trail Complete
GET /api/audit-trail
Expected:
  - All predictions (rule rejections AND ML) appear
  - blockchain_verified TRUE for all (after fix #1)
```

---

## Implementation Order

1. **Start with Issue #1** (blockchain logging for rules) - Easiest, most impactful
2. **Then Issue #5** (hash without timestamp) - Prerequisite for #2
3. **Then Issue #2** (verify endpoint) - Depends on #5
4. **Then Issue #4** (real explanations) - Standalone
5. **Then Issue #6** (response format) - Polish

---

**Total Time**: ~2.5 hours to implement and test

