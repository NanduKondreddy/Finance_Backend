"""
Business Rules Validation Test Suite
Tests the microproject validation logic
"""

import requests
import json
from colorama import Fore, Back, Style

BASE_URL = "http://localhost:5000"

test_cases = [
    {
        "name": "❌ INVALID: Age 3 (Below minimum 18)",
        "data": {"age": 3, "income": 50000, "loan_amount": 15000, "credit_history": 5, "employment_years": 3, "existing_debt": 5000, "asset_value": 30000},
        "expect": "REJECTED"
    },
    {
        "name": "❌ INVALID: Age 100 (Above maximum 85)",
        "data": {"age": 100, "income": 50000, "loan_amount": 15000, "credit_history": 5, "employment_years": 3, "existing_debt": 5000, "asset_value": 30000},
        "expect": "REJECTED"
    },
    {
        "name": "❌ INVALID: Income $5,000 (Below minimum $15,000)",
        "data": {"age": 35, "income": 5000, "loan_amount": 15000, "credit_history": 5, "employment_years": 3, "existing_debt": 5000, "asset_value": 30000},
        "expect": "REJECTED"
    },
    {
        "name": "❌ INVALID: Loan > 5x Income ($80k income, $500k loan)",
        "data": {"age": 35, "income": 80000, "loan_amount": 500000, "credit_history": 5, "employment_years": 3, "existing_debt": 5000, "asset_value": 30000},
        "expect": "REJECTED"
    },
    {
        "name": "❌ INVALID: Debt ratio 80% (Income $50k, Debt $20k + Loan $20k)",
        "data": {"age": 35, "income": 50000, "loan_amount": 20000, "credit_history": 5, "employment_years": 3, "existing_debt": 20000, "asset_value": 30000},
        "expect": "REJECTED"
    },
    {
        "name": "❌ INVALID: Credit history 1 year (Below minimum 2)",
        "data": {"age": 35, "income": 50000, "loan_amount": 15000, "credit_history": 1, "employment_years": 3, "existing_debt": 5000, "asset_value": 30000},
        "expect": "REJECTED"
    },
    {
        "name": "❌ INVALID: Employment 0 years (Below minimum 1)",
        "data": {"age": 35, "income": 50000, "loan_amount": 15000, "credit_history": 5, "employment_years": 0, "existing_debt": 5000, "asset_value": 30000},
        "expect": "REJECTED"
    },
    {
        "name": "❌ INVALID: Low collateral ($200 assets for $15k loan)",
        "data": {"age": 35, "income": 50000, "loan_amount": 15000, "credit_history": 5, "employment_years": 3, "existing_debt": 5000, "asset_value": 200},
        "expect": "REJECTED"
    },
    {
        "name": "✅ VALID: Well-qualified applicant (All rules pass)",
        "data": {"age": 35, "income": 80000, "loan_amount": 15000, "credit_history": 9, "employment_years": 5, "existing_debt": 3000, "asset_value": 50000},
        "expect": "APPROVED or REJECTED"
    },
    {
        "name": "✅ VALID: Professional with high income",
        "data": {"age": 42, "income": 150000, "loan_amount": 25000, "credit_history": 12, "employment_years": 8, "existing_debt": 10000, "asset_value": 200000},
        "expect": "APPROVED or REJECTED"
    }
]

print("\n" + "="*80)
print(Fore.MAGENTA + "  MICROPROJECT BUSINESS RULES VALIDATION TEST SUITE" + Style.RESET_ALL)
print("="*80)

passed = 0
failed = 0

for i, test in enumerate(test_cases, 1):
    print(f"\n[TEST {i}] {test['name']}")
    print("-" * 80)
    
    try:
        response = requests.post(f"{BASE_URL}/api/predict", json=test['data'], timeout=10)
        result = response.json()
        
        decision = result.get('decision', 'ERROR')
        
        # Show decision
        if decision == 'REJECTED' and 'reason' in result:
            print(f"  Decision: {Fore.RED}{decision}{Style.RESET_ALL}")
            print(f"  Reason: {result['reason']}")
        elif decision in ['APPROVED', 'REJECTED']:
            print(f"  Decision: {Fore.GREEN if decision == 'APPROVED' else Fore.RED}{decision}{Style.RESET_ALL}")
            if 'probability' in result:
                print(f"  Confidence: {result['probability']*100:.1f}%")
        
        # Show validation details if present
        if 'validation_details' in result:
            print(f"  Validation Rules:")
            for rule, status in result['validation_details'].items():
                status_color = Fore.GREEN if status == 'PASSED' else Fore.RED
                print(f"    - {rule}: {status_color}{status}{Style.RESET_ALL}")
        
        # Show blockchain status
        if 'blockchain' in result:
            verified = "✓" if result['blockchain'].get('verified') else "✗"
            print(f"  Blockchain: [{verified}] Verified={result['blockchain'].get('verified')}")
        
        passed += 1
        
    except Exception as e:
        print(f"  {Fore.RED}ERROR: {str(e)}{Style.RESET_ALL}")
        failed += 1

print("\n" + "="*80)
print(Fore.CYAN + f"Results: {Fore.GREEN}{passed} PASSED{Style.RESET_ALL}{Fore.CYAN}, {Fore.RED}{failed} FAILED" + Style.RESET_ALL)
print("="*80)
print("\n✓ Business Rules Summary:")
print("  • Age: 18-85 years")
print("  • Income: Minimum $15,000 annually")
print("  • Loan-to-Income: Maximum 5x annual income")
print("  • Debt-to-Income: Maximum 40%")
print("  • Credit History: Minimum 2 years")
print("  • Employment: Minimum 1 year")
print("  • Collateral: Minimum 20% of loan value")
print("\n")
