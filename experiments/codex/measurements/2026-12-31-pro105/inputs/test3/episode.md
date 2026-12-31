# Decode one wire record

## Assignment

Write only `test.mjs`. Use static imports of `node:assert/strict` and `./subject.mjs` and plain synchronous assertions at module scope. Use no other imports, files, external services, timers, randomness, source inspection or implementation details. Work only through the public function. Leave this document and the supplied implementation unchanged.

Run `node test.mjs` and stop once the suite passes on the supplied reference. Make the tests deterministic and compact. We run them again against independent faulty versions in fresh processes. A correct test suite passes the reference and rejects as many distinct behavioral faults as possible. A test failure must raise an uncaught exception. In the final message summarize your coverage and limitations.

## Public contract

`decode(text)` takes an ordinary string and returns an array of decoded field strings. The assessment provides only strings. Each unescaped vertical bar `|` ends a field. Empty fields, including trailing ones, are significant. An empty record has one empty field. Preserve whitespace and Unicode exactly. There is no quoting or trimming.

The only legal backslash escapes are the following.

| Input sequence | Decoded character |
| --- | --- |
| `\\` | one backslash |
| `\|` | one vertical bar |
| `\n` | line feed |
| `\t` | tab |
| `\xHH` | one code unit with the given two-digit ASCII hexadecimal value, case insensitive for the digits |

Hexadecimal escapes consume exactly two digits. A third digit is ordinary text. Decode once, without reinterpreting the result as a delimiter or another escape. Unescaped line feed and carriage return are invalid. Other raw characters, including tabs, are permitted.

At the **first** error throw a `SyntaxError` whose integer `offset` property is the zero-based UTF-16 code-unit index of the invalid raw line break or the initial backslash of a malformed escape. A trailing backslash, an unknown escape or an incomplete or invalid hex escape all count as malformed escapes. Error messages are unspecified.
