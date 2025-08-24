# Financial Valuation Dashboard

A comprehensive web-based dashboard for calculating company valuations using advanced financial metrics and reference tables.

## 🚀 Features

- **Multiple Input Methods**: JSON, CSV, and Markdown input formats
- **Step-by-Step Calculations**: Clear breakdown of valuation process
- **Smart Validation**: Automatic ROE range clamping and user-friendly error messages
- **Reference Table Integration**: Uses CSV multiplier tool for accurate valuations
- **Responsive Design**: Modern Bootstrap-based interface with intuitive navigation
- **Real-time Validation**: Immediate feedback on input errors and constraints

## 📊 Calculation Steps

### Step A: Equity per Share
**Formula:** Shareholder Equity ÷ Shares Issued
- Converts millions to actual values for precise calculations
- Validates positive values only

### Step B: Payout Ratio
**Formula:** Dividend per Share ÷ Earnings per Share
- Ensures ratio stays within 0% to 100% range
- Critical for final valuation calculation

### Step C: Return on Equity (ROE)
**Formula:** (Earnings per Share × Shares Issued) ÷ Shareholder Equity
- **Range Constraint:** 5% to 60%
- **Auto-clamping:** Values below 5% → automatically set to 5%
- **Auto-clamping:** Values above 60% → automatically set to 60%
- **User Alert:** Dashboard shows warnings when ROE values are clamped

### Step D: Table Multipliers
- Extracts Table 1 and Table 2 values using ROE and Investor Return
- Uses CSV multiplier tool with interpolation for accurate results
- Handles edge cases and provides detailed multiplier information

### Final Valuation
**Formula:** (Payout Ratio × Table 1 Value × Equity Per Share) + ((1-Payout Ratio) × Table 2 Value × Equity Per Share)

## 🎯 Input Constraints & Validation

### Investor Required Return
- **Range:** 8% to 14% (whole numbers only)
- **Default:** 10%
- **Input Method:** Dropdown selector (no manual typing required)
- **Validation:** Ensures only valid percentages are selected

### ROE Range
- **Minimum:** 5%
- **Maximum:** 60%
- **Auto-clamping:** Automatically adjusts values outside range
- **User Notifications:** Clear warnings when values are clamped

### Data Format Requirements
- **Field Names:** Must match exactly (case-sensitive)
- **Numbers:** Positive values only, use decimal points (not commas)
- **Dates:** YYYY-MM-DD format
- **Currency:** All values in SGD (Singapore Dollars)

## 📋 Required Input Fields

| Field Name | Description | Example |
|------------|-------------|---------|
| `company` | Company name | "OCBC", "SATS" |
| `financial_year_end` | Year end date | "2024-12-31" |
| `shareholder_equity_SGD_million` | Total equity in SGD millions | 57616 |
| `shares_issued_million` | Total shares in millions | 18096 |
| `earnings_per_share_SGD` | EPS in SGD | 1.67 |
| `dividend_per_share_SGD` | DPS in SGD | 1.01 |

## ⚠️ Common Input Mistakes

- ❌ `shares_issued` → ✅ `shares_issued_million`
- ❌ `earning_per_share` → ✅ `earnings_per_share_SGD`
- ❌ `dividend_per_share` → ✅ `dividend_per_share_SGD`
- ❌ `equity` → ✅ `shareholder_equity_SGD_million`

## 🛠️ Prerequisites

- Python 3.8 or higher
- Virtual environment (venv)
- Required Python packages (see requirements_dashboard.txt)

## 📦 Installation & Setup

### Step 1: Create Virtual Environment
```bash
python -m venv venv
```

### Step 2: Activate Virtual Environment
**Windows PowerShell:**
```powershell
Scripts\Activate.ps1
```

**Windows Command Prompt:**
```cmd
Scripts\activate.bat
```

**Linux/Mac:**
```bash
source Scripts/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements_dashboard.txt
```

## 🚀 Running the Dashboard

### Step 1: Navigate to Project Directory
```bash
cd C:\Users\Arty2\CrewAIProjects\Financial
```

### Step 2: Activate Virtual Environment
```bash
Scripts\Activate.ps1
```

### Step 3: Run Dashboard
```bash
python dashboard.py
```

### Step 4: Access Dashboard
Open your browser and navigate to: `http://127.0.0.1:5000`

## 📥 Input Data Format

### JSON Format
```json
{
  "company": "COMPANY_NAME",
  "financial_year_end": "YYYY-MM-DD",
  "shareholder_equity_SGD_million": 1000,
  "shares_issued_million": 100,
  "earnings_per_share_SGD": 1.00,
  "dividend_per_share_SGD": 0.50
}
```

### CSV Format
```csv
company,financial_year_end,shareholder_equity_SGD_million,shares_issued_million,earnings_per_share_SGD,dividend_per_share_SGD
SATS,2024-12-31,2770,1585.106383,0.03596,0.015
```

