# Repair a CSV export reader

A report changes when the same CSV data arrives in smaller chunks. Some selected cells also get lost in files with repeated headings. Repair the three public functions. Callers use them independently and together.

The input is a valid CSV document in arbitrary string chunks. Chunks may be empty. Ignore exactly one initial U+FEFF at the start of the entire document if present. All other occurrences are data. Outside quotes, comma separates fields and CRLF, lone CR or lone LF ends a record. Treat CRLF as one terminator even across chunks. Every terminator closes a record, including a blank one. Emit a final unterminated record if it contains any text. An empty document has no records.

An unquoted field has no double quotes, commas or line breaks. A quoted field starts and ends with a double quote and may contain commas and any line breaks. Inside a quoted field, a doubled double quote encodes one literal double quote. Field values may be empty. Preserve whitespace, embedded line endings and spelling exactly.

- `frame(chunks)` returns an array of raw record strings without their terminators. Preserve the field separators and quotes. Handle any split of the data.
- `fields(record)` decodes one raw record into an array of strings. A blank record represents one empty field.
- `project(chunks, selectors)` uses the first record as headings and returns one array for each subsequent record in input order. Each selector is a pair `[heading, occurrence]`. The occurrence counts matches of that exact heading from left to right, starting at zero. Preserve selector order and repetitions. Return null for an absent heading, occurrence or cell in a short record. Keep present empty cells as empty strings. Ignore cells beyond the headings. An empty input or a header alone yields an empty result. Use both helpers.

All arrays are ordinary JavaScript arrays. Occurrences are nonnegative safe integers. Keep synchronous named exports. Do not mutate inputs or retain state between calls. Edit only existing `src/*.mjs` files, using Node.js built-ins without packages or network. Reproduce the problem with `node check.mjs`, verify the repair and summarize the cause and verification.
