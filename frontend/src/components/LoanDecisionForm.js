import React from 'react';

/**
 * LoanDecisionForm Component
 * Collects applicant information for loan decision prediction
 */
class LoanDecisionForm extends React.Component {
    constructor(props) {
        super(props);
        this.state = {
            age: 35,
            income: 50000,
            loan_amount: 15000,
            credit_history: 5,
            employment_years: 3,
            existing_debt: 5000,
            asset_value: 30000,
            loading: false,
            error: null,
            result: null
        };
    }

    handleChange = (event) => {
        const { name, value } = event.target;
        this.setState({ [name]: parseFloat(value) });
    }

    handleSubmit = async (event) => {
        event.preventDefault();
        this.setState({ loading: true, error: null });

        try {
            // Only send the required 7 fields to backend
            const payload = {
                age: this.state.age,
                income: this.state.income,
                loan_amount: this.state.loan_amount,
                credit_history: this.state.credit_history,
                employment_years: this.state.employment_years,
                existing_debt: this.state.existing_debt,
                asset_value: this.state.asset_value
            };

            const response = await fetch('http://localhost:5000/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(`HTTP ${response.status}: ${errorData.error || 'Unknown error'}`);
            }

            const data = await response.json();
            this.setState({ result: data, loading: false });
            this.props.onResult(data);

        } catch (error) {
            console.error('API Error:', error);
            this.setState({ error: error.message, loading: false });
        }
    }

    render() {
        const { age, income, loan_amount, credit_history, employment_years, existing_debt, asset_value, loading } = this.state;

        return (
            <div className="form-container">
                <h2>Loan Application Form</h2>
                <form onSubmit={this.handleSubmit}>
                    <div className="form-group">
                        <label>Age (years)</label>
                        <input type="number" name="age" value={age} onChange={this.handleChange} required />
                    </div>

                    <div className="form-group">
                        <label>Annual Income ($)</label>
                        <input type="number" name="income" value={income} onChange={this.handleChange} required />
                    </div>

                    <div className="form-group">
                        <label>Loan Amount Requested ($)</label>
                        <input type="number" name="loan_amount" value={loan_amount} onChange={this.handleChange} required />
                    </div>

                    <div className="form-group">
                        <label>Credit History (years)</label>
                        <input type="number" name="credit_history" value={credit_history} onChange={this.handleChange} required />
                    </div>

                    <div className="form-group">
                        <label>Employment Years</label>
                        <input type="number" name="employment_years" value={employment_years} onChange={this.handleChange} required />
                    </div>

                    <div className="form-group">
                        <label>Existing Debt ($)</label>
                        <input type="number" name="existing_debt" value={existing_debt} onChange={this.handleChange} required />
                    </div>

                    <div className="form-group">
                        <label>Asset Value ($)</label>
                        <input type="number" name="asset_value" value={asset_value} onChange={this.handleChange} required />
                    </div>

                    <button type="submit" disabled={loading}>
                        {loading ? 'Processing...' : 'Get Decision & Explanation'}
                    </button>
                </form>

                {this.state.error && <div className="error">{this.state.error}</div>}
            </div>
        );
    }
}

export default LoanDecisionForm;
