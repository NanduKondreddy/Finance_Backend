#!/usr/bin/env python3
"""Check if contract bytecode matches expectations"""

from web3 import Web3
import json

# Load contract config
with open('smart_contracts/deployment-info.json', 'r') as f:
    deployment_info = json.load(f)

contract_address = deployment_info['address']

# Connect
w3 = Web3(Web3.HTTPProvider('http://localhost:7545'))
print(f"Connected: {w3.is_connected()}")

# Get contract bytecode
code = w3.eth.get_code(Web3.to_checksum_address(contract_address))
print(f"Contract bytecode length: {len(code)} bytes")
print(f"Contract bytecode (first 100 chars): {code.hex()[:100]}")

# Check if this is actually the contract
if code == '0x':
    print("\n✗ ERROR: Contract address has no bytecode! Contract not deployed!")
else:
    print("\n✓ Contract bytecode exists")

# Get account roles
accounts = w3.eth.accounts
print(f"\nAvailable Ganache accounts:")
for i, acc in enumerate(accounts[:5]):
    balance = w3.eth.get_balance(acc)
    print(f"  [{i}] {acc}: {balance} wei")

# Check who deployed the contract (the contract creator is the account with the most txs that match)
print(f"\nFirst account: {accounts[0]}")
print(f"Current test account: {accounts[0]}")
