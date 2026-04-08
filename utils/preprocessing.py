import re

def clean_text(text):
    """
    Perform basic text cleaning:
    - Remove multiple spaces
    - Trim whitespace
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text
