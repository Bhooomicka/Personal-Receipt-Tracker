import re
from datetime import datetime
import pandas as pd

class ReceiptProcessor:
    def __init__(self):
        # Regex patterns for common receipt formats
        self.date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',  # 12/01/2026, 12-01-26
            r'\d{4}[/-]\d{1,2}[/-]\d{1,2}',    # 2026-01-12
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}' # Jan 12, 2026
        ]
        
        # Look for "Total" followed by number, potentially with currency symbol
        # Improved Regex to handle:
        # 1. Case insensitivity (will handle in logic)
        # 2. "RM" currency (Malaysian) or "$" or no symbol
        # 3. Flexible spacing
        self.total_patterns = [
            # "Total: 20.00", "Total Amount RM 20.00", "Grand Total: $20.00"
            r'(?i)(?:total|amount|payable|grand total|nett|net|balance|cash)[\s:a-z]*([0-9,]+\.[0-9]{2})',
            # "RM 20.00", "$ 20.00" (Currency Symbol First)
            r'(?i)(?:rm|usd|\$|€|£)\s*([0-9,]+\.[0-9]{2})'
        ]
        
        # Simple/Hackathon way: Dictionary of known vendors
        self.vendors = [
            "Starbucks", "Walmart", "Target", "Costco", "Amazon", 
            "Uber", "McDonald's", "Shell", "7-Eleven", "LIM SENG THO",
            "Tesco", "KFC", "Pizza Hut", "Dominos", "Subway",
            "Apple", "Google", "Best Buy", "Nike", "Adidas",
            "Aeon", "99 Speedmart", "Watson", "Guardian", "FamilyMart"
        ]

    def extract_vendor(self, text):
        # 1. Direct Keyword Search (Case Insensitive)
        full_text_lower = text.lower()
        for vendor in self.vendors:
            if vendor.lower() in full_text_lower:
                return vendor
        
        # 2. Heuristic: Usually the first line of text is the vendor
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        if lines:
            return lines[0] # Fallback to top line
            
        return "Unknown"

    def extract_date(self, text):
        for pattern in self.date_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0] # Return first found date
        return None

    def extract_total(self, text):
        potential_totals = []
        
        for pattern in self.total_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                # Clean the match: remove commas, keep dots
                clean_num_str = match.replace(',', '')
                try:
                    val = float(clean_num_str)
                    potential_totals.append(val)
                except ValueError:
                    continue
        
        if potential_totals:
            # Heuristic: The Total is usually the largest dollar amount on the receipt
            return max(potential_totals)
            
        return 0.0

    def process_receipt(self, text):
        data = {
            "date": self.extract_date(text),
            "total": self.extract_total(text),
            "vendor": self.extract_vendor(text),
            "raw_text": text
        }
        return data

    def to_dataframe(self, data_list):
        return pd.DataFrame(data_list)
