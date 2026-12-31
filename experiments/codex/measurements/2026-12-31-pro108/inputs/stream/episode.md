# Upgrade the live caption pipeline to v2

A recorder sends arbitrarily chunked caption updates. Replace the v1 implementations in all supplied `src` modules. Only edit those files. Keep the existing named exports, one synchronous function per module, using Node.js 22+ without packages, network access or imports between stages. An external caller pipes each return value into the next function in numeric order. Each stage is also tested separately on valid outputs of the preceding stage.

Use ordinary arrays throughout except where a string is specified. Preserve inputs, keep no state between calls and preserve order unless specified. Empty input arrays are valid at every stage. All text is well-formed Unicode. Times in numeric tuples are integer milliseconds. Run `node check.mjs` for a small integration example. Report the result and any limitations briefly.

## 01-frame.mjs

`frame(chunks)` accepts an array of strings. Treat them as one stream. Remove one U+FEFF only at the very beginning. Split into lines at CRLF, lone CR or lone LF, even across chunk boundaries. Treat CRLF as one terminator. Emit the text before every terminator including empty lines. Emit any nonempty unterminated tail. A final terminator adds no extra empty tail. Preserve all other characters.

## 02-unpack.mjs

`unpack(lines)` parses each line as exactly three fields separated by unescaped vertical bars. The two-character sequences `\\`, `\|`, `\n` and `\t` decode to one backslash, a vertical bar, LF and tab respectively, with no second decoding pass. Ignore a whole line if its field count is wrong or an escape is unknown or unfinished. Return an array of triples `[stamp, speaker, text]` as strings. Empty fields are legal.

## 03-cues.mjs

`cues(triples)` accepts stamps matching exactly `M:SS.mmm` with one to six ASCII digits of minutes (leading zeros allowed), two digits of seconds from 00 to 59 and three digits of milliseconds. Do not trim stamps. Drop triples with invalid stamps. For both speaker and text, trim outer whitespace, collapse internal runs of JavaScript whitespace to one ASCII space and normalize to Unicode NFC. Preserve case and punctuation. Use `?` for an empty speaker, but retain empty text. Return tuples `[time, speaker, text]`.

## 04-compact.mjs

`compact(cues)` applies updates. For each exact (time, speaker) pair only the last input occurrence counts. An empty winning text removes the pair. Return surviving tuples sorted by increasing time and then by the original input position of the winning occurrence. Speaker names are opaque and case-sensitive.

## 05-overlap.mjs

`overlap(cues)` consumes the compacted tuples. For each cue, compare its space-separated words to the immediately preceding input cue for the same speaker, even across intervening speakers. If at most 1200 ms apart, remove the longest whole-word prefix matching a suffix of that previous cue. Compare words exactly, including case and punctuation. Always remember the unmodified input cue, even when it emits nothing. Omit empty results and join remaining words with single spaces. Return the same tuple shape.

## 06-group.mjs

`group(cues)` groups adjacent tuples into captions. Append a cue to the current caption only if the speaker matches, the gap from its last cue is at most 800 ms and the current caption text does not end in ASCII `.`, `!` or `?`. Otherwise start a new caption. Join texts with one space. Return tuples `[firstTime, lastTime, speaker, text]` for each group. A single cue has equal first and last times.

## 07-wrap.mjs

`wrap(groups)` replaces the final text in each tuple with an array of display lines. The width is 12 Unicode code points per line. Fit whole words greedily, separated by single spaces. If a word exceeds 12 code points, first close any current line, then emit full 12-code-point chunks from the word. A shorter remainder becomes the start of the current line and can share space with following words. Emit no empty lines or added trailing spaces. Keep both times and the speaker unchanged.

## 08-render.mjs

`render(captions)` returns a single string. For each caption, use a header `[HH:MM:SS.mmm - HH:MM:SS.mmm] speaker` containing the first time and the last time plus 1500 ms. Do not clip against the next caption. Pad hours to at least two digits without wrapping at 24, minutes and seconds to two digits and milliseconds to three. Follow the header with the display lines. Use LF between lines, one empty line between captions and a single final LF after the last display line. Preserve speaker and display text literally. For no captions return the empty string.
