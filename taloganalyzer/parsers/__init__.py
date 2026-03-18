import os
from .qxdm import QXDMParser
from .text import TextLogParser

def parse_log(file_path: str):
    """
    Factory function to instantiate the correct parser based on file extension.
    """
    _, ext = os.path.splitext(file_path)
    ext = ext.lower()
    
    if ext in ['.dlf', '.hdf', '.isf']:
        parser = QXDMParser(file_path)
    elif ext in ['.txt', '.log']:
        parser = TextLogParser(file_path)
    else:
        raise ValueError(f"Unsupported log file format: {ext}")
        
    return parser.parse()
