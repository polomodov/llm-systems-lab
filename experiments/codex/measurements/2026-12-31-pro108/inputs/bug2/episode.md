# Repair layered settings

The profile exporter sometimes restores settings an operator removed or drops an intentional zero. Resolve the discrepancy across the existing three public APIs.

A settings list contains unique `[name, value]` pairs. Names are nonempty case-sensitive strings. Values are JSON scalars, including false, zero, empty strings and null. Each layer starts empty and has its own operation stream in chronological order.

- `["put", name, value]` sets a local override, even when the value is null.
- `["mask", name]` hides that setting in this layer. Keep a mask even if no local value preceded it.
- `["inherit", name]` cancels this layer's previous put or mask, exposing the parent's state.

`compact(ops)` returns the effective operations of one layer, with at most one put or mask per name and no inherit operations. A compiled layer is reusable with any parent. `apply(parent, compiled)` takes a settings list and a compiled layer and returns the effective settings list, omitting masked and absent keys. `publish(base, layers)` starts from a settings list and applies each raw layer in order from lowest to highest priority using both helpers. An inherit in a higher layer must respect a mask in its parent.

Sort every public result by name using ascending JavaScript string order. The name in a compiled operation is its second element. An empty list or stream is valid. All inputs have the described shapes. Never mutate input arrays or retain state between calls.

Edit only existing `src/*.mjs` files. Use synchronous Node.js 22+ built-ins without network or packages. Reproduce with `node check.mjs` and run it again after the fix. Summarize the cause and verification.
