"""
Export Manager
Handles exporting query results to different formats
"""

import json
import csv
import os
from typing import Dict, List, Any
from pathlib import Path
import pandas as pd

class ExportManager:
    """Manages exporting query results to different formats"""
    
    def __init__(self):
        self.supported_formats = ['csv', 'json', 'excel', 'html', 'xml']
    
    def export(self, results: List[Dict], format: str, output_path: str) -> None:
        """Export results to the specified format"""
        
        format = format.lower()
        
        if format not in self.supported_formats:
            raise ValueError(f"Unsupported format: {format}. Supported formats: {', '.join(self.supported_formats)}")
        
        # Create output directory if it doesn't exist
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if format == 'csv':
            self._export_csv(results, output_path)
        elif format == 'json':
            self._export_json(results, output_path)
        elif format == 'excel':
            self._export_excel(results, output_path)
        elif format == 'html':
            self._export_html(results, output_path)
        elif format == 'xml':
            self._export_xml(results, output_path)
    
    def _export_csv(self, results: List[Dict], output_path: str) -> None:
        """Export results to CSV format"""
        
        if not results:
            # Create empty CSV with headers
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['No data available'])
            return
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            fieldnames = results[0].keys()
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            writer.writeheader()
            for row in results:
                # Convert all values to strings for CSV compatibility
                row_str = {k: str(v) if v is not None else '' for k, v in row.items()}
                writer.writerow(row_str)
    
    def _export_json(self, results: List[Dict], output_path: str) -> None:
        """Export results to JSON format"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str, ensure_ascii=False)
    
    def _export_excel(self, results: List[Dict], output_path: str) -> None:
        """Export results to Excel format"""
        
        if not results:
            # Create empty DataFrame
            df = pd.DataFrame(columns=['No data available'])
        else:
            df = pd.DataFrame(results)
        
        # Convert datetime objects to strings for Excel compatibility
        for col in df.columns:
            if df[col].dtype == 'datetime64[ns]':
                df[col] = df[col].dt.strftime('%Y-%m-%d %H:%M:%S')
        
        df.to_excel(output_path, index=False, engine='openpyxl')
    
    def _export_html(self, results: List[Dict], output_path: str) -> None:
        """Export results to HTML format"""
        
        if not results:
            html_content = """
            <html>
            <head>
                <title>Query Results</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    table { border-collapse: collapse; width: 100%; }
                    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                    th { background-color: #f2f2f2; }
                    .no-data { color: #666; font-style: italic; }
                </style>
            </head>
            <body>
                <h1>Query Results</h1>
                <p class="no-data">No data available</p>
            </body>
            </html>
            """
        else:
            # Create HTML table
            html_content = """
            <html>
            <head>
                <title>Query Results</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    table { border-collapse: collapse; width: 100%; }
                    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                    th { background-color: #f2f2f2; }
                    tr:nth-child(even) { background-color: #f9f9f9; }
                    tr:hover { background-color: #f5f5f5; }
                </style>
            </head>
            <body>
                <h1>Query Results</h1>
                <p>Total rows: {}</p>
                <table>
                    <thead>
                        <tr>
            """.format(len(results))
            
            # Add headers
            for header in results[0].keys():
                html_content += f"<th>{header}</th>"
            
            html_content += """
                        </tr>
                    </thead>
                    <tbody>
            """
            
            # Add data rows
            for row in results:
                html_content += "<tr>"
                for value in row.values():
                    html_content += f"<td>{value}</td>"
                html_content += "</tr>"
            
            html_content += """
                    </tbody>
                </table>
            </body>
            </html>
            """
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def _export_xml(self, results: List[Dict], output_path: str) -> None:
        """Export results to XML format"""
        
        xml_content = '<?xml version="1.0" encoding="UTF-8"?>\n'
        xml_content += '<query_results>\n'
        
        if not results:
            xml_content += '  <no_data>No data available</no_data>\n'
        else:
            for i, row in enumerate(results):
                xml_content += f'  <row id="{i+1}">\n'
                for key, value in row.items():
                    # Clean key name for XML
                    clean_key = key.replace(' ', '_').replace('-', '_').lower()
                    xml_content += f'    <{clean_key}>{value}</{clean_key}>\n'
                xml_content += '  </row>\n'
        
        xml_content += '</query_results>'
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(xml_content)
    
    def get_export_preview(self, results: List[Dict], format: str, max_rows: int = 5) -> str:
        """Get a preview of the export format"""
        
        if not results:
            return "No data to export"
        
        # Take only first few rows for preview
        preview_results = results[:max_rows]
        
        if format.lower() == 'csv':
            return self._get_csv_preview(preview_results)
        elif format.lower() == 'json':
            return self._get_json_preview(preview_results)
        elif format.lower() == 'excel':
            return f"Excel file with {len(results)} rows and {len(results[0]) if results else 0} columns"
        elif format.lower() == 'html':
            return f"HTML table with {len(results)} rows and {len(results[0]) if results else 0} columns"
        elif format.lower() == 'xml':
            return f"XML file with {len(results)} rows"
        else:
            return f"Export format: {format}"
    
    def _get_csv_preview(self, results: List[Dict]) -> str:
        """Get CSV preview"""
        
        if not results:
            return "No data"
        
        output = []
        fieldnames = results[0].keys()
        
        # Add header
        output.append(','.join(fieldnames))
        
        # Add data rows
        for row in results:
            row_str = [str(row.get(field, '')) for field in fieldnames]
            output.append(','.join(row_str))
        
        return '\n'.join(output)
    
    def _get_json_preview(self, results: List[Dict]) -> str:
        """Get JSON preview"""
        
        return json.dumps(results, indent=2, default=str)[:500] + "..." if len(json.dumps(results)) > 500 else json.dumps(results, indent=2, default=str)
    
    def validate_output_path(self, output_path: str) -> bool:
        """Validate if the output path is writable"""
        
        try:
            output_dir = Path(output_path).parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Test write access
            test_file = output_dir / '.test_write'
            test_file.touch()
            test_file.unlink()
            
            return True
        except Exception:
            return False
    
    def get_file_size_estimate(self, results: List[Dict], format: str) -> str:
        """Estimate the file size for the export"""
        
        if not results:
            return "0 KB"
        
        # Rough estimation based on format
        base_size = len(str(results))  # Rough size in characters
        
        if format.lower() == 'csv':
            estimated_size = base_size * 0.8  # CSV is usually smaller
        elif format.lower() == 'json':
            estimated_size = base_size * 1.2  # JSON has more formatting
        elif format.lower() == 'excel':
            estimated_size = base_size * 2.0  # Excel has overhead
        elif format.lower() == 'html':
            estimated_size = base_size * 1.5  # HTML has markup
        elif format.lower() == 'xml':
            estimated_size = base_size * 1.8  # XML has markup
        else:
            estimated_size = base_size
        
        # Convert to KB
        size_kb = estimated_size / 1024
        
        if size_kb < 1024:
            return f"{size_kb:.1f} KB"
        else:
            return f"{size_kb/1024:.1f} MB" 