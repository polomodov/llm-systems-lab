# Repair styled text selection

A paragraph containing a supplementary Unicode character can lose text or return half a surrogate pair when copied. Repair the existing exports and preserve the editor's selection coordinates. All three functions are public and tested separately.

A paragraph is an array of runs `[style, text]`. Styles are nonempty case-sensitive strings. Text can be empty and always consists of valid Unicode scalar values. A cursor is the number of **Unicode code points** before it in the concatenated text. A combining mark and a zero-width joiner each count separately. Preserve the original spelling and normalization. All indices are integers in range. All ranges include the start and exclude the end.

- `locate(runs, cursor)` returns `[runIndex, offsetWithinRun]`, using code points for both the input cursor and the local offset. On a boundary choose the next nonempty run with offset zero. At the end return `[runs.length, 0]`, including for an empty paragraph.
- `cut(text, from, to)` returns the selected substring in that same coordinate system.
- `excerpt(runs, from, to)` returns styled runs covering exactly the requested range. Omit empty fragments, merge adjacent fragments with the same style and return an empty array for an empty selection. Use the public locate and cut helpers.

Edit only the existing modules in `src/`. Keep synchronous exports and leave inputs unchanged. Use Node.js 22+ built-ins, with no packages or network. Reproduce the defect with `node check.mjs`, fix it and run the check again. Summarize your diagnosis and verification.
