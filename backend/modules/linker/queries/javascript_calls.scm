; ONE-LINE COMMENT: Identifies standard function calls and member expression calls in JS/TS.
(call_expression
  function: [
    (identifier) @call_name
    (member_expression property: (property_identifier) @call_name)
  ]) @call_node

; Capture JSX Component Usage
(jsx_opening_element
  name: (identifier) @call_name) @call_node

(jsx_self_closing_element
  name: (identifier) @call_name) @call_node