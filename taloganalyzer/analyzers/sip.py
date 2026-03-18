from .base import BaseAnalyzer
from typing import List, Dict, Any

class SIPAnalyzer(BaseAnalyzer):
    """Analyzer for IMS SIP call flows."""
    
    def analyze(self) -> List[Dict[str, Any]]:
        self.findings = []
        sip_events = [e for e in self.events if e.get("type", "").startswith("SIP_")]
        
        if not sip_events:
             self.add_finding(
                level="INFO",
                timestamp="N/A",
                title="SIP Baseline Analysis",
                description="Parsed logs but no SIP traffic detected.",
                ref="N/A"
            )
             return self.findings

        # Basic flow validation
        invite_seen = False
        ringing_seen = False
        
        for event in sip_events:
            msg_type = event.get("type")
            
            if msg_type == "SIP_INVITE":
                invite_seen = True
            elif msg_type == "SIP_180_RINGING":
                ringing_seen = True
            elif msg_type == "SIP_200_OK" and "INVITE" in event.get("payload", ""):
                if invite_seen and not ringing_seen:
                    self.add_finding(
                        level="WARN",
                        timestamp=event.get("timestamp"),
                        title="Missing SIP 180 Ringing",
                        description="Received 200 OK for INVITE but no 180 Ringing was seen before it.",
                        ref="TS 24.229 Section 5.1.2"
                    )
            elif msg_type in ["SIP_403_FORBIDDEN", "SIP_486_BUSY_HERE", "SIP_500_SERVER_INTERNAL_ERROR", "SIP_503_SERVICE_UNAVAILABLE"]:
                 self.add_finding(
                        level="FAIL",
                        timestamp=event.get("timestamp"),
                        title="SIP Call Failure Response",
                        description=f"Received abnormal SIP termination code: {msg_type}",
                        ref="TS 24.229 Section 5.1"
                    )

        # Generate a general success finding if no issues generated yet
        if not self.findings:
            self.add_finding(
                level="INFO",
                timestamp=sip_events[-1].get("timestamp"),
                title="SIP Flow Validation Passed",
                description=f"Successfully analyzed {len(sip_events)} SIP messages with no standard violations.",
                ref="TS 24.229"
            )

        return self.findings
