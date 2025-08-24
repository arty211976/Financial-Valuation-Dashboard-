"""
Custom CSV Multiplier Extraction Tool for CrewAI
This tool directly extracts multiplier values from the Reference Table CSV
"""

import pandas as pd
import json
from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool

class CSVMultiplierToolSchema(BaseModel):
    """Input schema for CSVMultiplierTool."""
    roe_percentage: str = Field(..., description="ROE percentage (e.g., '48%')")
    investor_return: str = Field(..., description="Investor return percentage (e.g., '10')")

class CSVMultiplierTool(BaseTool):
    name: str = "CSV Multiplier Extractor"
    description: str = "Extracts multiplier values from a CSV file based on ROE and investor return. Use this to get the multiplier values from the reference tables."
    csv_path: str

    def _run(self, roe_percentage: str, investor_return: str) -> str:
        """
        Extract multiplier values from CSV.
        
        Args:
            roe_percentage (str): The ROE (Return on Equity) percentage to look up. Example: "48%"
            investor_return (str): The investor's required return percentage. Example: "10"
        """
        try:
            # Validate inputs
            if not roe_percentage or not investor_return:
                return json.dumps({"error": "Both roe_percentage and investor_return are required"})
            
            # Clean and validate ROE percentage
            roe_percentage = str(roe_percentage).strip()
            if not roe_percentage.endswith('%'):
                return json.dumps({"error": "ROE percentage must end with '%' (e.g., '15%')"})
            
            # Clean and validate investor return
            investor_return = str(investor_return).strip()
            if not investor_return.isdigit():
                return json.dumps({"error": "Investor return must be a number (e.g., '10')"})
            
            # Read the CSV file
            df = pd.read_csv(self.csv_path, header=None)
            
            # Find the header row that contains the investor return rates
            header_row_index = None
            for i, row in df.iterrows():
                if "ROE" in str(row.iloc[0]):
                    header_row_index = i
                    break
            
            if header_row_index is None:
                return json.dumps({"error": "Could not find the header row with investor returns."})

            # Extract headers for both tables
            headers = df.iloc[header_row_index].values
            
            # Find the separator column (empty column between Table 1 and Table 2)
            separator_col = None
            for i, val in enumerate(headers):
                if pd.isna(val) or str(val).strip() == '':
                    separator_col = i
                    break
            
            if separator_col is None:
                return json.dumps({"error": "Could not find separator between Table 1 and Table 2."})

            # Extract Table 1 (left side)
            table1_headers = headers[1:separator_col]  # Skip first column (ROE)
            table1_data = df.iloc[header_row_index+1:, 0:separator_col].copy()
            table1_data.columns = ["ROE"] + list(table1_headers)
            
            # Extract Table 2 (right side)
            table2_headers = headers[separator_col+2:]  # Skip separator and ROE column
            table2_data = df.iloc[header_row_index+1:, separator_col+1:].copy()
            table2_data.columns = ["ROE"] + list(table2_headers)

            # Clean and convert ROE columns to numeric
            roe_value = float(roe_percentage.strip('%')) / 100
            
            # Clean Table 1
            table1_data["ROE"] = table1_data["ROE"].astype(str).str.strip('%').astype(float) / 100
            for col in table1_data.columns[1:]:
                table1_data[col] = pd.to_numeric(table1_data[col], errors='coerce')
            
            # Clean Table 2
            table2_data["ROE"] = table2_data["ROE"].astype(str).str.strip('%').astype(float) / 100
            for col in table2_data.columns[1:]:
                table2_data[col] = pd.to_numeric(table2_data[col], errors='coerce')

            # Function to find the closest ROE and get the multiplier
            def find_closest_roe_and_get_multiplier(table_df, target_roe, investor_return_str):
                # Find the closest ROE
                roe_diff = abs(table_df['ROE'] - target_roe)
                closest_idx = roe_diff.idxmin()
                closest_row = table_df.loc[closest_idx]
                
                # Get the multiplier for the specified investor return
                investor_col = f"{investor_return_str}%"
                if investor_col not in closest_row.index:
                    return None, None
                
                multiplier = closest_row[investor_col]
                actual_roe = closest_row['ROE']
                return multiplier, actual_roe

            # Function to interpolate multiplier values
            def interpolate_multiplier(table_df, target_roe, investor_return_str):
                # Sort the dataframe by ROE
                sorted_df = table_df.sort_values('ROE')
                
                # Find the two closest ROE values
                lower_roe = None
                upper_roe = None
                lower_multiplier = None
                upper_multiplier = None
                
                for idx, row in sorted_df.iterrows():
                    if row['ROE'] <= target_roe:
                        lower_roe = row['ROE']
                        investor_col = f"{investor_return_str}%"
                        if investor_col in row.index:
                            lower_multiplier = row[investor_col]
                    else:
                        upper_roe = row['ROE']
                        investor_col = f"{investor_return_str}%"
                        if investor_col in row.index:
                            upper_multiplier = row[investor_col]
                        break
                
                # If we have both lower and upper values, interpolate
                if lower_roe is not None and upper_roe is not None and lower_multiplier is not None and upper_multiplier is not None:
                    # Linear interpolation
                    interpolation_factor = (target_roe - lower_roe) / (upper_roe - lower_roe)
                    interpolated_multiplier = lower_multiplier + interpolation_factor * (upper_multiplier - lower_multiplier)
                    return interpolated_multiplier, target_roe
                elif lower_roe is not None and lower_multiplier is not None:
                    # Use the closest available value
                    return lower_multiplier, lower_roe
                elif upper_roe is not None and upper_multiplier is not None:
                    # Use the closest available value
                    return upper_multiplier, upper_roe
                else:
                    return None, None

            # Find multipliers from both tables using interpolation
            multiplier1, actual_roe1 = interpolate_multiplier(table1_data, roe_value, investor_return)
            multiplier2, actual_roe2 = interpolate_multiplier(table2_data, roe_value, investor_return)

            # Use the target ROE if interpolation was successful, otherwise use closest match
            roe_used = roe_value if actual_roe1 == roe_value else actual_roe1
            closest_roe_used = f"{roe_used*100:.2f}%" if roe_used is not None else "N/A"

            result = {
                "table_1_multiplier": float(multiplier1) if multiplier1 is not None else None,
                "table_2_multiplier": float(multiplier2) if multiplier2 is not None else None,
                "closest_roe_used": closest_roe_used,
                "investor_return": f"{investor_return}%",
                "interpolation_used": bool(actual_roe1 == roe_value)
            }
            
            # Ensure all values are JSON serializable
            for key, value in result.items():
                if value is None:
                    result[key] = None
                elif isinstance(value, (int, float, str, bool)):
                    result[key] = value
                else:
                    result[key] = str(value)
            
            return json.dumps(result)

        except Exception as e:
            error_result = {
                "error": f"An error occurred: {str(e)}",
                "roe_percentage": roe_percentage,
                "investor_return": investor_return
            }
            try:
                return json.dumps(error_result)
            except Exception as json_error:
                # Fallback if JSON serialization fails
                return json.dumps({
                    "error": f"JSON serialization failed: {str(json_error)}",
                    "original_error": str(e)
                })

# Example usage for testing
if __name__ == '__main__':
    tool = CSVMultiplierTool(csv_path=r'Reference Table.csv')
    # Test Case 1
    output1 = tool._run(roe_percentage="15%", investor_return="10")
    print("Test Case 1 (ROE 15%, Return 10%):")
    print(output1)
    
    # Test Case 2
    output2 = tool._run(roe_percentage="22%", investor_return="12")
    print("\nTest Case 2 (ROE 22%, Return 12%):")
    print(output2) 