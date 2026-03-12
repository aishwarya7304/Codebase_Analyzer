; ONE-LINE COMMENT: Patterns to capture ES6 imports and CommonJS require calls.

; Named Imports: import { A } from "mod"
(import_statement
  (import_clause
    (named_imports
      (import_specifier
        name: (identifier) @symbol
      )
    )
  )
  source: (string (string_fragment) @module)
)

; Default Import: import A from "mod"
(import_statement
  (import_clause
    (identifier) @default_import
  )
  source: (string (string_fragment) @module)
)

; Namespace Import: import * as A from "mod"
(import_statement
  (import_clause
    (namespace_import
      (identifier) @namespace_import
    )
  )
  source: (string (string_fragment) @module)
)

; Side-effect / Module-only: import "mod"
(import_statement
  source: (string (string_fragment) @module)
)

; CommonJS Require
(call_expression 
  function: (identifier) @func_name (#eq? @func_name "require")
  arguments: (arguments (string (string_fragment) @module))
)