import React from 'react';
import LoanDecisionForm from './components/LoanDecisionForm';
import DecisionDisplay from './components/DecisionDisplay';
import AuditTrail from './components/AuditTrail';
import './App.css';

/**
 * Main App Component
 * Blockchain-Verified Explainable AI for Trustworthy Decision Support Systems
 */
class App extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            currentTab: 'predict',
            decisionResult: null,
            systemHealth: {}
        };
    }

    componentDidMount() {
        this.checkSystemHealth();
        setInterval(this.checkSystemHealth, 30000); // Check every 30 seconds
    }

    checkSystemHealth = async () => {
        try {
            const response = await fetch('http://localhost:5000/api/health');
            const health = await response.json();
            this.setState({ systemHealth: health });
        } catch (error) {
            console.error('Health check failed:', error);
        }
    }

    handleDecisionResult = (result) => {
        this.setState({ decisionResult: result });
    }

    switchTab = (tab) => {
        this.setState({ currentTab: tab });
    }

    render() {
        const { currentTab, decisionResult, systemHealth } = this.state;

        return (
            <div className="app">
                {/* Header */}
                <header className="header">
                    <div className="header-content">
                        <h1>🔗 Blockchain-Verified Explainable AI</h1>
                        <p>Trustworthy Loan Approval Decision Support System</p>
                    </div>
                    <div className="health-status">
                        <span className={`status ${systemHealth.status === 'healthy' ? 'healthy' : 'unhealthy'}`}>
                            {systemHealth.status === 'healthy' ? '✓ System Healthy' : '✗ System Error'}
                        </span>
                    </div>
                </header>

                {/* Navigation */}
                <nav className="navbar">
                    <button
                        className={currentTab === 'predict' ? 'active' : ''}
                        onClick={() => this.switchTab('predict')}
                    >
                        📋 Make Prediction
                    </button>
                    <button
                        className={currentTab === 'audit' ? 'active' : ''}
                        onClick={() => this.switchTab('audit')}
                    >
                        📊 Audit Trail
                    </button>
                    <button
                        className={currentTab === 'about' ? 'active' : ''}
                        onClick={() => this.switchTab('about')}
                    >
                        ℹ️ About
                    </button>
                </nav>

                {/* Main Content */}
                <main className="main-content">
                    {currentTab === 'predict' && (
                        <div className="tab-content">
                            <LoanDecisionForm onResult={this.handleDecisionResult} />
                            {decisionResult && <DecisionDisplay result={decisionResult} />}
                        </div>
                    )}

                    {currentTab === 'audit' && (
                        <div className="tab-content">
                            <AuditTrail />
                        </div>
                    )}

                    {currentTab === 'about' && (
                        <div className="tab-content about">
                            <h2>About This System</h2>
                            <p>
                                This system integrates <strong>Explainable AI (XAI)</strong> with <strong>Blockchain</strong>
                                technology to create trustworthy, verifiable, and immutable loan approval decisions.
                            </p>
                            <h3>Key Features:</h3>
                            <ul>
                                <li>✅ <strong>SHAP Explanations</strong> - Understand why each decision was made</li>
                                <li>✅ <strong>Blockchain Verification</strong> - Immutable record of all decisions</li>
                                <li>✅ <strong>Audit Trail</strong> - Complete decision history</li>
                                <li>✅ <strong>Transparency</strong> - Full accountability and traceability</li>
                            </ul>
                            <h3>Technology Stack:</h3>
                            <p>Frontend: React | Backend: Flask | ML: Scikit-learn | XAI: SHAP | Blockchain: Ethereum</p>
                        </div>
                    )}
                </main>

                {/* Footer */}
                <footer className="footer">
                    <p>© 2024 Blockchain-Verified XAI System | M.Tech AIDS Microproject</p>
                </footer>
            </div>
        );
    }
}

export default App;