### Markdown Format
```markdown
Company: COMPANY_NAME
Financial Year End: YYYY-MM-DD
Shareholder Equity SGD Million: 1000
Shares Issued Million: 100
Earnings Per Share SGD: 1.00
Dividend Per Share SGD: 0.50
```

## 🔍 Important Notes

### ROE Auto-Clamping
- **Below 5%:** Automatically set to 5% with user warning
- **Above 60%:** Automatically set to 60% with user warning
- **Warnings:** Displayed as flash messages on dashboard
- **Calculations:** Use clamped values for accurate results

### Investor Return Selection
- **Dropdown Menu:** Prevents invalid input
- **Range:** 8% to 14% (whole numbers only)
- **Default:** 10% (minimum requirement)
- **Validation:** Ensures only valid percentages are processed

### Data Validation
- **Field Names:** Must match exactly (case-sensitive)
- **Numbers:** Positive values only
- **Format:** Use decimal points, not commas
- **Currency:** All values in SGD

## 🚨 Troubleshooting

### Common Issues

#### "Port already in use" Error
- **Solution:** Change port in `dashboard.py`
- **Alternative:** Kill existing process using port 5000

#### "Permission denied" Error
- **Solution:** Run PowerShell as Administrator
- **Alternative:** Use different port number

#### ROE Range Warnings
- **Normal Behavior:** Dashboard automatically clamps ROE values
- **Action Required:** Review input data if warnings appear
- **Calculation Impact:** Uses clamped values for accurate results

#### Input Validation Errors
- **Check:** Field names match exactly (case-sensitive)
- **Verify:** All required fields are provided
- **Format:** Use correct data types and formats

### Debug Features
- **Test Button:** Located at bottom of dashboard
- **Form Validation:** Real-time input checking
- **Error Messages:** Clear, actionable feedback
- **Console Logging:** Detailed debugging information

## 📁 Project Structure

```
Financial/
├── dashboard.py                 # Main Flask application
├── financial_calculator.py      # Core calculation logic
├── csv_multiplier_tool.py      # Table multiplier extraction tool
├── Reference Table.csv          # Multiplier reference data
├── templates/
│   ├── index.html              # Main dashboard interface
│   └── results.html            # Calculation results display
├── requirements_dashboard.txt   # Dashboard dependencies
├── requirements.txt             # Full project dependencies
├── Scripts/                    # Virtual environment (venv)
└── README.md                   # This documentation
```

## 🧪 Testing

### Manual Testing
1. **Start Dashboard:** Follow installation steps above
2. **Test Input Methods:** Try JSON, CSV, and Markdown inputs
3. **Validate Constraints:** Test ROE range limits and investor return
4. **Check Results:** Verify calculation accuracy and display

### Test Data Examples
- **OCBC Bank:** High equity, moderate ROE
- **SATS Limited:** Lower equity, lower ROE
- **Custom Data:** Use provided templates

## 🔄 Updates and Maintenance

### Recent Updates
- ✅ **Project Restructuring:** Cleaned up project structure and removed debug scripts
- ✅ **File Organization:** Moved all Python files to main directory for better maintainability
- ✅ **Path Updates:** Updated all file paths to use relative references
- ✅ **Import Optimization:** Streamlined import statements and dependencies
- ✅ **Investor Return Range:** Expanded from 10%+ to 8%-14%
- ✅ **ROE Constraints:** Added 5%-60% range with auto-clamping
- ✅ **User Alerts:** ROE range warnings when values are clamped
- ✅ **Dropdown Interface:** Investor return selection via dropdown
- ✅ **Enhanced Validation:** Improved error messages and constraints
- ✅ **Debug Positioning:** Moved debug tools to bottom of dashboard

### Future Enhancements
- [ ] Additional financial metrics
- [ ] Export functionality (PDF, Excel)
- [ ] Historical data tracking
- [ ] Advanced visualization charts

## 📞 Support

### Getting Help
1. **Check Documentation:** Review this README thoroughly
2. **Test with Examples:** Use provided template data
3. **Review Error Messages:** Dashboard provides specific guidance
4. **Debug Tools:** Use test button for troubleshooting

### Common Questions
- **Q:** Why does ROE get clamped to 5% or 60%?
- **A:** This ensures calculations use valid reference table ranges
- **Q:** Can I use decimal percentages for investor return?
- **A:** No, only whole numbers 8-14 are supported
- **Q:** What if my company has negative equity?
- **A:** All financial values must be positive

## 📄 License

This project is for educational and financial analysis purposes. Please ensure compliance with relevant financial regulations and data privacy requirements.

---

**Last Updated:** December 2024  
**Version:** 3.0  
**Status:** Production Ready ✅  
**Project Structure:** Clean & Organized ✅