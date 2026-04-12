#!/usr/bin/env python3
"""Verify newly deployed contract"""

from web3 import Web3

w3 = Web3(Web3.HTTPProvider('http://localhost:7545'))

# New contract address from deployment
contract_addr = "0x5FbDB2315678afecb367f032d93F642f64180aa3"

print(f"Connected: {w3.is_connected()}")
print(f"Checking contract: {contract_addr}")

code = w3.eth.get_code(Web3.to_checksum_address(contract_addr))
print(f"Code length: {len(code)} bytes")

if len(code) > 0:
    print(f"✓ Contract deployed successfully!")
    print(f"First 100 chars of bytecode: {code.hex()[:100]}")
else:
    print(f"✗ Contract address is empty!")

# Get block info
print(f"\nBlockchain info:")
print(f"  Current block: {w3.eth.block_number}")
print(f"  Latest block transactions: {len(w3.eth.get_block('latest')['transactions'])} transactions")
