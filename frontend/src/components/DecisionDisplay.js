import React from 'react';

/**
 * DecisionDisplay Component
 * Displays loan decision with SHAP explanations
 * FIXED: Now handles both ML predictions with SHAP and rule-based rejections
 */
class DecisionDisplay extends React.Component {
    render() {
        const { result } = this.props;

        if (!result) {
            return null;
        }

        const { decision, probability, confidence, explanations, blockchain, reason, validation_details } = result;
        const decisionColor = decision === 'APPROVED' ? '#4CAF50' : '#f44336';

        // Check if this is a rule-based rejection
        const isRuleBasedRejection = explanations?.type === 'Rule-Based Rejection';

        return (
            <div className="result-container">
                <h2>Decision Result</h2>

                {/* Decision Card */}
                <div className="decision-card" style={{ borderLeft: `5px solid ${decisionColor}` }}>
                    <div className="decision-status">
                        <h1 style={{ color: decisionColor }}>{decision}</h1>
                        <p className="probability">
                            Confidence: {typeof probability === 'number' ? (probability * 100).toFixed(2) : 'N/A'}%
                        </p>
                    </div>
                </div>

                {/* Rejection Reason (if applicable) */}
                {reason && (
                    <div className="rejection-reason" style={{ borderLeft: `5px solid ${decisionColor}`, padding: '15px', marginBottom: '20px', backgroundColor: '#f5f5f5' }}>
                        <h3>Reason</h3>
                        <p>{reason}</p>
                    </div>
                )}

                {/* Rule-Based Rejection Details */}
                {isRuleBasedRejection && validation_details && (
                    <div className="validation-details" style={{ padding: '15px', marginBottom: '20px', backgroundColor: '#fff3cd', borderRadius: '4px' }}>
                        <h3>Business Rules Validation</h3>
                        <ul style={{ listStyle: 'none', padding: 0 }}>
                            {Object.entries(validation_details).map(([rule, status]) => (
                                <li key={rule} style={{ padding: '5px 0', color: status === 'PASSED' ? '#4CAF50' : '#f44336' }}>
                                    {rule}: <strong>{status}</strong>
                                </li>
                            ))}
                        </ul>
                    </div>
                )}

                {/* SHAP Explanations - Only for ML-based decisions */}
                {!isRuleBasedRejection && explanations && explanations.shap_values && (
                    <div className="explanations-section">
                        <h3>Explainability (SHAP Values)</h3>
                        {typeof explanations.base_value === 'number' && (
                            <p className="base-value">
                                Base Value (Model Average): {explanations.base_value.toFixed(4)}
                            </p>
                        )}

                        {Array.isArray(explanations.feature_names) && Array.isArray(explanations.shap_values) && (
                            <div className="features-list">
                                {explanations.feature_names.map((name, idx) => {
                                    const shapValue = explanations.shap_values[idx];
                                    const isValidNumber = typeof shapValue === 'number';
                                    
                                    return (
                                        <div key={idx} className="feature-item">
                                            <div className="feature-name">{name}</div>
                                            <div className="shap-bar">
                                                <div
                                                    className={`bar ${isValidNumber && shapValue > 0 ? 'positive' : 'negative'}`}
                                                    style={{
                                                        width: isValidNumber ? `${Math.abs(shapValue) * 100}%` : '0%'
                                                    }}
                                                >
                                                </div>
                                            </div>
                                            <div className="shap-value">
                                                {isValidNumber ? shapValue.toFixed(4) : 'N/A'}
                                            </div>
                                        </div>
                                    );
                                })}
                            </div>
                        )}
                    </div>
                )}

                {/* Blockchain Verification */}
                {blockchain && (
                    <div className="blockchain-section">
                        <h3>Blockchain Verification</h3>
                        <div className="blockchain-info">
                            <p>
                                Status: <strong>
                                    {blockchain.verified ? '✓ Verified on Blockchain' : '✗ Not Verified'}
                                </strong>
                            </p>
                            {blockchain.transaction_hash && (
                                <p>
                                    Transaction Hash: <code>{blockchain.transaction_hash.substring(0, 20)}...</code>
                                </p>
                            )}
                            {typeof blockchain.block_number === 'number' && (
                                <p>
                                    Block Number: <strong>#{blockchain.block_number}</strong>
                                </p>
                            )}
                            {blockchain.timestamp && (
                                <p>
                                    Timestamp: {new Date(blockchain.timestamp).toLocaleString()}
                                </p>
                            )}
                        </div>
                    </div>
                )}
            </div>
        );
    }
}

export default DecisionDisplay;
