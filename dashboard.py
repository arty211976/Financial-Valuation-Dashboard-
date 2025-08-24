"""
Financial Valuation Dashboard
Flask-based web interface for company financial valuation calculations
"""

from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
import json
import pandas as pd
import os
from datetime import datetime
from financial_calculator import FinancialCalculator
import traceback

app = Flask(__name__)
app.secret_key = 'financial_valuation_secret_key_2024'

# Initialize calculator with reference table path
CSV_PATH = r"Reference Table.csv"
calculator = FinancialCalculator(CSV_PATH)

@app.route('/')
def index():
    """Render the main dashboard page"""
    print(f"DEBUG: Index page accessed")
    return render_template('index.html')

@app.route('/test', methods=['POST'])
def test_form():
    """Test route to verify form submission is working"""
    print(f"DEBUG: Test form submitted")
    print(f"DEBUG: Form data: {dict(request.form)}")
    return "Form submitted successfully!"

@app.route('/test_investor_return')
def test_investor_return():
    """Test route to verify investor return processing"""
    test_data = {
        "company": "TEST",
        "financial_year_end": "2024-12-31",
        "shareholder_equity_SGD_million": 1000,
        "shares_issued_million": 100,
        "earnings_per_share_SGD": 1.0,
        "dividend_per_share_SGD": 0.5,
        "investor_return": "10%"
    }
    
    return f"""
    <h1>Investor Return Test</h1>
    <p>Test data: {test_data}</p>
    <p>Investor return: {test_data.get('investor_return', 'NOT_FOUND')}</p>
    <p><a href="/">Back to Dashboard</a></p>
    """

@app.route('/calculate', methods=['POST'])
def calculate():
    """Handle calculation requests from all input methods"""
    print(f"DEBUG: ===== CALCULATE FUNCTION CALLED =====")
    print(f"DEBUG: Request method: {request.method}")
    print(f"DEBUG: Request form data: {dict(request.form)}")
    print(f"DEBUG: Request files: {dict(request.files)}")
    
    try:
        # Get form data
        input_method = request.form.get('input_method')
        # Get investor return from form
        investor_return = request.form.get('investor_return', '10')
        json_input = request.form.get('json_input', '')
        csv_file = request.files.get('csv_file')
        markdown_input = request.form.get('markdown_input', '')
        
        print(f"DEBUG: Form data received:")
        print(f"  input_method: {input_method}")
        print(f"  investor_return: {investor_return}")
        print(f"  json_input: {json_input}")
        print(f"  markdown_input: {markdown_input}")
        print(f"  csv_file: {csv_file}")
        
        # Validate investor return (dropdown ensures 8-14 range, no decimals)
        try:
            investor_return_float = float(investor_return)
            if investor_return_float < 8 or investor_return_float > 14:
                flash('Invalid investor return value selected', 'error')
                return redirect(url_for('index'))
                
        except ValueError:
            flash('Invalid investor return value', 'error')
            return redirect(url_for('index'))
        
        # Parse company data based on input method
        company_data = None
        if input_method == 'json':
            json_input_raw = request.form.get('json_input', '')
            print(f"DEBUG: Processing JSON input method")
            print(f"DEBUG: Raw json_input from form: '{json_input_raw}'")
            print(f"DEBUG: Form data keys: {list(request.form.keys())}")
            print(f"DEBUG: All form data: {dict(request.form)}")
            company_data = handle_json_input(json_input_raw)
        elif input_method == 'csv':
            company_data = handle_csv_input(request.files.get('csv_file'))
        elif input_method == 'markdown':
            company_data = handle_markdown_input(request.form.get('markdown_input', ''))
        else:
            flash('Invalid input method selected', 'error')
            return redirect(url_for('index'))
        
        print(f"DEBUG: Company data after parsing: {company_data}")
        
        if "error" in company_data:
            flash(f'Input error: {company_data["error"]}', 'error')
            return redirect(url_for('index'))
        
        # Store ROE warnings for user display
        roe_warnings = []
        
        # Add investor return to company data for display
        company_data['investor_return'] = f"{int(investor_return_float)}%"
        print(f"DEBUG: Added investor_return to company_data: {company_data['investor_return']}")
        print(f"DEBUG: Full company_data after adding investor_return: {company_data}")
        
        # Call calculator with warning collection
        try:
            print(f"DEBUG: Calling calculator with investor_return: {str(int(investor_return_float))}")
            results = calculator.calculate_all_steps(company_data, str(int(investor_return_float)), roe_warnings)
            print(f"DEBUG: Calculator returned results: {results}")
            
            # Display ROE warnings if any
            for warning in roe_warnings:
                flash(warning, 'warning')
                
            # Check if calculation was successful
            if "error" not in results:
                print(f"DEBUG: Calculation successful, storing results with investor_return: {results.get('input_data', {}).get('investor_return', 'NOT_FOUND')}")
                app.config['last_results'] = results
                return redirect(url_for('results'))
            else:
                flash(f'Calculation error: {results["error"]}', 'error')
                return redirect(url_for('index'))
                
        except Exception as e:
            flash(f'Calculation error: {str(e)}', 'error')
            return redirect(url_for('index'))
        
    except Exception as e:
        flash(f'Unexpected error: {str(e)}', 'error')
        traceback.print_exc()
    
    return redirect(url_for('index'))

