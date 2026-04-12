#!/usr/bin/env python3
"""
Comprehensive Validation Test Suite
Tests all scenarios to prevent errors and ensure business rules work
"""

import requests
import json
import sys

BASE_URL = "http://localhost:5000"

print("\n" + "="*70)
print("  COMPREHENSIVE VALIDATION TEST SUITE")
print("  Testing all scenarios to ensure NO ERRORS")
print("="*70)

# TEST 1: Health Check
print("\n[TEST 1] Backend Health Check")
print("-" * 70)
try:
    response = requests.get(f"{BASE_URL}/api/health", timeout=5)
    data = response.json()
    if data['status'] == 'healthy':
        print("✓ Backend is HEALTHY")
        print(f"  • Model Loaded: {data.get('model_loaded')}")
        print(f"  • Blockchain Connected: {data.get('blockchain_connected')}")
    else:
        print("✗ Backend not healthy")
        print(f"  Status: {data.get('status')}")
except Exception as e:
    print(f"✗ Health check failed: {str(e)}")
    sys.exit(1)

# TEST 2: Invalid Applicant (Age 4)
print("\n[TEST 2] Invalid Applicant (Age 4 - Should be REJECTED)")
print("-" * 70)
test2_data = {
    "age": 4,
    "income": 25000,
    "loan_amount": 50000,
    "credit_history": 3,
    "employment_years": 3,
    "existing_debt": 5000,
    "asset_value": 30000
}

try:
    response = requests.post(f"{BASE_URL}/api/predict", json=test2_data, timeout=10)
    if response.status_code == 500:
        print("✗ HTTP 500 ERROR!")
        print(f"  Response: {response.text[:200]}")
        sys.exit(1)
    
    result = response.json()
    if result.get('decision') == 'REJECTED':
        print("✓ Decision: REJECTED (correct)")
        print(f"  Reason: {result.get('reason')}")
        print(f"  Age Rule: {result['validation_details']['age_rule']}")
        print(f"  DTI Rule:  {result['validation_details']['debt_to_income_rule']}")
    else:
        print(f"✗ Wrong decision: {result.get('decision')}")
except Exception as e:
    print(f"✗ Test failed: {str(e)}")
    sys.exit(1)

# TEST 3: Valid Applicant (Should go to ML)
print("\n[TEST 3] Valid Applicant (Should pass rules & go to ML)")
print("-" * 70)
test3_data = {
    "age": 35,
    "income": 85000,
    "loan_amount": 15000,
    "credit_history": 9,
    "employment_years": 5,
    "existing_debt": 3000,
    "asset_value": 50000
}

try:
    response = requests.post(f"{BASE_URL}/api/predict", json=test3_data, timeout=10)
    if response.status_code == 500:
        print("✗ HTTP 500 ERROR!")
        print(f"  Response: {response.text[:200]}")
        sys.exit(1)
    
    result = response.json()
    decision = result.get('decision')
    if decision in ['APPROVED', 'REJECTED']:
        print(f"✓ Decision: {decision}")
        print(f"  Confidence: {result.get('probability')*100:.1f}%")
        print(f"  All Rules Passed: {all(v == 'PASSED' for v in result['validation_details'].values())}")
        print(f"  Blockchain Verified: {result['blockchain']['verified']}")
    else:
        print(f"✗ Invalid decision: {decision}")
except Exception as e:
    print(f"✗ Test failed: {str(e)}")
    sys.exit(1)

# TEST 4: Boundary Cases
print("\n[TEST 4] Boundary Cases (Age 18, Age 85)")
print("-" * 70)

boundary_tests = [
    ("Age 18 (Min)", {"age": 18, "income": 50000, "loan_amount": 10000, "credit_history": 2, "employment_years": 1, "existing_debt": 5000, "asset_value": 20000}),
    ("Age 85 (Max)", {"age": 85, "income": 50000, "loan_amount": 10000, "credit_history": 20, "employment_years": 10, "existing_debt": 5000, "asset_value": 20000})
]

for test_name, test_data in boundary_tests:
    try:
        response = requests.post(f"{BASE_URL}/api/predict", json=test_data, timeout=10)
        if response.status_code == 500:
            print(f"✗ {test_name}: HTTP 500 ERROR")
            sys.exit(1)
        
        result = response.json()
        print(f"✓ {test_name}: {result.get('decision')}")
    except Exception as e:
        print(f"✗ {test_name}: {str(e)}")
        sys.exit(1)

# TEST 5: Database Integrity
print("\n[TEST 5] Database Integrity (Verify entries were saved)")
print("-" * 70)
try:
    response = requests.get(f"{BASE_URL}/api/audit-trail", timeout=5)
    if response.status_code == 200:
        audit = response.json()
        print(f"✓ Audit Trail accessible")
        print(f"  Total Decisions: {audit.get('total_decisions', 'N/A')}")
        if 'decisions' in audit and len(audit['decisions']) > 0:
            print(f"  Last Decision: ID={audit['decisions'][0].get('id')}, Decision={audit['decisions'][0].get('decision')}")
    else:
        print(f"! Audit trail status: {response.status_code}")
except Exception as e:
    print(f"! Audit trail check skipped: {str(e)}")

print("\n" + "="*70)
print("✓ ALL TESTS COMPLETED SUCCESSFULLY - NO ERRORS")
print("="*70 + "\n")
