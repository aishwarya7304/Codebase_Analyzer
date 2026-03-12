; ONE-LINE COMMENT: Captures both direct function calls and object method calls (attributes).
(call
  function: [
    (identifier) @call_name
    (attribute) @call_name
  ]) @call_node

; Capture Assignments for Type Inference
(assignment
  left: [
    (identifier) @var_name
    (attribute) @var_name
  ]
  right: (call function: (identifier) @type_name)
) @assignment_node