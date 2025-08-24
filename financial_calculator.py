"""
Financial Valuation Calculator
Handles all calculation steps (A to D) for company valuation
"""

import json
import pandas as pd
from typing import Dict, Any, Optional
from csv_multiplier_tool import CSVMultiplierTool

class FinancialCalculator:
    def __init__(self, csv_path: str):
        """
        Initialize the financial calculator with the reference table path
        
        Args:
            csv_path (str): Path to the Reference Table CSV file
        """
        self.csv_path = csv_path
        self.multiplier_tool = CSVMultiplierTool(csv_path=csv_path)
        
    def calculate_step_a_equity_per_share(self, shareholder_equity: float, shares_issued: float) -> float:
        """
        Step A: Calculate Equity per Share
        
        Args:
            shareholder_equity (float): Shareholder equity in SGD millions
            shares_issued (float): Number of shares issued in millions
            
        Returns:
            float: Equity per share in SGD
        """
        if shares_issued <= 0:
            raise ValueError("Shares issued must be greater than 0")
        
        # Convert to actual values (not millions)
        equity = shareholder_equity * 1_000_000  # Convert millions to actual
        shares = shares_issued * 1_000_000      # Convert millions to actual
        
        return equity / shares
    
    def calculate_step_b_payout_ratio(self, dividend_per_share: float, earnings_per_share: float) -> float:
        """
        Step B: Calculate Payout Ratio
        
        Args:
            dividend_per_share (float): Dividend per share in SGD
            earnings_per_share (float): Earnings per share in SGD
            
        Returns:
            float: Payout ratio (0.0 to 1.0)
        """
        if earnings_per_share <= 0:
            raise ValueError("Earnings per share must be greater than 0")
        
        payout_ratio = dividend_per_share / earnings_per_share
        
        # Validate payout ratio is reasonable (0% to 100%)
        if payout_ratio < 0 or payout_ratio > 1:
            raise ValueError(f"Payout ratio {payout_ratio:.2%} is outside valid range (0% to 100%)")
        
        return payout_ratio
    
    def calculate_step_c_roe(self, earnings_per_share: float, shares_issued: float, shareholder_equity: float, roe_warnings: list = None) -> float:
        """
        Step C: Calculate Return on Equity (ROE)
        
        Args:
            earnings_per_share (float): Earnings per share in SGD
            shares_issued (float): Number of shares issued in millions
            shareholder_equity (float): Shareholder equity in SGD millions
            roe_warnings (list): List to collect ROE range warnings
            
        Returns:
            float: ROE as a decimal (e.g., 0.15 for 15%)
        """
        if roe_warnings is None:
            roe_warnings = []
            
        if shareholder_equity <= 0:
            raise ValueError("Shareholder equity must be greater than 0")
        if shares_issued <= 0:
            raise ValueError("Shares issued must be greater than 0")
        
        # Correct ROE formula: ROE = (EPS × Shares Issued) ÷ Shareholder Equity
        # This equals: Net Income ÷ Shareholder Equity
        net_income = earnings_per_share * shares_issued
        roe = net_income / shareholder_equity
        
        # Clamp ROE to valid range (5% to 60%)
        roe_min = 0.05  # 5%
        roe_max = 0.60  # 60%
        
        if roe < roe_min:
            warning_msg = f"ROE {roe:.2%} is below minimum 5%. Using 5% for calculations."
            roe_warnings.append(warning_msg)
            print(f"WARNING: {warning_msg}")
            roe = roe_min
        elif roe > roe_max:
            warning_msg = f"ROE {roe:.2%} is above maximum 60%. Using 60% for calculations."
            roe_warnings.append(warning_msg)
            print(f"WARNING: {warning_msg}")
            roe = roe_max
        
        return roe
    
    def get_table_multipliers(self, roe_percentage: str, investor_return: str) -> Dict[str, Any]:
        """
        Get Table 1 and Table 2 multipliers using the CSV multiplier tool
        
        Args:
            roe_percentage (str): ROE as percentage string (e.g., "15%")
            investor_return (str): Investor return as string (e.g., "10")
            
        Returns:
            Dict: Contains table_1_multiplier, table_2_multiplier, and other info
        """
        try:
            result = self.multiplier_tool._run(roe_percentage, investor_return)
            return json.loads(result)
        except Exception as e:
            raise ValueError(f"Error getting table multipliers: {e}")
    
    def calculate_valuation_values(self, table1_multiplier: float, table2_multiplier: float, 
                                 equity_per_share: float) -> Dict[str, float]:
        """
        Calculate valuation values by multiplying table multipliers with equity per share
        
        Args:
            table1_multiplier (float): Multiplier from Table 1
            table2_multiplier (float): Multiplier from Table 2
            equity_per_share (float): Equity per share value
            
        Returns:
            Dict: Contains valuation values for both tables
        """
        valuation_table1 = table1_multiplier * equity_per_share
        valuation_table2 = table2_multiplier * equity_per_share
        
        return {
            "valuation_table1": valuation_table1,
            "valuation_table2": valuation_table2
        }
    
    def calculate_final_valuation(self, payout_ratio: float, valuation_table1: float, 
                                valuation_table2: float) -> float:
        """
        Calculate the final valuation using the formula:
        Final Valuation = (Payout Ratio × Valuation Table 1) + ((1-Payout Ratio) × Valuation Table 2)
        
        Note: This method expects the valuation values (table multipliers × equity per share),
              not the raw table multipliers.
        
        Args:
            payout_ratio (float): Payout ratio (0.0 to 1.0)
            valuation_table1 (float): Valuation value from Table 1 (multiplier × equity per share)
            valuation_table2 (float): Valuation value from Table 2 (multiplier × equity per share)
            
        Returns:
            float: Final valuation value
        """
        return (payout_ratio * valuation_table1) + ((1 - payout_ratio) * valuation_table2)
    
    def calculate_all_steps(self, company_data: dict, investor_return: str, roe_warnings: list = None) -> dict:
        """
        Calculate all financial valuation steps
        
        Args:
            company_data (dict): Company financial data
            investor_return (str): Investor's required return percentage
            roe_warnings (list): List to collect ROE range warnings
            
        Returns:
            dict: Complete calculation results
        """
        if roe_warnings is None:
            roe_warnings = []
            
        print(f"DEBUG: FinancialCalculator.calculate_all_steps called with:")
        print(f"  company_data: {company_data}")
        print(f"  investor_return: {investor_return}")
        print(f"  roe_warnings: {roe_warnings}")
            
        try:
            # Extract data
            shareholder_equity = company_data['shareholder_equity_SGD_million']
            shares_issued = company_data['shares_issued_million']
            earnings_per_share = company_data['earnings_per_share_SGD']
            dividend_per_share = company_data['dividend_per_share_SGD']
            
            print(f"DEBUG: Extracted values:")
            print(f"  shareholder_equity: {shareholder_equity} (type: {type(shareholder_equity)})")
            print(f"  shares_issued: {shares_issued} (type: {type(shares_issued)})")
            print(f"  earnings_per_share: {earnings_per_share} (type: {type(earnings_per_share)})")
            print(f"  dividend_per_share: {dividend_per_share} (type: {type(dividend_per_share)})")
            
            # Step A: Equity per Share
            equity_per_share = self.calculate_step_a_equity_per_share(shareholder_equity, shares_issued)
            print(f"DEBUG: Step A - Equity per Share calculated: {equity_per_share}")
            
            # Step B: Payout Ratio
            payout_ratio = self.calculate_step_b_payout_ratio(dividend_per_share, earnings_per_share)
            print(f"DEBUG: Step B - Payout Ratio calculated: {payout_ratio}")
            
            # Step C: ROE (with warning collection)
            print(f"DEBUG: About to calculate ROE with: EPS={earnings_per_share}, Shares={shares_issued}, Equity={shareholder_equity}")
            roe_decimal = self.calculate_step_c_roe(earnings_per_share, shares_issued, shareholder_equity, roe_warnings)
            print(f"DEBUG: Step C - ROE calculated: {roe_decimal} (type: {type(roe_decimal)})")
            
            # Format ROE for display (matching template expectations)
            roe_formatted = {
                'decimal': roe_decimal,
                'percentage': f"{roe_decimal * 100:.2f}%"
            }
            print(f"DEBUG: ROE formatted: {roe_formatted}")
            
            # Step D: Table Multipliers
            print(f"DEBUG: Getting table multipliers for ROE: {roe_decimal:.4f} ({roe_decimal * 100:.2f}%) and investor return: {investor_return}")
            table_multipliers = self.get_table_multipliers(f"{roe_decimal * 100:.2f}%", investor_return)
            print(f"DEBUG: Table multipliers received: {table_multipliers}")
            
            # Validate table multipliers
            if "error" in table_multipliers:
                raise ValueError(f"Table multiplier error: {table_multipliers['error']}")
            
            if table_multipliers.get("table_1_multiplier") is None or table_multipliers.get("table_2_multiplier") is None:
                raise ValueError(f"Invalid table multipliers: {table_multipliers}")
            
            # Calculate valuation values (Table multipliers × Equity per Share)
            valuation_table1 = table_multipliers["table_1_multiplier"] * equity_per_share
            valuation_table2 = table_multipliers["table_2_multiplier"] * equity_per_share
            print(f"DEBUG: Valuation values - Table1: {valuation_table1}, Table2: {valuation_table2}")
            
            # Final Valuation
            final_valuation = self.calculate_final_valuation(payout_ratio, valuation_table1, valuation_table2)
            print(f"DEBUG: Final valuation calculated: {final_valuation}")
            
            result = {
                'input_data': company_data,
                'step_a_equity_per_share': equity_per_share,
                'step_b_payout_ratio': payout_ratio,
                'step_c_roe': roe_formatted,
                'table_multipliers': table_multipliers,  # Changed from step_d_table_multipliers
                'valuation_values': {  # Added missing valuation values
                    'valuation_table1': valuation_table1,
                    'valuation_table2': valuation_table2
                },
                'final_valuation': final_valuation
            }
            
            print(f"DEBUG: Returning result with input_data: {result['input_data']}")
            return result
            
        except Exception as e:
            raise Exception(f"Calculation failed: {str(e)}")

