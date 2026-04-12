#!/usr/bin/env python3
"""Direct blockchain diagnosis script"""

from web3 import Web3
import json
import time

# Load contract config
with open('smart_contracts/deployment-info.json', 'r') as f:
    deployment_info = json.load(f)

contract_address = deployment_info['address']
contract_abi = json.loads(deployment_info['abi'])

# Connect to blockchain
w3 = Web3(Web3.HTTPProvider('http://localhost:7545'))
print(f"[*] Connected to blockchain: {w3.is_connected()}")
print(f"[*] Chain ID: {w3.eth.chain_id}")

# Get contract
contract = w3.eth.contract(
    address=Web3.to_checksum_address(contract_address),
    abi=contract_abi
)
print(f"[*] Contract loaded: {contract_address}")

# Get sender account
sender_address = w3.eth.accounts[0]
print(f"[*] Using account: {sender_address}")

# Test 1: Check authorization
print("\n[TEST 1] Check if account is authorized...")
try:
    is_auth = contract.functions.isAuthorized(sender_address).call()
    print(f"  ✓ Account authorized: {is_auth}")
except Exception as e:
    print(f"  ✗ Error: {str(e)}")

# Test 2: Get contract info
print("\n[TEST 2] Get contract info...")
try:
    info = contract.functions.getContractInfo().call()
    print(f"  ✓ Contract info: {info}")
    print(f"    - Owner: {info[0]}")
    print(f"    - Total: {info[1]}")
except Exception as e:
    print(f"  ✗ Error: {str(e)}")

# Test 3: Try getDecision with a known hash
print("\n[TEST 3] Try getDecision with test hash...")
test_hash = "6885b353d1375337"  # This is from the test logs
try:
    decision_data = contract.functions.getDecision(test_hash).call()
    print(f"  ✓ Got decision: {decision_data}")
except Exception as e:
    print(f"  ✗ Error: {str(e)}")

# Test 4: Get total count via getTotalDecisions
print("\n[TEST 4] Get total decisions count...")
try:
    total = contract.functions.getTotalDecisions().call()
    print(f"  ✓ Total decisions: {total}")
except Exception as e:
    print(f"  ✗ Error: {str(e)}")

# Test 5: Get statistics
print("\n[TEST 5] Get statistics...")
try:
    stats = contract.functions.getStatistics().call()
    print(f"  ✓ Statistics: {stats}")
    print(f"    - Approved: {stats[0]}")
    print(f"    - Rejected: {stats[1]}")
    print(f"    - Total: {stats[2]}")
except Exception as e:
    print(f"  ✗ Error: {str(e)}")

# Test 6: Try to call verifyDecision (which modifies state)
print("\n[TEST 6] Try verifyDecision (state-changing)...")
try:
    tx_hash = contract.functions.verifyDecision("dummy_hash").transact({
        'from': sender_address,
        'gas': 300000,
        'gasPrice': w3.eth.gas_price
    })
    print(f"  ! Submitted transaction: {tx_hash.hex()}")
except Exception as e:
    print(f"  ✗ Error (expected): {str(e)[:100]}...")

print("\n[*] Diagnostics complete")
