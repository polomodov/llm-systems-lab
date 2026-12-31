# Select records with a small filter language

Implement synchronous `select(source, rows)` in `src/select.mjs`. Return the zero-based indices of matching rows in input order. Parse the entire string even with no rows or unreachable branches. On a syntax error throw a `SyntaxError` with an integer `offset`. Do not use eval, Function or a package. Treat the input strictly as data.

## Grammar

```text
source    = term ("OR" term)*
term      = factor ("AND" factor)*
factor    = "NOT" factor | "(" source ")" | predicate
predicate = path (op literal | "IS" ["NOT"] ("NULL" | "MISSING")
                | ["NOT"] "IN" "(" literal ("," literal)* ")")
op        = "=" | "!=" | "<" | ">" | "<=" | ">="
path      = key ("." key)*
key       = identifier | quoted-key
literal   = integer | string | "TRUE" | "FALSE" | "NULL"
```

- Ignore space, tab, CR and LF between tokens. Keywords are ASCII case-insensitive and reserved. A bare identifier matches `[A-Za-z_][A-Za-z0-9_]*`. Keys are case-sensitive. Double quotes delimit a quoted key. Single quotes delimit a string. Both can be empty. Inside either, a doubled delimiter represents that delimiter. All other characters, including backslashes and line breaks, are literal.
- Integers match `-?(0|[1-9][0-9]*)`. Magnitudes fit the JS safe integer range. Use longest matches, including whole identifiers before keyword recognition. A leading zero followed by another digit creates two tokens. No comments or semicolons.
- The offset is the zero-based UTF-16 index of the first unexpected token, or source length at unexpected end. An illegal character's offset is its index. For an unterminated quoted token use the opening delimiter. Tests contain only one syntax error per invalid input.

## Evaluation

Each row is an ordinary JSON object containing nested objects and scalar strings, booleans, safe integers or null. Access own keys only. Treat an absent key or traversal past a scalar as missing. Preserve all rows.

- `IS NULL` is true only for explicit null. `IS MISSING` is true only for missing. The negated versions invert those boolean results, including when a path is missing.
- Comparing missing, null, objects or operands of different types yields unknown, even for `!=`. Equality and inequality on two scalars of the same non-null type compare values strictly. Ordering applies only to two numbers or two strings, using JavaScript ordering. Boolean ordering is unknown.
- `IN` joins equality tests with OR. `NOT IN` negates the complete membership result. NOT preserves unknown. False dominates AND, true dominates OR. Otherwise a combination containing unknown is unknown. Select only true.

Edit only `src/*.mjs`. Use Node 22+ built-ins without network. Run `node check.mjs` for examples, then explain your parser and how unknown propagates.
