// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title LoanApprovalLog
 * @dev Smart contract for immutable loan decision logging on blockchain
 * Ensures data integrity, auditability, and tamper-proof records
 */

contract LoanApprovalLog {
    
    // ==================== STRUCTURES ====================
    
    struct Decision {
        string decisionHash;        // SHA256 hash of decision data
        string decision;            // "APPROVED" or "REJECTED"
        uint256 probability;        // Confidence (0-100)
        uint256 timestamp;          // Block timestamp
        address recordedBy;         // Address that recorded decision
        bool exists;                // Whether decision exists
    }
    
    struct AuditEntry {
        uint256 decisionId;
        address verifiedBy;
        uint256 verificationTime;
        string status;              // "verified", "queried", etc.
    }
    
    // ==================== STATE VARIABLES ====================
    
    mapping(string => Decision) public decisions;           // Hash -> Decision
    string[] public decisionList;                           // List of all decision hashes
    mapping(string => AuditEntry[]) public auditTrail;     // Hash -> Audit trail
    mapping(address => bool) public authorizedUsers;       // Authorized addresses
    
    uint256 public totalDecisions;
    uint256 public totalApproved;
    uint256 public totalRejected;
    address public contractOwner;
    
    // ==================== EVENTS ====================
    
    event DecisionLogged(
        string indexed decisionHash,
        string decision,
        uint256 probability,
        uint256 timestamp,
        address indexed recordedBy
    );
    
    event DecisionVerified(
        string indexed decisionHash,
        address indexed verifiedBy,
        uint256 timestamp
    );
    
    event AuthorizationChanged(
        address indexed user,
        bool authorized,
        uint256 timestamp
    );
    
    // ==================== MODIFIERS ====================
    
    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Only owner can call this");
        _;
    }
    
    modifier onlyAuthorized() {
        require(
            authorizedUsers[msg.sender] || msg.sender == contractOwner,
            "Not authorized to perform this action"
        );
        _;
    }
    
    modifier validDecisionHash(string memory _hash) {
        require(bytes(_hash).length == 64, "Invalid hash format");
        _;
    }
    
    modifier validDecision(string memory _decision) {
        bytes32 decision_hash = keccak256(abi.encodePacked(_decision));
        bytes32 approved = keccak256(abi.encodePacked("APPROVED"));
        bytes32 rejected = keccak256(abi.encodePacked("REJECTED"));
        
        require(
            decision_hash == approved || decision_hash == rejected,
            "Decision must be APPROVED or REJECTED"
        );
        _;
    }
    
    // ==================== CONSTRUCTOR ====================
    
    constructor() {
        contractOwner = msg.sender;
        authorizedUsers[msg.sender] = true;
        totalDecisions = 0;
        totalApproved = 0;
        totalRejected = 0;
    }
    
    // ==================== MAIN FUNCTIONS ====================
    
    /**
     * @dev Log a loan decision on blockchain
     * @param _decisionHash SHA256 hash of decision data
     * @param _decision "APPROVED" or "REJECTED"
     * @param _probability Confidence probability (0-100)
     */
    function logDecision(
        string memory _decisionHash,
        string memory _decision,
        uint256 _probability
    ) 
        public 
        validDecisionHash(_decisionHash)
        validDecision(_decision)
        returns (bool)
    {
        require(_probability <= 100, "Probability must be 0-100");
        require(!decisions[_decisionHash].exists, "Decision already logged");
        
        // Create decision record
        Decision memory newDecision = Decision({
            decisionHash: _decisionHash,
            decision: _decision,
            probability: _probability,
            timestamp: block.timestamp,
            recordedBy: msg.sender,
            exists: true
        });
        
        // Store decision
        decisions[_decisionHash] = newDecision;
        decisionList.push(_decisionHash);
        totalDecisions++;
        
        // Update counters
        if (keccak256(abi.encodePacked(_decision)) == keccak256(abi.encodePacked("APPROVED"))) {
            totalApproved++;
        } else {
            totalRejected++;
        }
        
        // Add initial audit entry
        AuditEntry memory auditEntry = AuditEntry({
            decisionId: totalDecisions - 1,
            verifiedBy: msg.sender,
            verificationTime: block.timestamp,
            status: "logged"
        });
        auditTrail[_decisionHash].push(auditEntry);
        
        emit DecisionLogged(_decisionHash, _decision, _probability, block.timestamp, msg.sender);
        
        return true;
    }
    
    /**
     * @dev Retrieve a decision from blockchain
     * @param _decisionHash Decision hash to retrieve
     */
    function getDecision(string memory _decisionHash)
        public
        view
        returns (
            string memory decision,
            uint256 probability,
            uint256 timestamp,
            bool exists
        )
    {
        Decision memory d = decisions[_decisionHash];
        return (d.decision, d.probability, d.timestamp, d.exists);
    }
    
    /**
     * @dev Verify decision integrity from blockchain
     * @param _decisionHash Decision hash to verify
     */
    function verifyDecision(string memory _decisionHash)
        public
        returns (bool)
    {
        require(decisions[_decisionHash].exists, "Decision not found");
        
        AuditEntry memory auditEntry = AuditEntry({
            decisionId: 0,
            verifiedBy: msg.sender,
            verificationTime: block.timestamp,
            status: "verified"
        });
        auditTrail[_decisionHash].push(auditEntry);
        
        emit DecisionVerified(_decisionHash, msg.sender, block.timestamp);
        
        return true;
    }
    
    /**
     * @dev Get audit trail for a decision
     * @param _decisionHash Decision hash
     */
    function getAuditTrail(string memory _decisionHash)
        public
        view
        returns (AuditEntry[] memory)
    {
        return auditTrail[_decisionHash];
    }
    
    /**
     * @dev Get all decisions count
     */
    function getTotalDecisions() public view returns (uint256) {
        return totalDecisions;
    }
    
    /**
     * @dev Get approval statistics
     */
    function getStatistics()
        public
        view
        returns (
            uint256 approved,
            uint256 rejected,
            uint256 total
        )
    {
        return (totalApproved, totalRejected, totalDecisions);
    }
    
    /**
     * @dev Get list of all decision hashes (paginated)
     */
    function getDecisionList(uint256 _offset, uint256 _limit)
        public
        view
        returns (string[] memory)
    {
        require(_offset < decisionList.length, "Offset out of bounds");
        
        uint256 end = _offset + _limit;
        if (end > decisionList.length) {
            end = decisionList.length;
        }
        
        string[] memory result = new string[](end - _offset);
        
        for (uint256 i = _offset; i < end; i++) {
            result[i - _offset] = decisionList[i];
        }
        
        return result;
    }
    
    // ==================== ADMIN FUNCTIONS ====================
    
    /**
     * @dev Authorize a user to log decisions
     */
    function authorizeUser(address _user) public onlyOwner {
        require(_user != address(0), "Invalid address");
        authorizedUsers[_user] = true;
        emit AuthorizationChanged(_user, true, block.timestamp);
    }
    
    /**
     * @dev Revoke authorization from a user
     */
    function revokeAuthorization(address _user) public onlyOwner {
        require(_user != contractOwner, "Cannot revoke owner authorization");
        authorizedUsers[_user] = false;
        emit AuthorizationChanged(_user, false, block.timestamp);
    }
    
    /**
     * @dev Check if user is authorized
     */
    function isAuthorized(address _user) public view returns (bool) {
        return authorizedUsers[_user] || _user == contractOwner;
    }
    
    /**
     * @dev Get contract information
     */
    function getContractInfo()
        public
        view
        returns (
            address owner,
            uint256 totalCount,
            uint256 approvedCount,
            uint256 rejectedCount
        )
    {
        return (contractOwner, totalDecisions, totalApproved, totalRejected);
    }
}
