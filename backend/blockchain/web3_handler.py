"""
Web3 Handler for Ethereum Blockchain Integration
Handles smart contract interactions and transaction management
"""

from web3 import Web3
import json
from typing import Optional, Dict, Any
import time
import os

# File logging for debugging
LOG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'blockchain_tx.log')
def log_tx(msg):
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(f"{msg}\n")
            f.flush()
    except:
        pass


class BlockchainHandler:
    """Manages Ethereum blockchain interactions"""
    
    def __init__(
        self,
        provider_url: str = "http://localhost:7545",
        contract_address: Optional[str] = None,
        contract_abi: list = None,
        private_key: Optional[str] = None
    ):
        """
        Initialize Blockchain Handler
        
        Args:
            provider_url: Ethereum node provider URL
            contract_address: Smart contract address
            contract_abi: Smart contract ABI
            private_key: Private key for signing transactions
        """
        self.provider_url = provider_url
        self.w3 = Web3(Web3.HTTPProvider(provider_url))
        self.contract_address = contract_address
        self.contract_abi = contract_abi or []
        self.private_key = private_key
        self.contract = None
        self.account = None
        self.account_address = None
        self.use_local_unlocked_account = False
        
        # Initialize connection
        self._initialize_connection()
    
    
    def _initialize_connection(self):
        """Initialize Web3 connection and contract"""
        try:
            if not self.w3.is_connected():
                print("[WARNING] Cannot connect to Ethereum provider")
                return
            
            print(f"[INFO] Connected to Ethereum: {self.w3.eth.chain_id}")
            
            # Set up account if private key provided
            if self.private_key:
                self.account = self.w3.eth.account.from_key(self.private_key)
                print(f"[INFO] Account: {self.account.address}")

                # If this key has no funds on current Ganache session, fallback to unlocked account
                try:
                    balance = self.w3.eth.get_balance(self.account.address)
                    if balance == 0:
                        print("[WARNING] Private key account has 0 balance on this network; falling back to unlocked account")
                        self.account = None
                except Exception:
                    self.account = None

            # Fallback: use first unlocked local account (Ganache/Hardhat node)
            if not self.account:
                try:
                    local_accounts = self.w3.eth.accounts
                    if local_accounts:
                        self.account_address = local_accounts[0]
                        self.use_local_unlocked_account = True
                        print(f"[INFO] Using unlocked local account: {self.account_address}")
                except Exception:
                    pass
            
            # Initialize contract if address and ABI provided
            if self.contract_address and self.contract_abi:
                self.contract = self.w3.eth.contract(
                    address=Web3.to_checksum_address(self.contract_address),
                    abi=self.contract_abi
                )
                print(f"[INFO] Contract initialized: {self.contract_address}")
        
        except Exception as e:
            print(f"[ERROR] Connection initialization failed: {str(e)}")
    
    
    def is_connected(self) -> bool:
        """Check if connected to blockchain"""
        try:
            return self.w3.is_connected()
        except Exception:
            return False
    
    
    def get_chain_id(self) -> Optional[int]:
        """Get blockchain chain ID"""
        try:
            if self.is_connected():
                return self.w3.eth.chain_id
            return None
        except Exception:
            return None
    
    
    def get_gas_price(self) -> Optional[int]:
        """Get current gas price"""
        try:
            if self.is_connected():
                return self.w3.eth.gas_price
            return None
        except Exception:
            return None
    
    
    def get_account_balance(self, address: Optional[str] = None) -> Optional[float]:
        """Get account balance in ETH"""
        try:
            if not self.is_connected():
                return None
            
            addr = address or self.account.address
            balance_wei = self.w3.eth.get_balance(addr)
            balance_eth = self.w3.from_wei(balance_wei, 'ether')
            
            return float(balance_eth)
        except Exception as e:
            print(f"[ERROR] Could not get balance: {str(e)}")
            return None
    
    
    def log_decision(
        self,
        decision_hash: str,
        decision: str,
        probability: float
    ) -> Optional[str]:
        """
        Log decision on blockchain
        """
        try:
            log_tx(f"[LOG_DECISION] START: hash={decision_hash[:16]}..., decision={decision}, prob={probability}")
            
            if not self.is_connected():
                log_tx(f"[LOG_DECISION] Not connected")
                return None
            
            if not self.contract or (not self.account and not self.account_address):
                log_tx(f"[LOG_DECISION] Contract/account not initialized")
                return None

            from_address = self.account.address if self.account else self.account_address
            log_tx(f"[LOG_DECISION] from_address={from_address}")
           
            should_sign = self.account is not None and bool(self.private_key)

            try:
                estimated_gas = self.contract.functions.logDecision(
                    decision_hash,
                    decision,
                    int(probability * 100)
                ).estimate_gas({'from': from_address})
                log_tx(f"[LOG_DECISION] estimated_gas={estimated_gas}")
            except Exception:
                estimated_gas = 1200000
                log_tx(f"[LOG_DECISION] Using fallback gas: {estimated_gas}")

            gas_limit = max(int(estimated_gas * 1.3), 1200000)
            tx_params = {
                'from': from_address,
                'gas': gas_limit,
                'gasPrice': self.w3.eth.gas_price,
                'nonce': self.w3.eth.get_transaction_count(from_address),
            }

            if not should_sign:
                log_tx(f"[LOG_DECISION] Transacting (unlocked account)")
                tx_hash = self.contract.functions.logDecision(
                    decision_hash,
                    decision,
                    int(probability * 100)
                ).transact(tx_params)
            else:
                log_tx(f"[LOG_DECISION] Signing transaction")
                tx_data = self.contract.functions.logDecision(
                    decision_hash,
                    decision,
                    int(probability * 100)
                ).build_transaction(tx_params)

                signed_tx = self.w3.eth.account.sign_transaction(tx_data, self.private_key)
                raw_tx = getattr(signed_tx, 'rawTransaction', None) or getattr(signed_tx, 'raw_transaction', None)
                tx_hash = self.w3.eth.send_raw_transaction(raw_tx)
            
            log_tx(f"[LOG_DECISION] SUCCESS: tx_hash={tx_hash.hex()}")
            return tx_hash.hex()
        
        except Exception as e:
            log_tx(f"[LOG_DECISION] EXCEPTION: {type(e).__name__}: {str(e)}")
            return None
    
    
    def wait_for_transaction(
        self,
        tx_hash: str,
        timeout: int = 60
    ) -> Optional[Dict[str, Any]]:
        """
        Wait for transaction to be mined
        """
        try:
            log_tx(f"[ENTER] wait_for_transaction: {tx_hash}")
            
            if not self.is_connected():
                log_tx(f"[EXIT] wait_for_transaction: Not connected")
                return None
            
            log_tx(f"[CALL] wait_for_transaction_receipt with timeout={timeout}")
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
            log_tx(f"[RECV] receipt: {receipt is not None}")
            
            if not receipt:
                log_tx(f"[EXIT] wait_for_transaction: No receipt")
                return None
            
            tx_status = receipt.get('status')
            log_tx(f"[STATUS] tx_status={tx_status}, type={type(tx_status).__name__}")
            
            if tx_status == 1:
                log_tx(f"[SUCCESS] Transaction mined")
                return dict(receipt)
            elif tx_status == 0:
                log_tx(f"[REVERT] Transaction reverted")
                return None
            else:
                log_tx(f"[UNKNOWN] Transaction status unknown, returning receipt anyway")
                return dict(receipt) if receipt else None
        
        except Exception as e:
            log_tx(f"[EXCEPTION] {type(e).__name__}: {str(e)}")
            return None
    
    
    def verify_decision(self, decision_hash: str) -> Optional[Dict[str, Any]]:
        """
        Verify decision stored on blockchain
        
        Args:
            decision_hash: SHA256 hash of decision
        
        Returns:
            Decision data from blockchain if found
        """
        try:
            if not self.is_connected() or not self.contract:
                print(f"[DEBUG] Cannot verify: connected={self.is_connected()}, contract_exists={self.contract is not None}")
                return None
            
            # Query contract for decision
            try:
                decision_data = self.contract.functions.getDecision(decision_hash).call()
                print(f"[DEBUG] getDecision response: {decision_data}")
            except Exception as call_error:
                print(f"[ERROR] Contract call failed for hash {decision_hash}: {str(call_error)}")
                # Return a default response indicating blockchain error
                return {
                    'decision_hash': decision_hash,
                    'exists': False,
                    'error': str(call_error)
                }
            
            # Check if decision exists (exists field is 4th element)
            if decision_data and len(decision_data) >= 4 and decision_data[3]:
                return {
                    'decision_hash': decision_hash,
                    'decision': decision_data[0],
                    'probability': decision_data[1] / 100.0 if decision_data[1] > 0 else 0.0,
                    'timestamp': decision_data[2],
                    'exists': decision_data[3]
                }
            
            # Decision not found on blockchain
            return {
                'decision_hash': decision_hash,
                'exists': False
            }
        
        except Exception as e:
            print(f"[ERROR] Decision verification failed: {str(e)}")
            return {
                'decision_hash': decision_hash,
                'exists': False,
                'error': str(e)
            }
    
    
    def get_decision_history(self, limit: int = 100) -> list:
        """
        Get decision history from blockchain
        
        Args:
            limit: Number of decisions to retrieve
        
        Returns:
            List of decisions
        """
        try:
            if not self.is_connected() or not self.contract:
                return []
            
            # Query contract events
            decision_logs = self.contract.events.DecisionLogged.get_logs(
                from_block='latest',
                to_block='latest'
            )
            
            history = []
            for log in decision_logs[:limit]:
                history.append({
                    'decision_hash': log['args'].get('decisionHash'),
                    'decision': log['args'].get('decision'),
                    'probability': log['args'].get('probability'),
                    'timestamp': log['args'].get('timestamp'),
                    'block_number': log['blockNumber'],
                    'tx_hash': log['transactionHash'].hex()
                })
            
            return history
        
        except Exception as e:
            print(f"[ERROR] Could not retrieve history: {str(e)}")
            return []
    
    
    def create_audit_trail(self, decision_hash: str) -> Dict[str, Any]:
        """
        Create complete audit trail for a decision
        
        Args:
            decision_hash: Decision hash
        
        Returns:
            Audit trail information
        """
        try:
            decision_data = self.verify_decision(decision_hash)
            
            if not decision_data:
                return {'status': 'not_found'}
            
            return {
                'status': 'verified',
                'decision_data': decision_data,
                'verification_time': time.time(),
                'blockchain_url': f"{self.provider_url}/transaction/{decision_data.get('tx_hash', '')}",
                'immutable': True
            }
        
        except Exception as e:
            print(f"[ERROR] Audit trail creation failed: {str(e)}")
            return {'status': 'error', 'message': str(e)}
