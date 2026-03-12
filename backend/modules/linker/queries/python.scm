; ONE-LINE COMMENT: Captures module names and specific symbols for granular linking using distinct tags.

; import os
(import_statement (dotted_name) @module)

; from .utils import calculate
; Capture module only (for file linking)
(import_from_statement 
    module_name: [(dotted_name) (relative_import)] @module)

; Capture module AND symbol (for entity linking)
(import_from_statement 
    module_name: [(dotted_name) (relative_import)] @module
    (dotted_name) @symbol)

; Capture aliased imports
(import_from_statement 
    module_name: [(dotted_name) (relative_import)] @module
    (aliased_import 
        name: (dotted_name) @symbol)
)