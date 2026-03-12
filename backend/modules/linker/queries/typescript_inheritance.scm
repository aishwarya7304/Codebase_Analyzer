; ONE-LINE COMMENT: Captures class inheritance for TypeScript.
(class_declaration
  name: (type_identifier) @child
  (class_heritage
    (extends_clause
      (identifier) @parent
    )
  )
)

; Handle member expression (e.g. extends Foo.Bar)
(class_declaration
  name: (type_identifier) @child
  (class_heritage
    (extends_clause
      (member_expression) @parent
    )
  )
)