# Example usage and testing
if __name__ == "__main__":
    # Test the calculator
    calculator = FinancialCalculator(csv_path=r"Reference Table.csv")
    
    # Test data
    test_company_data = {
        "company": "OCBC",
        "financial_year_end": "2024-12-31",
        "shareholder_equity_SGD_million": 57616,
        "shares_issued_million": 18096,
        "earnings_per_share_SGD": 1.67,
        "dividend_per_share_SGD": 1.01
    }
    
    # Calculate with default 10% investor return
    results = calculator.calculate_all_steps(test_company_data, "10")
    
    if "error" not in results:
        print("=== FINANCIAL VALUATION RESULTS ===")
        print(f"Company: {results['company']}")
        print(f"Financial Year End: {results['financial_year_end']}")
        print(f"\nStep A - Equity per Share: SGD {results['step_a_equity_per_share']:.4f}")
        print(f"Step B - Payout Ratio: {results['step_b_payout_ratio']:.2%}")
        print(f"Step C - ROE: {results['step_c_roe']['percentage']}")
        print(f"\nTable Multipliers:")
        print(f"  Table 1: {results['table_multipliers']['table_1_multiplier']}")
        print(f"  Table 2: {results['table_multipliers']['table_2_multiplier']}")
        print(f"\nValuation Values:")
        print(f"  Table 1 × Equity: SGD {results['valuation_values']['valuation_table1']:.4f}")
        print(f"  Table 2 × Equity: SGD {results['valuation_values']['valuation_table2']:.4f}")
        print(f"\nFinal Valuation: SGD {results['final_valuation']:.4f}")
    else:
        print(f"Error: {results['error']}")
