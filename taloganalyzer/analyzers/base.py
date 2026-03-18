from typing import List, Dict, Any

class BaseAnalyzer:
    """Base class for all RAT-specific log analyzers."""
    
    def __init__(self, events: List[Dict[str, Any]], carrier: str = None, spec: str = None):
        self.events = events
        self.carrier = carrier
        self.spec = spec
        self.findings = []
        
    def analyze(self) -> List[Dict[str, Any]]:
        """
        Execute the analysis sequence and return findings.
        Must be implemented by subclasses.
        """
        raise NotImplementedError("Subclasses must implement the analyze method.")

    def add_finding(self, level: str, timestamp: str, title: str, description: str, ref: str = None):
        """Helper to append a structured finding to the results."""
        self.findings.append({
            "level": level,           # FAIL, WARN, INFO
            "timestamp": timestamp,
            "title": title,
            "description": description,
            "ref": ref                # e.g., 'TS 36.331'
        })
