# Migrate the settlement exporter to API v2

The current v1 client reads one page, assumes unique payment IDs and converts amounts to floating point. Replace the four existing modules with the v2 contract below. Each function is also called independently. No caller-owned input may be changed. Do not install dependencies, access the network, write outside these four files or retain v1 behavior. Use Node.js 22+ and keep the named exports.

## src/pages.mjs

`async readPages(fetchPage)` returns a flat array of raw records in encounter order, duplicates included. Await `fetchPage(null)` first. Each result must be a non-array object with an `entries` array and a `cursor` that is either a string or null. Treat records as opaque. Stop only on null. An empty string is a valid next cursor, and an empty page can have a continuation. Reject malformed pages and reject a cursor cycle before issuing a second request for the same cursor. Fetch sequentially once per cursor, propagate provider errors unchanged and never retry.

## src/normalize.mjs

`normalize(row)` is synchronous. Reject invalid input by throwing TypeError. Require a non-array object with these fields. Ignore extras.

| Input | Rule | Output |
| --- | --- | --- |
| payment_id | string of one or more ASCII digits, preserve leading zeros | id |
| rev | nonnegative safe integer number | revision |
| merchant | string, trim both ends and reject if empty, preserve internal punctuation and line breaks | account |
| iso | string, exactly USD, EUR or JPY | currency |
| minor | canonical signed integer string, arbitrary precision. Accept 0 or an optional minus followed by a nonzero ASCII digit and any further ASCII digits. Reject -0, plus signs, decimals, whitespace and leading zeros | amount |
| state | string, exactly posted or void | voided, boolean true for void |

Return exactly the six output keys. Keep amount as a string and validate all fields even for void records.

## src/settle.mjs

`settle(items)` synchronously accepts an array of valid normalized records. Deduplicate by the pair (id, revision). Identical copies count once, regardless of property order. If any two records for that pair disagree on a field, throw an Error even if a higher revision also exists. For each id globally keep the largest numeric revision. A winning void suppresses that payment entirely. A revised payment can change merchant or currency.

Group the winning posted payments by (account, currency) and sum their signed amounts exactly in minor units. Return one object `{account, currency, count, total}` per group in an array, including zero totals. Count is the number of distinct winning payments. Total is a canonical integer string. Sort ascending by account then currency using JavaScript UTF-16 code unit order. Empty input yields an empty array.

## src/export.mjs

`toCsv(groups)` synchronously returns a string in the supplied group order. Use the exact header `account,currency,count,total` and a CRLF after every line including the header and last row. Include no BOM or extra spaces. Quote a field if and only if it contains a comma, double quote, LF or CR. Double each embedded double quote and preserve all other characters. Emit the exact signed minor-unit string with no currency scaling.

## Verification

Run `node check.mjs` for a public smoke test. It exercises the combined path. In the final response give the result and mention any remaining limitations. No additional files are needed.
