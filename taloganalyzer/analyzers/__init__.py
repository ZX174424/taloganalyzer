from .lte import LTEAnalyzer

def analyze_events(events: list, carrier: str = None, rat: str = None, spec: str = None):
    """Factory function to route events to the correct RAT analyzer."""
    if not events:
        return []
        
    rat = rat.lower() if rat else "lte" # Default to LTE if unspecified
    
    if rat == "lte":
        analyzer = LTEAnalyzer(events, carrier, spec)
    elif rat == "ims":
        from .sip import SIPAnalyzer
        analyzer = SIPAnalyzer(events, carrier, spec)
    else:
        # Extend with NR/NSA later
        print(f"[{rat.upper()}] Analyzer not yet fully implemented. Falling back to LTE.")
        analyzer = LTEAnalyzer(events, carrier, spec)
        
    return analyzer.analyze()
