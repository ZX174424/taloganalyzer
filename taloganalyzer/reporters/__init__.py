from .base import JSONReporter, HTMLReporter, PDFReporter, DOCXReporter
from typing import List, Dict, Any

def generate_report(findings: List[Dict[str, Any]], format_type: str, output_path: str, events: List[Dict[str, Any]] = None):
    """Factory function to route findings to the correct report generator."""
    if not findings:
        print("[Reporter] No findings to report.")
        return
        
    format_type = format_type.lower() if format_type else "json"
    
    if format_type == "json":
        reporter = JSONReporter(findings, output_path, events)
    elif format_type == "html":
        reporter = HTMLReporter(findings, output_path, events)
    elif format_type == "pdf":
        reporter = PDFReporter(findings, output_path, events)
    elif format_type == "docx":
        reporter = DOCXReporter(findings, output_path, events)
    else:
        raise ValueError(f"Unsupported report format: {format_type}")
        
    reporter.generate()
