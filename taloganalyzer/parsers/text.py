import re

class TextLogParser:
    """Parser for exported QCAT plain text logs (.txt)."""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        
    def parse(self):
        """Parse the text log file and yield SIP log events."""
        print(f"[TextLogParser] Parsing QCAT exported text log file: {self.file_path}")
        events = []
        
        try:
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                current_time = None
                capturing_sip = False
                payload_buffer = []
                direction = None
                
                for line in f:
                    line = line.strip()
                    if not line:
                        if capturing_sip and payload_buffer:
                            # We finished capturing a SIP block, process it
                            self._process_sip_block(events, current_time, direction, "\\n".join(payload_buffer))
                            capturing_sip = False
                            payload_buffer = []
                        continue
                        
                    # Check for a new message header
                    header_match = re.match(r'^(\d{4}\s+[A-Za-z]{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2}\.\d{3})\s+\[.*?\]\s+.*?(IMS SIP Message|IMS Registration)', line)
                    if header_match:
                        # Process previous block if any
                        if capturing_sip and payload_buffer:
                            self._process_sip_block(events, current_time, direction, "\\n".join(payload_buffer))
                            payload_buffer = []
                            
                        # Start capturing new block
                        if "IMS SIP Message" in line:
                            current_time = header_match.group(1).strip()
                            capturing_sip = True
                            direction = None
                        else:
                            capturing_sip = False
                        continue
                        
                    if capturing_sip:
                        if line.startswith("Direction ="):
                            direction = "UE_TO_NW" if "UE_TO_NETWORK" in line else "NW_TO_UE"
                        elif line.startswith("Sip Message ="):
                            payload_buffer.append(line.split("=", 1)[1].strip())
                        elif payload_buffer:
                            # It's part of the SIP payload ongoing
                            payload_buffer.append(line)
                            
                # Catch the last block if EOF reached during capture
                if capturing_sip and payload_buffer:
                    self._process_sip_block(events, current_time, direction, "\\n".join(payload_buffer))

        except Exception as e:
             print(f"[TextLogParser] Error parsing file: {e}")
             
        return events
        
    def _process_sip_block(self, events, timestamp, direction, payload):
        """Helper to classify and store a captured SIP block."""
        event_type = "SIP_UNKNOWN"
        first_line = payload.split('\\n')[0].upper()
        
        if "INVITE" in first_line: event_type = "SIP_INVITE"
        elif "REGISTER" in first_line: event_type = "SIP_REGISTER"
        elif "SUBSCRIBE" in first_line: event_type = "SIP_SUBSCRIBE"
        elif "NOTIFY" in first_line: event_type = "SIP_NOTIFY"
        elif "100" in first_line: event_type = "SIP_100_TRYING"
        elif "180" in first_line: event_type = "SIP_180_RINGING"
        elif "183" in first_line: event_type = "SIP_183_SESSION_PROGRESS"
        elif "200" in first_line: event_type = "SIP_200_OK"
        elif "401" in first_line: event_type = "SIP_401_UNAUTHORIZED"
        elif "403" in first_line: event_type = "SIP_403_FORBIDDEN"
        elif "486" in first_line: event_type = "SIP_486_BUSY_HERE"
        elif "500" in first_line: event_type = "SIP_500_SERVER_INTERNAL_ERROR"
        elif "503" in first_line: event_type = "SIP_503_SERVICE_UNAVAILABLE"
        elif "603" in first_line: event_type = "SIP_603_DECLINE"
        elif "ACK" in first_line: event_type = "SIP_ACK"
        elif "BYE" in first_line: event_type = "SIP_BYE"
        elif "CANCEL" in first_line: event_type = "SIP_CANCEL"
        elif "OPTIONS" in first_line: event_type = "SIP_OPTIONS"
        elif "PRACK" in first_line: event_type = "SIP_PRACK"
        elif "UPDATE" in first_line: event_type = "SIP_UPDATE"
        
        events.append({
            "timestamp": timestamp,
            "type": event_type,
            "direction": direction,
            "payload": payload
        })
