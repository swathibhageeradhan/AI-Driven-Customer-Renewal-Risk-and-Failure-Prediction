import os
import json
import sqlite3
import joblib
import pandas as pd
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import init_db, register_user, verify_user, save_prediction, get_recent_predictions

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'renewal-risk-secret-key-2026-ml-app')

# Initialize SQLite database
init_db()

# Load Trained ML Pipeline
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'customer_renewal_risk_model.pkl')
try:
    ml_pipeline = joblib.load(MODEL_PATH)
    print("Machine Learning Pipeline loaded successfully.")
except Exception as e:
    ml_pipeline = None
    print(f"Error loading ML model from {MODEL_PATH}: {e}")

# Load Pre-calculated Dashboard Data from real dataset
DASHBOARD_DATA_PATH = os.path.join(os.path.dirname(__file__), 'dashboard_data.json')
try:
    with open(DASHBOARD_DATA_PATH, 'r') as f:
        dashboard_stats = json.load(f)
except Exception as e:
    dashboard_stats = {
        'summary': {
            'total_customers': '895,117',
            'successful_renewals': '563,758',
            'failed_renewals': '331,359',
            'success_percentage': 62.98,
            'failure_percentage': 37.02
        },
        'charts': {}
    }

# Login Required Decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Both username and password are required.', 'danger')
            return render_template('login.html', username=username)
            
        user = verify_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['fullname'] = user['fullname']
            session['email'] = user['email']
            flash(f"Welcome back, {user['fullname']}!", 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password. Please try again.', 'danger')
            return render_template('login.html', username=username)
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        fullname = request.form.get('fullname', '').strip()
        email = request.form.get('email', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Form Validation
        errors = []
        if not fullname:
            errors.append("Full name is required.")
        if not email or '@' not in email or '.' not in email:
            errors.append("A valid email address is required.")
        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters long.")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters long.")
        if password != confirm_password:
            errors.append("Passwords do not match.")
            
        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('register.html', fullname=fullname, email=email, username=username)
            
        success, message = register_user(fullname, email, username, password)
        if success:
            flash(message, 'success')
            return redirect(url_for('login'))
        else:
            flash(message, 'danger')
            return render_template('register.html', fullname=fullname, email=email, username=username)
            
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    summary = dashboard_stats.get('summary', {})
    charts = dashboard_stats.get('charts', {})
    recent_preds = get_recent_predictions(limit=5)
    return render_template('dashboard.html', 
                           user=session, 
                           summary=summary, 
                           charts_json=json.dumps(charts),
                           recent_preds=recent_preds)

@app.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    if request.method == 'POST':
        try:
            # Extract customer features from form
            country = request.form.get('Country', 'USA').strip()
            industry = request.form.get('Industry', 'IT').strip()
            contract_type = request.form.get('Contract_Type', 'Enterprise').strip()
            contract_term = request.form.get('Contract_Term', '1 Year').strip()
            competitor_offer = request.form.get('Competitor_Offer', 'No').strip()
            
            # Numeric inputs
            customer_tenure = float(request.form.get('Customer_Tenure_Years', 1.0))
            contract_value = float(request.form.get('Contract_Value', 50000.0))
            discount_percentage = float(request.form.get('Discount_Percentage', 10.0))
            previous_renewals = int(request.form.get('Previous_Renewals', 1))
            previous_contract_val = float(request.form.get('Previous_Contract_Value', 45000.0))
            days_to_expiry = int(request.form.get('Days_to_Expiry', 30))
            support_tickets = int(request.form.get('Support_Tickets', 3))
            avg_response_hours = float(request.form.get('Avg_Response_Time_Hours', 4.0))
            product_usage_pct = float(request.form.get('Product_Usage_Percentage', 75.0))
            payment_delay_days = int(request.form.get('Payment_Delay_Days', 5))
            satisfaction_score = float(request.form.get('Satisfaction_Score', 7.5))
            last_interaction_days = int(request.form.get('Last_Interaction_Days', 15))
            
            customer_name = request.form.get('customer_name', 'Client Enterprise').strip()
            
            # Prepare exact DataFrame matching model expectations
            # Notice: The pipeline expects Customer_ID at index 0, but form omits it per instructions.
            # We supply 'CUST_EVAL' behind the scenes which handle_unknown='ignore' handles gracefully.
            row_data = {
                'Customer_ID': ['CUST_EVAL'],
                'Country': [country],
                'Industry': [industry],
                'Contract_Type': [contract_type],
                'Contract_Term': [contract_term],
                'Customer_Tenure_Years': [customer_tenure],
                'Contract_Value': [contract_value],
                'Discount_Percentage': [discount_percentage],
                'Previous_Renewals': [previous_renewals],
                'Previous_Contract_Value': [previous_contract_val],
                'Days_to_Expiry': [days_to_expiry],
                'Support_Tickets': [support_tickets],
                'Avg_Response_Time_Hours': [avg_response_hours],
                'Product_Usage_Percentage': [product_usage_pct],
                'Payment_Delay_Days': [payment_delay_days],
                'Satisfaction_Score': [satisfaction_score],
                'Competitor_Offer': [competitor_offer],
                'Last_Interaction_Days': [last_interaction_days]
            }
            
            # Order columns exactly matching pipeline.feature_names_in_
            if ml_pipeline and hasattr(ml_pipeline, 'feature_names_in_'):
                expected_cols = list(ml_pipeline.feature_names_in_)
                input_df = pd.DataFrame(row_data)[expected_cols]
            else:
                input_df = pd.DataFrame(row_data)
                
            # Perform prediction using ML Pipeline
            if ml_pipeline:
                pred = int(ml_pipeline.predict(input_df)[0])
                proba = ml_pipeline.predict_proba(input_df)[0]
                success_prob = round(float(proba[0]) * 100, 2)
                failure_prob = round(float(proba[1]) * 100, 2)
            else:
                # Fallback rule-based estimation if model is unavailable
                failure_prob = 75.0 if (satisfaction_score < 5 or competitor_offer == 'Yes') else 20.0
                success_prob = 100.0 - failure_prob
                pred = 1 if failure_prob >= 50.0 else 0
                
            # Store in prediction database
            save_prediction(
                username=session.get('username', 'anonymous'),
                customer_name=customer_name,
                contract_type=contract_type,
                contract_value=contract_value,
                satisfaction_score=satisfaction_score,
                prediction=pred,
                failure_prob=failure_prob,
                success_prob=success_prob
            )
            
            # Customer details dict for displaying on result page
            customer_summary = {
                'Customer Name': customer_name,
                'Country': country,
                'Industry': industry,
                'Contract Type': contract_type,
                'Contract Term': contract_term,
                'Contract Value': f"${contract_value:,.2f}",
                'Discount Percentage': f"{discount_percentage}%",
                'Customer Tenure': f"{customer_tenure} Years",
                'Previous Renewals': previous_renewals,
                'Previous Contract Value': f"${previous_contract_val:,.2f}",
                'Days to Expiry': f"{days_to_expiry} Days",
                'Support Tickets': support_tickets,
                'Avg Response Time': f"{avg_response_hours} Hours",
                'Product Usage': f"{product_usage_pct}%",
                'Payment Delay': f"{payment_delay_days} Days",
                'Satisfaction Score': f"{satisfaction_score} / 10",
                'Competitor Offer': competitor_offer,
                'Last Interaction': f"{last_interaction_days} Days Ago"
            }
            
            return render_template('result.html',
                                   user=session,
                                   prediction=pred,
                                   failure_prob=failure_prob,
                                   success_prob=success_prob,
                                   customer_summary=customer_summary,
                                   customer_name=customer_name)
                                   
        except Exception as e:
            flash(f"Error executing prediction: {str(e)}", 'danger')
            return redirect(url_for('predict'))
            
    return render_template('predict.html', user=session)

@app.route('/model-performance')
@login_required
def model_performance():
    charts = dashboard_stats.get('charts', {})
    return render_template('performance.html', 
                           user=session, 
                           charts_json=json.dumps(charts))

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
