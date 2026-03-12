; ONE-LINE COMMENT: Captures TS-specific structures like interfaces and enums alongside standard function and class definitions.

; Classes (TS uses type_identifier for class names)
(class_declaration 
  name: (type_identifier) @entity_name) @entity_node

; Functions
(function_declaration 
  name: (identifier) @entity_name) @entity_node

; Interfaces
(interface_declaration
  name: (type_identifier) @entity_name) @entity_node

; Type Aliases
(type_alias_declaration
  name: (type_identifier) @entity_name) @entity_node

; Enums
(enum_declaration
  name: (identifier) @entity_name) @entity_node

; Arrow functions assigned to constants
(variable_declarator
  name: (identifier) @entity_name
  value: (arrow_function)) @entity_node