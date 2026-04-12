#!/usr/bin/env python3
"""Deploy LoanApprovalLog contract using pre-compiled artifacts"""

from web3 import Web3
import json

# Load deployment artifact
with open('artifacts/contracts/LoanApprovalLog.sol/LoanApprovalLog.json', 'r') as f:
    artifact = json.load(f)

abi = artifact['abi']
bytecode = artifact['bytecode']

print(f"Loaded artifact - ABI functions: {len(abi)}, Bytecode length: {len(bytecode)}")

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
print(f"Connected to Ganache: {w3.is_connected()}")
print(f"Chain ID: {w3.eth.chain_id}")
print(f"Block number: {w3.eth.block_number}")

# Get the first account (which has funds)
deployer = w3.eth.accounts[0]
print(f"\nDeployer account: {deployer}")

balance = w3.eth.get_balance(deployer)
print(f"Deployer balance: {Web3.from_wei(balance, 'ether')} ETH")

# Create contract object
Contract = w3.eth.contract(abi=abi, bytecode=bytecode)

# Deploy
print("\nDeploying contract...")
tx_hash = Contract.constructor().transact({'from': deployer, 'gas': 5000000})
print(f"Deployment transaction: {tx_hash.hex()}")

print("Waiting for receipt...")
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

contract_address = tx_receipt.contractAddress
print(f"✓ Contract deployed at: {contract_address}")

# Verify bytecode
code = w3.eth.get_code(contract_address)
print(f"✓ Contract bytecode length: {len(code)} bytes")

# Save deployment info
deployment_info = {
    "address": contract_address,
    "abi": json.dumps(abi),
    "network": "ganache",
    "deploymentTime": str(w3.eth.get_block(tx_receipt.blockNumber).timestamp),
    "deployer": deployer,
    "tx_hash": tx_hash.hex()
}

with open('deployment-info.json', 'w') as f:
    json.dump(deployment_info, f, indent=2)

print(f"\n✓ Deployment info saved to deployment-info.json")
print("\nDeployment Summary:")
print(f"  Address: {contract_address}")
print(f"  TX Hash: {tx_hash.hex()}")
print(f"  Block: {tx_receipt.blockNumber}")
print(f"  Gas Used: {tx_receipt['gasUsed']}")
