import React from 'react';

/**
 * AuditTrail Component
 * Displays decision history and blockchain audit trail
 */
class AuditTrail extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            auditTrail: [],
            loading: false,
            error: null,
            page: 1,
            limit: 20
        };
    }

    componentDidMount() {
        this.fetchAuditTrail();
    }

    fetchAuditTrail = async () => {
        this.setState({ loading: true, error: null });

        try {
            const { page, limit } = this.state;
            const response = await fetch(
                `http://localhost:5000/api/audit-trail?page=${page}&limit=${limit}`
            );

            if (!response.ok) {
                throw new Error('Failed to fetch audit trail');
            }

            const data = await response.json();
            this.setState({ auditTrail: data.audit_trail, loading: false });

        } catch (error) {
            this.setState({ error: error.message, loading: false });
        }
    }

    verifyDecision = async (decisionId) => {
        try {
            const response = await fetch(`http://localhost:5000/api/verify/${decisionId}`);
            const data = await response.json();
            alert(`Verification Status: ${data.blockchain_verified ? 'VERIFIED' : 'NOT VERIFIED'}`);
        } catch (error) {
            alert(`Verification Error: ${error.message}`);
        }
    }

    render() {
        const { auditTrail, loading, error } = this.state;

        return (
            <div className="audit-trail-container">
                <h2>Decision Audit Trail</h2>

                {error && <div className="error">{error}</div>}

                {loading ? (
                    <p>Loading audit trail...</p>
                ) : (
                    <table className="audit-table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Decision</th>
                                <th>Probability</th>
                                <th>Blockchain Verified</th>
                                <th>Timestamp</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            {auditTrail.map((entry) => (
                                <tr key={entry.id}>
                                    <td>{entry.id}</td>
                                    <td>
                                        <span className={`badge ${entry.decision.toLowerCase()}`}>
                                            {entry.decision}
                                        </span>
                                    </td>
                                    <td>{typeof entry.probability === 'number' ? (entry.probability * 100).toFixed(2) : 'N/A'}%</td>
                                    <td>
                                        {entry.blockchain_verified ? '✓' : '✗'}
                                    </td>
                                    <td>{new Date(entry.timestamp).toLocaleString()}</td>
                                    <td>
                                        <button
                                            onClick={() => this.verifyDecision(entry.id)}
                                            className="btn-verify"
                                        >
                                            Verify
                                        </button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>
        );
    }
}

export default AuditTrail;
