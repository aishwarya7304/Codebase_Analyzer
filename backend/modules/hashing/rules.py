COMMENT_RULES = {
    ".py": [
        r'#.*',                         # Single line
        r'\"\"\"[\s\S]*?\"\"\"',        # Triple-double quotes
        r"\'\'\'[\s\S]*?\'\'\'"         # Triple-single quotes
    ],
    ".js": [
        r'//.*',                        # Single line
        r'/\*[\s\S]*?\*/'               # Block comments
    ],
    ".ts": [
        r'//.*',
        r'/\*[\s\S]*?\*/'
    ]
}
COMMENT_RULES[".tsx"] = COMMENT_RULES[".js"]
COMMENT_RULES[".jsx"] = COMMENT_RULES[".js"]