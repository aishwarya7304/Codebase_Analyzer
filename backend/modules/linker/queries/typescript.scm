; ONE-LINE COMMENT: Captures ES6 import sources and CommonJS require strings.

; Named Imports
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

; Default Import
(import_statement
  (import_clause
    (identifier) @symbol
  )
  source: (string (string_fragment) @module)
)

; Namespace Import
(import_statement
  (import_clause
    (namespace_import
      (identifier) @symbol
    )
  )
  source: (string (string_fragment) @module)
)

; Side-effect
(import_statement
  source: (string (string_fragment) @module)
)

; CommonJS Require
(call_expression
  function: (identifier) @func_name (#eq? @func_name "require")
  arguments: (arguments (string (string_fragment) @module))
)