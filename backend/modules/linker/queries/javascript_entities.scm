; ONE-LINE COMMENT: Captures various JS/TS declaration styles including classes, functions, and arrow functions.
(class_declaration 
  name: (identifier) @entity_name) @entity_node

(function_declaration 
  name: (identifier) @entity_name) @entity_node

; Capture arrow functions assigned to variables
(variable_declarator
  name: (identifier) @entity_name
  value: (arrow_function)) @entity_node

; Capture Default Exports (Named 'default' by engine)
(export_statement
  "default"
  (_) @default_export
)