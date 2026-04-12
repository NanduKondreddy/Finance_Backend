"""
Blockchain Audit Trail Test Suite
Tests multiple diverse applicant profiles to verify blockchain tracking
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000"

# Test applicant profiles with diverse characteristics
TEST_CASES = [
    {
        "name": "Test 1: High Income, Low Debt (Expected: APPROVED)",
        "data": {
            "age": 38,
            "income": 120000,
            "loan_amount": 20000,
            "credit_history": 9,
            "employment_years": 10,
            "existing_debt": 1000,
            "asset_value": 250000
        }
    },
    {
        "name": "Test 2: Low Income, High Debt (Expected: REJECTED)",
        "data": {
            "age": 52,
            "income": 25000,
            "loan_amount": 50000,
            "credit_history": 3,
            "employment_years": 2,
            "existing_debt": 80000,
            "asset_value": 5000
        }
    },
    {
        "name": "Test 3: Young Professional (Expected: APPROVED)",
        "data": {
            "age": 28,
            "income": 65000,
            "loan_amount": 18000,
            "credit_history": 7,
            "employment_years": 4,
            "existing_debt": 5000,
            "asset_value": 35000
        }
    },
    {
        "name": "Test 4: High Earner, High Debt (Expected: APPROVED)",
        "data": {
            "age": 45,
            "income": 180000,
            "loan_amount": 30000,
            "credit_history": 8,
            "employment_years": 15,
            "existing_debt": 120000,
            "asset_value": 500000
        }
    },
    {
        "name": "Test 5: Limited History (Expected: REJECTED)",
        "data": {
            "age": 22,
            "income": 35000,
            "loan_amount": 25000,
            "credit_history": 2,
            "employment_years": 1,
            "existing_debt": 10000,
            "asset_value": 8000
        }
    }
]

def print_separator(title=""):
    print("\n" + "="*70)
    if title:
        print(f"  {title}")
        print("="*70)

def test_predictions():
    """Submit all test cases and record blockchain verification"""
    
    print_separator("BLOCKCHAIN AUDIT TRAIL TEST")
    print("Testing multiple applicant profiles to verify blockchain tracking")
    
    results = []
    
    for i, test_case in enumerate(TEST_CASES, 1):
        print_separator(f"{test_case['name']}")
        
        try:
            # Submit prediction
            response = requests.post(
                f"{BASE_URL}/api/predict",
                json=test_case['data'],
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Extract key info
            decision = result.get('decision', 'N/A')
            confidence = result.get('probability', 0) * 100
            verified = result.get('blockchain', {}).get('verified', False)
            tx_hash = result.get('blockchain', {}).get('transaction_hash', 'PENDING')
            record_id = result.get('id', 'N/A')
            
            print(f"  Decision ID: {record_id}")
            print(f"  Decision: {decision}")
            print(f"  Confidence: {confidence:.1f}%")
            print(f"  Blockchain Verified: {'✓ YES' if verified else '✗ NO'}")
            print(f"  TX Hash: {tx_hash[:16] if tx_hash != 'PENDING' else 'PENDING'}...")
            
            # Store for audit trail
            results.append({
                'test_num': i,
                'record_id': record_id,
                'decision': decision,
                'confidence': confidence,
                'verified': verified,
                'tx_hash': tx_hash,
                'timestamp': datetime.now().isoformat()
            })
            
            time.sleep(1)  # Small delay between requests
            
        except Exception as e:
            print(f"  ✗ ERROR: {str(e)}")
    
    # Verify blockchain entries
    print_separator("BLOCKCHAIN VERIFICATION")
    print("Retrieving decisions from blockchain to verify audit trail...")
    
    for result in results:
        record_id = result['record_id']
        if record_id == 'N/A':
            continue
            
        try:
            response = requests.get(
                f"{BASE_URL}/api/verify/{record_id}",
                timeout=10
            )
            response.raise_for_status()
            
            verification = response.json()
            on_chain_exists = verification.get('blockchain_data', {}).get('exists', False)
            
            print(f"\n  Record {record_id}:")
            print(f"    On-Chain Status: {'✓ EXISTS' if on_chain_exists else '✗ NOT FOUND'}")
            print(f"    Decision: {verification.get('blockchain_data', {}).get('decision', 'N/A')}")
            
        except Exception as e:
            print(f"  Record {record_id}: Verification failed - {str(e)}")
    
    # Generate audit trail summary
    print_separator("AUDIT TRAIL SUMMARY")
    print(f"\nTotal Predictions Submitted: {len(results)}")
    print(f"Successfully Verified: {sum(1 for r in results if r['verified'])}")
    print(f"Pending Verification: {sum(1 for r in results if not r['verified'])}")
    
    # Save detailed results
    with open('blockchain_audit_trail.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nDetailed audit trail saved to: blockchain_audit_trail.json")

if __name__ == "__main__":
    test_predictions()
