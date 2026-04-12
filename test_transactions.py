#!/usr/bin/env python3
"""Check if the transactions from logs actually exist"""

from web3 import Web3
import json

w3 = Web3(Web3.HTTPProvider('http://localhost:7545'))

# Transactions from the test logs
tx_hashes = [
    "c2044d8a854c47df94d6400e697a0516fdf580126af10962e18e37d615c24972",
    "9eb7346a4b33f4680b8d49539bcb5a04543186e35ead3ff4db41382539344341",
    "da16baad4a6913b9c82f7a309f2dae8caf0c468596e7ac946475874bd3437007"
]

print(f"Connected: {w3.is_connected()}")
print(f"Current block: {w3.eth.block_number}")

for tx_hash in tx_hashes:
    print(f"\nChecking transaction: {tx_hash[:16]}...")
    try:
        tx = w3.eth.get_transaction(tx_hash)
        if tx:
            print(f"  ✓ Transaction found!")
            print(f"    From: {tx['from']}")
            print(f"    To: {tx['to']}")
            print(f"    Gas used: {tx.get('gas')}")
            print(f"    Data length: {len(tx['input'])} bytes")
        else:
            print(f"  ✗ Transaction not found")
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")

# Check deployment-info contract address
contract_addr = "0xea0921a231e3becAE61FfB4BA8Cea8035cEDb091"
print(f"\n\nChecking contract address: {contract_addr}")
try:
    code = w3.eth.get_code(Web3.to_checksum_address(contract_addr))
    print(f"  Code length: {len(code)} bytes")
    if len(code) == 0:
        print(f"  ✗ No contract at this address!")
except Exception as e:
    print(f"  Error: {e}")

# Let's see what's actually in the Ganache chain
print(f"\n\nBlockchain status:")
print(f"  Total blocks: {w3.eth.block_number}")
print(f"  Gas price: {w3.eth.gas_price}")
print(f"  Network ID: {w3.net.version}")
