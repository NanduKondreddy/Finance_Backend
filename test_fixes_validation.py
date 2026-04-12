"""
Comprehensive Test Suite for Blockchain-XAI Loan System Fixes
Tests all 6 critical fixes and validates end-to-end functionality
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name, status, details=""):
    symbol = f"{Colors.GREEN}[PASS]{Colors.END}" if status else f"{Colors.RED}[FAIL]{Colors.END}"
    print(f"{symbol} {name}")
    if details:
        print(f"  {details}")

def print_section(title):
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"{title}")
    print(f"{'='*60}{Colors.END}\n")

# ==================== TEST CASES ====================

def test_1_health_check():
    """Test 1: Health Check - Verify all components are loaded"""
    print_section("TEST 1: Health Check")
    
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        data = response.json()
        
        success = (
            response.status_code == 200 and
            data.get('status') == 'healthy' and
            data.get('model_loaded') == True and
            data.get('explainer_ready') == True
        )
        
        print_test("Health check endpoint responds", success)
        print(f"  Model loaded: {data.get('model_loaded')}")
        print(f"  Explainer ready: {data.get('explainer_ready')}")
        print(f"  Blockchain connected: {data.get('blockchain_connected')}")
        
        return success
    except Exception as e:
        print_test("Health check endpoint responds", False, str(e))
        return False


def test_2_valid_applicant():
    """Test 2: Valid Applicant - Full prediction with all components"""
    print_section("TEST 2: Valid Applicant (Age 35)")
    
    payload = {
        "age": 35,
        "income": 80000,
        "loan_amount": 15000,
        "credit_history": 5,
        "employment_years": 3,
        "existing_debt": 5000,
        "asset_value": 50000
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/predict", json=payload)
        data = response.json()
        
        # Check response structure
        checks = {
            "HTTP 200": response.status_code == 200,
            "Has decision_id": 'decision_id' in data,
            "Has decision": 'decision' in data,
            "Has decision_hash": 'decision_hash' in data,  # FIXED: Added
            "Has SHAP explanations": data.get('explanations', {}).get('type') == 'SHAP Explanation',
            "Has blockchain tx_hash": 'transaction_hash' in data.get('blockchain', {}),
            "Has block_number": 'block_number' in data.get('blockchain', {}),  # FIXED: Added
            "Blockchain verified": data.get('blockchain', {}).get('verified') == True,
        }
        
        for check_name, check_result in checks.items():
            print_test(check_name, check_result)
        
        # Print key values
        print(f"\n  Decision: {data.get('decision')}")
        print(f"  Probability: {data.get('probability')}")
        print(f"  Decision Hash: {data.get('decision_hash')[:16]}...")
        print(f"  Blockchain TX: {data.get('blockchain', {}).get('transaction_hash', 'N/A')[:16]}...")
        print(f"  SHAP Values: {data.get('explanations', {}).get('shap_values')}")
        
        global decision_id_valid
        decision_id_valid = data.get('decision_id')
        
        return all(checks.values())
    except Exception as e:
        print_test("Valid prediction request", False, str(e))
        return False


def test_3_rule_rejection():
    """Test 3: Rule Rejection (Age 4) - Should reject AND log to blockchain"""
    print_section("TEST 3: Rule Rejection (Age 4)")
    
    payload = {
        "age": 4,
        "income": 25000,
        "loan_amount": 50000,
        "credit_history": 1,
        "employment_years": 0,
        "existing_debt": 5000,
        "asset_value": 30000
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/predict", json=payload)
        data = response.json()
        
        # Check response structure
        checks = {
            "HTTP 200 (not 500)": response.status_code == 200,
            "Decision is REJECTED": data.get('decision') == 'REJECTED',
            "Has decision_hash": 'decision_hash' in data,  # FIXED: Now has decision_hash
            "Has rule explanations": 'failed_rules' in data.get('explanations', {}),  # FIXED: Real explanations
            "Blockchain logged": 'transaction_hash' in data.get('blockchain', {}),  # FIXED: Now logs to blockchain
            "Blockchain verified": data.get('blockchain', {}).get('verified') == True,  # FIXED: True for rules
        }
        
        for check_name, check_result in checks.items():
            print_test(check_name, check_result)
        
        # Print key values
        print(f"\n  Reason: {data.get('reason')}")
        print(f"  Failed rules: {list(data.get('explanations', {}).get('failed_rules', {}).keys())}")
        print(f"  Blockchain TX: {data.get('blockchain', {}).get('transaction_hash', 'N/A')}")
        
        global decision_id_reject
        decision_id_reject = data.get('decision_id')
        
        return all(checks.values())
    except Exception as e:
        print_test("Rule rejection request", False, str(e))
        return False


def test_4_verify_valid_decision():
    """Test 4: Verify Valid Decision - Should show verified=true, tampered=false"""
    print_section("TEST 4: Verify Valid Decision")
    
    if not decision_id_valid:
        print_test("Valid decision ID exists", False, "No valid decision created")
        return False
    
    try:
        response = requests.get(f"{BASE_URL}/api/verify/{decision_id_valid}")
        data = response.json()
        
        # Check for tamper detection fields
        checks = {
            "HTTP 200": response.status_code == 200,
            "Has tamper_detected field": 'tamper_detected' in data,  # FIXED: Added
            "tamper_detected is False": data.get('tamper_detected') == False,
            "verification_status is 'verified'": data.get('verification_status') == 'verified',  # FIXED: Added
            "hashes_match is True": data.get('hashes_match') == True,  # FIXED: Added
            "local_hash exists": 'local_hash' in data,  # FIXED: Added
            "blockchain_hash exists": 'blockchain_hash' in data,  # FIXED: Added
        }
        
        for check_name, check_result in checks.items():
            print_test(check_name, check_result)
        
        # Print key values
        print(f"\n  Decision: {data.get('decision')}")
        print(f"  Local Hash: {data.get('local_hash', 'N/A')[:16]}...")
        print(f"  Blockchain Hash: {data.get('blockchain_hash', 'N/A')[:16]}...")
        print(f"  Hashes Match: {data.get('hashes_match')}")
        print(f"  Verification Status: {data.get('verification_status')}")
        
        return all(checks.values())
    except Exception as e:
        print_test("Verify endpoint", False, str(e))
        return False


def test_5_verify_rule_rejection():
    """Test 5: Verify Rule Rejection - Should show verified=true (on blockchain)"""
    print_section("TEST 5: Verify Rule Rejection Decision")
    
    if not decision_id_reject:
        print_test("Rule rejection ID exists", False, "No rule rejection created")
        return False
    
    try:
        response = requests.get(f"{BASE_URL}/api/verify/{decision_id_reject}")
        data = response.json()
        
        checks = {
            "HTTP 200": response.status_code == 200,
            "Decision is REJECTED": data.get('decision') == 'REJECTED',
            "tamper_detected is False": data.get('tamper_detected') == False,  # Should be on blockchain
            "verification_status is 'verified'": data.get('verification_status') == 'verified',
        }
        
        for check_name, check_result in checks.items():
            print_test(check_name, check_result)
        
        print(f"\n  Verification Status: {data.get('verification_status')}")
        print(f"  Blockchain Record Exists: {data.get('details', {}).get('blockchain_record_exists')}")
        
        return all(checks.values())
    except Exception as e:
        print_test("Verify rule rejection", False, str(e))
        return False


def test_6_audit_trail():
    """Test 6: Audit Trail - Should show both valid and rejected decisions"""
    print_section("TEST 6: Audit Trail")
    
    try:
        response = requests.get(f"{BASE_URL}/api/audit-trail?limit=100&page=1")
        data = response.json()
        
        checks = {
            "HTTP 200": response.status_code == 200,
            "Has audit_trail": 'audit_trail' in data,
            "Has total count": 'total' in data,
            "Total > 0": data.get('total', 0) > 0,
            "All decisions have blockchain_verified": all(
                'blockchain_verified' in d for d in data.get('audit_trail', [])
            )
        }
        
        for check_name, check_result in checks.items():
            print_test(check_name, check_result)
        
        trail = data.get('audit_trail', [])
        if trail:
            print(f"\n  Total decisions: {data.get('total')}")
            print(f"  Most recent decision: {trail[0]['decision']} (ID: {trail[0]['id']})")
            print(f"  Blockchain verified: {trail[0].get('blockchain_verified')}")
        
        return all(checks.values())
    except Exception as e:
        print_test("Audit trail endpoint", False, str(e))
        return False


def test_7_explain_endpoint():
    """Test 7: Explain Endpoint - Should return real SHAP values"""
    print_section("TEST 7: Explain Endpoint (SHAP)")
    
    payload = {
        "age": 35,
        "income": 80000,
        "loan_amount": 15000,
        "credit_history": 5,
        "employment_years": 3,
        "existing_debt": 5000,
        "asset_value": 50000
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/explain", json=payload)
        data = response.json()
        
        checks = {
            "HTTP 200": response.status_code == 200,
            "Has base_value": 'base_value' in data,
            "Has feature_importance": 'feature_importance' in data,
            "Feature importance is list": isinstance(data.get('feature_importance'), list),
            "Has SHAP values (not zeros)": any(
                abs(v.get('shap_value', 0)) > 0.0001 
                for v in data.get('feature_importance', [])
            ),
        }
        
        for check_name, check_result in checks.items():
            print_test(check_name, check_result)
        
        importance = data.get('feature_importance', [])
        if importance:
            print(f"\n  Top influential features:")
            for i, feat in enumerate(importance[:3]):
                print(f"    {i+1}. {feat['feature']}: {feat['shap_value']:.4f} ({feat['contribution']})")
        
        return all(checks.values())
    except Exception as e:
        print_test("Explain endpoint", False, str(e))
        return False


def test_8_hash_determinism():
    """Test 8: Hash Determinism - Same input should produce same hash"""
    print_section("TEST 8: Hash Determinism (Verify Hash Recreation)")
    
    payload = {
        "age": 45,
        "income": 75000,
        "loan_amount": 20000,
        "credit_history": 6,
        "employment_years": 4,
        "existing_debt": 3000,
        "asset_value": 40000
    }
    
    try:
        # Make prediction 1
        response1 = requests.post(f"{BASE_URL}/api/predict", json=payload)
        data1 = response1.json()
        hash1 = data1.get('decision_hash')
        decision_id = data1.get('decision_id')
        
        # Verify the decision
        response2 = requests.get(f"{BASE_URL}/api/verify/{decision_id}")
        data2 = response2.json()
        
        checks = {
            "Prediction succeeded": response1.status_code == 200,
            "Verify succeeded": response2.status_code == 200,
            "Hashes match": data2.get('hashes_match') == True,
            "Not tampered": data2.get('tamper_detected') == False,
        }
        
        for check_name, check_result in checks.items():
            print_test(check_name, check_result)
        
        print(f"\n  Stored Hash: {hash1[:16]}...")
        print(f"  Blockchain Verification: {data2.get('verification_status')}")
        
        return all(checks.values())
    except Exception as e:
        print_test("Hash determinism test", False, str(e))
        return False


# ==================== MAIN TEST RUNNER ====================

def run_all_tests():
    """Run all test cases and generate summary"""
    print(f"\n{Colors.BLUE}{'='*60}")
    print("BLOCKCHAIN-XAI LOAN SYSTEM - FIX VALIDATION SUITE")
    print(f"{'='*60}{Colors.END}")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Target: {BASE_URL}\n")
    
    # Initialize globals
    global decision_id_valid, decision_id_reject
    decision_id_valid = None
    decision_id_reject = None
    
    # Run tests
    tests = [
        ("Test 1: Health Check", test_1_health_check),
        ("Test 2: Valid Applicant", test_2_valid_applicant),
        ("Test 3: Rule Rejection", test_3_rule_rejection),
        ("Test 4: Verify Valid Decision", test_4_verify_valid_decision),
        ("Test 5: Verify Rule Rejection", test_5_verify_rule_rejection),
        ("Test 6: Audit Trail", test_6_audit_trail),
        ("Test 7: Explain Endpoint", test_7_explain_endpoint),
        ("Test 8: Hash Determinism", test_8_hash_determinism),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
            time.sleep(0.5)  # Small delay between tests
        except Exception as e:
            print(f"\n{Colors.RED}Error running {test_name}: {str(e)}{Colors.END}\n")
            results.append((test_name, False))
    
    # Print summary
    print_section("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        symbol = f"{Colors.GREEN}PASS{Colors.END}" if result else f"{Colors.RED}FAIL{Colors.END}"
        print(f"  {symbol} - {test_name}")
    
    print(f"\n{Colors.YELLOW}Results: {passed}/{total} tests passed{Colors.END}\n")
    
    if passed == total:
        print(f"{Colors.GREEN}[OK] ALL TESTS PASSED - System is production-ready!{Colors.END}\n")
    else:
        print(f"{Colors.RED}[FAIL] Some tests failed - Review issues above{Colors.END}\n")
    
    return passed == total


if __name__ == '__main__':
    success = run_all_tests()
    exit(0 if success else 1)
