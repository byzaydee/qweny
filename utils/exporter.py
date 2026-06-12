"""
Data Exporter for Local Business Scraper
Supports CSV, JSON, and Excel formats
"""

import json
import csv
from typing import List, Dict


class Exporter:
    """Export scraped data to various formats"""
    
    def __init__(self):
        self.supported_formats = ['csv', 'json', 'xlsx']
    
    def export(self, data: List[Dict], filename: str, format: str = 'csv') -> str:
        """
        Export data to file
        
        Args:
            data: List of dictionaries containing business data
            filename: Output filename (with or without extension)
            format: Output format ('csv', 'json', or 'xlsx')
            
        Returns:
            Full path to the exported file
        """
        if format not in self.supported_formats:
            raise ValueError(f"Unsupported format: {format}. Supported formats: {self.supported_formats}")
        
        # Add extension if not present
        if not filename.endswith(f'.{format}'):
            filename = f"{filename}.{format}"
        
        if format == 'csv':
            self._export_csv(data, filename)
        elif format == 'json':
            self._export_json(data, filename)
        elif format == 'xlsx':
            self._export_excel(data, filename)
        
        return filename
    
    def _export_csv(self, data: List[Dict], filename: str):
        """Export data to CSV format"""
        if not data:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                pass
            return
        
        # Get all unique keys from all records
        fieldnames = set()
        for record in data:
            fieldnames.update(record.keys())
        fieldnames = sorted(list(fieldnames))
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    
    def _export_json(self, data: List[Dict], filename: str):
        """Export data to JSON format"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _export_excel(self, data: List[Dict], filename: str):
        """Export data to Excel format"""
        try:
            import pandas as pd
            df = pd.DataFrame(data)
            df.to_excel(filename, index=False, engine='openpyxl')
        except ImportError:
            raise ImportError("pandas and openpyxl are required for Excel export. Install with: pip install pandas openpyxl")
    
    def export_multiple_formats(self, data: List[Dict], base_filename: str, formats: List[str] = None) -> List[str]:
        """
        Export data to multiple formats at once
        
        Args:
            data: List of dictionaries containing business data
            base_filename: Base filename (without extension)
            formats: List of formats to export to (default: all supported formats)
            
        Returns:
            List of full paths to exported files
        """
        if formats is None:
            formats = self.supported_formats
        
        exported_files = []
        for format in formats:
            try:
                filepath = self.export(data, base_filename, format)
                exported_files.append(filepath)
            except Exception as e:
                print(f"Error exporting to {format}: {str(e)}")
        
        return exported_files
