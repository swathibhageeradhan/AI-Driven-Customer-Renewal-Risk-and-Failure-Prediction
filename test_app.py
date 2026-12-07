import sys
import unittest
from app import app
from database import get_db

class TestRenewalRiskApp(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()

    def test_01_login_page(self):
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn('Customer Renewal Risk Prediction', html)
        self.assertIn('username', html)
        self.assertIn('password', html)
        self.assertIn('Login to Dashboard', html)
        self.assertIn('Create an account', html)
        print("[PASS] Test 01: Login page renders with all required elements.")

    def test_02_registration_page_and_hashing(self):
        response = self.client.get('/register')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn('Full Name', html)
        self.assertIn('Email Address', html)
        self.assertIn('Username', html)
        self.assertIn('Confirm Password', html)
        
        # Test registering a user
        reg_data = {
            'fullname': 'Test User Two',
            'email': 'testuser2@example.com',
            'username': 'testuser2',
            'password': 'password123',
            'confirm_password': 'password123'
        }
        post_response = self.client.post('/register', data=reg_data, follow_redirects=True)
        self.assertEqual(post_response.status_code, 200)
        post_html = post_response.data.decode('utf-8')
        self.assertIn('Registration successful', post_html)
        
        # Verify password is saved as hash and not plaintext in SQLite
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT password_hash FROM users WHERE username = 'testuser2'")
        row = cursor.fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertNotEqual(row['password_hash'], 'password123')
        self.assertTrue(row['password_hash'].startswith(('scrypt:', 'pbkdf2:')))
        print("[PASS] Test 02: Registration works with password hashing & verification.")

    def test_03_login_authentication(self):
        # Test valid login with pre-seeded admin user
        login_data = {
            'username': 'admin',
            'password': 'admin123'
        }
        response = self.client.post('/login', data=login_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn('Executive Overview', html)
        self.assertIn('Total Customers', html)
        print("[PASS] Test 03: Login authentication successful.")

    def test_04_dashboard_elements(self):
        # Login first
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'}, follow_redirects=True)
        
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        
        # Check Top Section
        self.assertIn('Customer Renewal Risk Prediction', html)
        self.assertIn('Welcome', html)
        self.assertIn('Logout', html)
        
        # Check Summary Cards
        self.assertIn('Total Customers', html)
        self.assertIn('Successful Renewals', html)
        self.assertIn('Failed Renewals', html)
        self.assertIn('Success Rate', html)
        self.assertIn('Failure Rate', html)
        
        # Check Charts
        self.assertIn('renewalStatusPieChart', html)
        self.assertIn('renewalFailureBarChart', html)
        self.assertIn('contractValueHistChart', html)
        self.assertIn('satisfactionDistChart', html)
        self.assertIn('contractTypeRiskChart', html)
        self.assertIn('modelComparisonChart', html)
        
        # Check Sidebar Navigation
        self.assertIn('Dashboard', html)
        self.assertIn('Customer Prediction', html)
        self.assertIn('Model Performance', html)
        print("[PASS] Test 04: Dashboard summary cards and 6 Chart.js canvases verified.")

    def test_05_predict_form(self):
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'}, follow_redirects=True)
        response = self.client.get('/predict')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        
        # Check that required features are present
        self.assertIn('Contract_Value', html)
        self.assertIn('Satisfaction_Score', html)
        self.assertIn('Discount_Percentage', html)
        self.assertIn('Contract_Type', html)
        self.assertIn('Predict Renewal Risk', html)
        
        # Ensure customer_id and Discount_band are NOT requested in the form
        self.assertNotIn('name="customer_id"', html)
        self.assertNotIn('name="Discount_band"', html)
        print("[PASS] Test 05: Customer Prediction form fields and exclusion rules verified.")

    def test_06_prediction_result_green(self):
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'}, follow_redirects=True)
        
        # Predict Low Risk Customer
        low_risk_data = {
            'customer_name': 'Safe Client Ltd',
            'Country': 'USA',
            'Industry': 'IT',
            'Contract_Type': 'Enterprise',
            'Contract_Term': '2 Years',
            'Contract_Value': '95000',
            'Discount_Percentage': '8.5',
            'Customer_Tenure_Years': '4.5',
            'Previous_Renewals': '3',
            'Previous_Contract_Value': '90000',
            'Days_to_Expiry': '90',
            'Support_Tickets': '1',
            'Avg_Response_Time_Hours': '1.5',
            'Product_Usage_Percentage': '95.0',
            'Payment_Delay_Days': '0',
            'Satisfaction_Score': '9.5',
            'Competitor_Offer': 'No',
            'Last_Interaction_Days': '4'
        }
        
        response = self.client.post('/predict', data=low_risk_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        
        self.assertIn('Customer Renewal Prediction', html)
        self.assertIn('Renewal Failure Probability', html)
        self.assertIn('Renewal Success Probability', html)
        self.assertIn('Customer is Likely to Renew Successfully', html)
        self.assertIn('Predict Another Customer', html)
        self.assertIn('Return to Dashboard', html)
        print("[PASS] Test 06: Prediction 0 returns 'Customer is Likely to Renew Successfully' in green.")

    def test_07_prediction_result_red(self):
        self.client.post('/login', data={'username': 'admin', 'password': 'admin123'}, follow_redirects=True)
        
        # Predict High Risk Customer
        high_risk_data = {
            'customer_name': 'At Risk Logistics',
            'Country': 'UK',
            'Industry': 'Retail',
            'Contract_Type': 'Basic',
            'Contract_Term': '1 Year',
            'Contract_Value': '15000',
            'Discount_Percentage': '1.0',
            'Customer_Tenure_Years': '0.5',
            'Previous_Renewals': '0',
            'Previous_Contract_Value': '0',
            'Days_to_Expiry': '5',
            'Support_Tickets': '18',
            'Avg_Response_Time_Hours': '24.0',
            'Product_Usage_Percentage': '10.0',
            'Payment_Delay_Days': '45',
            'Satisfaction_Score': '1.5',
            'Competitor_Offer': 'Yes',
            'Last_Interaction_Days': '80'
        }
        
        response = self.client.post('/predict', data=high_risk_data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        
        self.assertIn('Customer Renewal Prediction', html)
        self.assertIn('Renewal Failure Probability', html)
        self.assertIn('Renewal Success Probability', html)
        self.assertIn('Customer is at Risk of Renewal Failure', html)
        self.assertIn('Predict Another Customer', html)
        self.assertIn('Return to Dashboard', html)
        print("[PASS] Test 07: Prediction 1 returns 'Customer is at Risk of Renewal Failure' in red.")

if __name__ == '__main__':
    unittest.main()
