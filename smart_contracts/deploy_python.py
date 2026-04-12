#!/usr/bin/env python3
"""Deploy LoanApprovalLog contract directly to Ganache"""

from web3 import Web3
from solcx import compile_source
import json

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:7545'))
print(f"Connected to Ganache: {w3.is_connected()}")

# Get the first account (which has funds)
deployer = w3.eth.accounts[0]
print(f"Deployer account: {deployer}")

balance = w3.eth.get_balance(deployer)
print(f"Deployer balance: {Web3.from_wei(balance, 'ether')} ETH")

# Read solidity contract
with open('contracts/LoanApprovalLog.sol', 'r') as f:
    contract_source_code = f.read()

# Compile
print("Compiling contract...")
compiled_sol = compile_source(
    contract_source_code,
    solc_version='0.8.19',
    output_values=['abi', 'bin']
)

contract_interface = compiled_sol['<stdin>:LoanApprovalLog']
abi = contract_interface['abi']
bytecode = contract_interface['bin']

# Create contract object
Contract = w3.eth.contract(abi=abi, bytecode=bytecode)

# Deploy
print("Deploying contract...")
tx_hash = Contract.constructor().transact({'from': deployer, 'gas': 5000000})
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

print(f"✓ Deployment info saved to deployment-info.json")
print("\nDeployment Summary:")
print(f"  Address: {contract_address}")
print(f"  TX Hash: {tx_hash.hex()}")
print(f"  Block: {tx_receipt.blockNumber}")
print(f"  Gas Used: {tx_receipt['gasUsed']}")
