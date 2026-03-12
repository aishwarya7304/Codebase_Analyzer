import re
import hashlib
from .rules import COMMENT_RULES

def get_logic_hash(code_string, extension):
    # ONE-LINE COMMENT: Performs global block-comment stripping followed by per-line cleanup and whitespace normalization.
    rules = COMMENT_RULES.get(extension, [])
    
    # 1. Strip Multi-line Comments first (Global)
    # We identify these by the presence of multiline markers in the regex
    multiline_patterns = [p for p in rules if r'[\s\S]*?' in p]
    clean_text = code_string
    for p in multiline_patterns:
        clean_text = re.sub(p, '', clean_text)

    # 2. Process Line-by-Line
    single_line_patterns = [p for p in rules if p not in multiline_patterns]
    processed_lines = []
    
    for line in clean_text.splitlines():
        # Remove single-line comments
        for p in single_line_patterns:
            line = re.sub(p, '', line)
        
        # Strip all leading/trailing whitespace from the line
        cleaned_line = line.strip()
        
        # Only keep the line if it's not empty after cleaning
        if cleaned_line:
            processed_lines.append(cleaned_line)

    # 3. Flatten and Normalize Internal Whitespace
    # Join lines with a single space and collapse multiple internal spaces
    normalized = " ".join(processed_lines)
    normalized = re.sub(r'\s+', ' ', normalized)
    
    # 4. Generate stable SHA-256
    return hashlib.sha256(normalized.encode('utf-8')).hexdigest()