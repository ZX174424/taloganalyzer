import json
from typing import List, Dict, Any

class BaseReporter:
    """Base class for all test report generators."""
    
    def __init__(self, findings: List[Dict[str, Any]], output_path: str, events: List[Dict[str, Any]] = None):
        self.findings = findings
        self.output_path = output_path
        self.events = events or []  # Raw events needed for visual sequence reports
        
    def generate(self):
        """Generate the report file. Must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement the generate method.")

class JSONReporter(BaseReporter):
    """Generates a raw JSON data dump of the findings."""
    def generate(self):
        print(f"[JSONReporter] Writing findings to {self.output_path}")
        with open(self.output_path, 'w') as f:
            json.dump(self.findings, f, indent=4)

class HTMLReporter(BaseReporter):
    """Generates a basic HTML report of the findings and SIP visual flow."""
    def generate(self):
        print(f"[HTMLReporter] Generating HTML report at {self.output_path}")
        
        # Build Mermaid Sequence Diagram Syntax
        sip_events = [e for e in self.events if e.get("type", "").startswith("SIP_")]
        mermaid_script = ""
        
        if sip_events:
            mermaid_syntax = "sequenceDiagram\n"
            mermaid_syntax += "  participant UE\n"
            mermaid_syntax += "  participant NW as Network\n"
            
            for event in sip_events:
                direction = "UE->>NW:" if event.get("direction") == "UE_TO_NW" else "NW->>UE:"
                msg = event.get("type").replace("SIP_", "")
                mermaid_syntax += f"  {direction} {msg} ({event.get('timestamp')[11:23]})\n"

            mermaid_script = f"""
            <h2>SIP Call Flow Sequence</h2>
            <div class="mermaid">
            {mermaid_syntax}
            </div>
            <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
            <script>mermaid.initialize({{startOnLoad:true}});</script>
            """
        
        # Build HTML content
        html_content = "<html><head><style>body { font-family: sans-serif; padding: 20px; }</style></head><body>"
        html_content += "<h1>TALogAnalyzer Findings</h1><ul>"
        for f in self.findings:
            color = "red" if f['level'] == "FAIL" else "orange" if f['level'] == "WARN" else "blue"
            html_content += f"<li><b style='color:{color}'>[{f['level']}] {f['title']}</b> - {f['description']} (Ref: {f['ref']})</li>"
        html_content += "</ul>"
        
        html_content += mermaid_script
        html_content += "</body></html>"
        
        with open(self.output_path, 'w') as f:
            f.write(html_content)

class PDFReporter(BaseReporter):
    """Generates a PDF compliance report."""
    def generate(self):
        print(f"[PDFReporter] Generating PDF report at {self.output_path}")
        with open(self.output_path, 'w') as f:
            f.write("DUMMY PDF CONTENT\n" + str(self.findings))

class DOCXReporter(BaseReporter):
    """Generates a DOCX compliance report."""
    def generate(self):
        print(f"[DOCXReporter] Generating DOCX report at {self.output_path}")
        with open(self.output_path, 'w') as f:
            f.write("DUMMY DOCX CONTENT\n" + str(self.findings))
