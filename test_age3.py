#!/usr/bin/env python3
"""Quick test of business rules - age 3 should be REJECTED"""

import requests
import json
import sys
import time

BASE_URL = "http://localhost:5000"

# Test data: Age 3 (INVALID - should be REJECTED)
test_data = {
    "age": 3,
    "income": 50000,
    "loan_amount": 15000,
    "credit_history": 5,
    "employment_years": 3,
    "existing_debt": 5000,
    "asset_value": 30000
}

print("\n" + "="*70)
print("BUSINESS RULES TEST: Age 3 (Should be REJECTED)")
print("="*70)

try:
    print("\nSending request...")
    start = time.time()
    response = requests.post(
        f"{BASE_URL}/api/predict",
        json=test_data,
        timeout=30
    )
    elapsed = time.time() - start
    
    result = response.json()
    
    print(f"\n✓ Response received in {elapsed:.2f}s")
    print(f"\nDecision: {result.get('decision')}")
    
    if result.get('decision') == 'REJECTED':
        print("✅ SUCCESS - Business rules working!")
        if 'reason' in result:
            print(f"Reason: {result['reason']}")
    else:
        print("❌ FAILED - Age 3 should have been rejected!")
        print(f"Got: {result.get('decision')} with {result.get('probability', 0)*100:.1f}% confidence")
    
    if 'validation_details' in result:
        print(f"\nValidation Details:")
        for rule, status in result['validation_details'].items():
            print(f"  {rule}: {status}")
    
    print(json.dumps(result, indent=2))
    sys.exit(0)
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    sys.exit(1)