def handle_json_input(json_input: str) -> dict:
    """Handle JSON input validation and parsing"""
    try:
        print(f"DEBUG: Raw JSON input: '{json_input}'")
        print(f"DEBUG: JSON input type: {type(json_input)}")
        print(f"DEBUG: JSON input length: {len(json_input)}")
        
        if not json_input.strip():
            return {"error": "JSON input is required"}
        
        data = json.loads(json_input)
        print(f"DEBUG: Parsed JSON data: {data}")
        print(f"DEBUG: Data keys: {list(data.keys())}")
        
        # Validate required fields
        required_fields = [
            "company", "financial_year_end", "shareholder_equity_SGD_million",
            "shares_issued_million", "earnings_per_share_SGD", "dividend_per_share_SGD"
        ]
        
        missing_fields = [field for field in required_fields if field not in data or data[field] is None]
        print(f"DEBUG: Missing fields: {missing_fields}")
        print(f"DEBUG: Field values:")
        for field in required_fields:
            print(f"  {field}: {data.get(field, 'NOT_FOUND')} (type: {type(data.get(field))})")
        
        if missing_fields:
            return {"error": f"Missing required fields: {', '.join(missing_fields)}"}
        
        # Validate numeric values
        numeric_fields = [
            "shareholder_equity_SGD_million", "shares_issued_million",
            "earnings_per_share_SGD", "dividend_per_share_SGD"
        ]
        
        for field in numeric_fields:
            try:
                value = float(data[field])
                if value <= 0:
                    return {"error": f"{field} must be greater than 0"}
            except (ValueError, TypeError):
                return {"error": f"{field} must be a valid number"}
        
        return data
        
    except json.JSONDecodeError as e:
        print(f"DEBUG: JSON decode error: {e}")
        return {"error": f"Invalid JSON format: {str(e)}"}
    except Exception as e:
        print(f"DEBUG: JSON processing error: {e}")
        return {"error": f"JSON processing error: {str(e)}"}

def handle_csv_input(csv_file) -> dict:
    """Handle CSV file upload and parsing"""
    try:
        if not csv_file or csv_file.filename == '':
            return {"error": "CSV file is required"}
        
        if not csv_file.filename.endswith('.csv'):
            return {"error": "File must be a CSV file"}
        
        # Read CSV
        df = pd.read_csv(csv_file)
        
        # Check if required columns exist
        required_columns = [
            "company", "financial_year_end", "shareholder_equity_SGD_million",
            "shares_issued_million", "earnings_per_share_SGD", "dividend_per_share_SGD"
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return {"error": f"Missing required columns: {', '.join(missing_columns)}"}
        
        # Take first row as company data
        company_data = df.iloc[0].to_dict()
        
        # Validate data
        return handle_json_input(json.dumps(company_data))
        
    except Exception as e:
        return {"error": f"CSV processing error: {str(e)}"}

def handle_markdown_input(markdown_input: str) -> dict:
    """Handle markdown/text input parsing"""
    try:
        if not markdown_input.strip():
            return {"error": "Markdown input is required"}
        
        # Simple parsing for key-value pairs
        lines = markdown_input.strip().split('\n')
        data = {}
        
        for line in lines:
            line = line.strip()
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower().replace(' ', '_')
                value = value.strip()
                
                # Convert numeric values
                if any(numeric_field in key for numeric_field in ['million', 'sgd']):
                    try:
                        value = float(value.replace(',', ''))
                    except ValueError:
                        pass
                
                data[key] = value
        
        # Map to expected format
        mapping = {
            'company': 'company',
            'financial_year_end': 'financial_year_end',
            'shareholder_equity_sgd_million': 'shareholder_equity_SGD_million',
            'shares_issued_million': 'shares_issued_million',
            'earnings_per_share_sgd': 'earnings_per_share_SGD',
            'dividend_per_share_sgd': 'dividend_per_share_SGD'
        }
        
        mapped_data = {}
        for old_key, new_key in mapping.items():
            if old_key in data:
                mapped_data[new_key] = data[old_key]
        
        # Validate required fields
        required_fields = list(mapping.values())
        missing_fields = [field for field in required_fields if field not in mapped_data]
        if missing_fields:
            return {"error": f"Missing required fields: {', '.join(missing_fields)}"}
        
        return mapped_data
        
    except Exception as e:
        return {"error": f"Markdown processing error: {str(e)}"}

@app.route('/results')
def results():
    """Display calculation results"""
    results = app.config.get('last_results')
    if not results:
        flash('No calculation results available', 'error')
        return redirect(url_for('index'))
    
    return render_template('results.html', results=results)

@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    """API endpoint for programmatic calculations"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        company_data = data.get('company_data', {})
        investor_return = data.get('investor_return', '10')
        
        # Validate investor return
        try:
            investor_return_float = float(investor_return)
            if investor_return_float < 10:
                return jsonify({"error": "Investor return must be at least 10%"}), 400
        except ValueError:
            return jsonify({"error": "Invalid investor return value"}), 400
        
        # Validate company data
        validation_result = handle_json_input(json.dumps(company_data))
        if 'error' in validation_result:
            return jsonify({"error": validation_result['error']}), 400
        
        # Perform calculations
        results = calculator.calculate_all_steps(company_data, investor_return)
        
        if 'error' in results:
            return jsonify({"error": results['error']}), 400
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({"error": f"API error: {str(e)}"}), 500

@app.route('/download_results')
def download_results():
    """Download results as JSON file"""
    results = app.config.get('last_results')
    if not results:
        flash('No results to download', 'error')
        return redirect(url_for('index'))
    
    filename = f"financial_valuation_{results['company']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    response = jsonify(results)
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'
    return response

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
