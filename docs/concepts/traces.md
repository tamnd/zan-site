---
title: Lake traces and hashes
description: The 64-bit hashes that Lake uses to decide if a module is up to date, and how zan computes the same values.
status: library
---
Lake decides if a module is up to date with 64-bit hashes. It writes them into `.hash` and `.trace` files next to each build output. zan has a Rust port of these hashes in the `zan-hash` crate. It gives the same values as Lake, bit for bit.

No zan command uses the crate yet. It is the base for native trace checks, which are planned for zan 0.3. This page describes the hashes so that you can read Lake's files and check them.

## What Lake writes

After `lake build`, each module has an output file, a `.hash` file and a `.trace` file:

```console
$ cd .lake/build/lib/lean
$ ls Hello
Basic.ilean
Basic.ilean.hash
Basic.olean
Basic.olean.hash
Basic.trace
$ cat Hello/Basic.olean.hash
1e0c5d5743febf83
```

The `.trace` file is JSON. Its `outputs` field names each output by its hash:

```json title="Hello/Basic.trace (start)"
{"synthetic": false,
 "schemaVersion": "2025-09-10",
 "outputs":
 {"o": ["1e0c5d5743febf83.olean"],
  "m": false,
  "i": "d88ce434a973de39.ilean",
  "c": "b247fc0c92cee612.c"},
```

The text form of a hash is always 16 lowercase hex digits, with leading zeros.

## The base hash

The base hash is MurmurHash64A with the seed $s = 11$. All arithmetic is on 64-bit words, so each product is taken modulo $2^{64}$. The constants are

$$
M = \mathtt{0xc6a4a7935bd1e995}, \qquad R = 47.
$$

For input bytes of length $n$, the start value is

$$
h_0 = s \oplus (n \cdot M).
$$

The input is read in blocks of 8 bytes, each as a little-endian word $k$. Each block changes $h$ like this:

$$
\begin{gathered}
k \leftarrow \big((k \cdot M) \oplus ((k \cdot M) \gg R)\big) \cdot M, \\
h \leftarrow (h \oplus k) \cdot M.
\end{gathered}
$$

If $1$ to $7$ bytes $b_0, \dots, b_{t-1}$ are left, they go into $h$ and $h$ is multiplied once more:

$$
h \leftarrow \Big(h \oplus \bigoplus_{i=0}^{t-1} b_i \ll 8i\Big) \cdot M.
$$

At the end, the bits are mixed:

$$
\begin{gathered}
h \leftarrow h \oplus (h \gg R), \\
h \leftarrow h \cdot M, \\
h \leftarrow h \oplus (h \gg R).
\end{gathered}
$$

## Mixing two hashes

Lake joins two hashes with Lean's `mixHash`. For hashes $h$ and $k$:

$$
\begin{gathered}
k' = \big((k \cdot M) \oplus ((k \cdot M) \gg R)\big) \oplus M, \\
\operatorname{mix}(h, k) = (h \oplus k') \cdot M.
\end{gathered}
$$

The order is important: $\operatorname{mix}(h, k)$ and $\operatorname{mix}(k, h)$ are usually different.

## From files to trace hashes

The hash of a trace with no inputs is $\text{nil} = 1723$. A raw 64-bit value $x$ becomes a trace hash by one mix with nil:

$$
\operatorname{hash}(x) = \operatorname{mix}(1723, x).
$$

From this, Lake makes these hashes:

| Input | Hash |
|---|---|
| Binary file with the bytes $c$, such as an `.olean` | $\operatorname{mix}(1723, \operatorname{murmur}(c))$ |
| Text file, such as a `.lean` source | the same, after each CRLF in $c$ is changed to LF |
| String $u$ | $\operatorname{mix}(1723, \operatorname{murmur}(\operatorname{utf8}(u)))$ |
| List of input hashes $x_1, \dots, x_m$ | $\operatorname{mix}(\dots\operatorname{mix}(\operatorname{mix}(1723, x_1), x_2)\dots, x_m)$ |

Because of the CRLF rule, a source file gets the same hash on Windows and on Linux.

## Check a hash yourself

This short Python script computes the hash of a file in the same way:

```python title="lakehash.py"
import sys
M = 0xc6a4a7935bd1e995; R = 47; MASK = (1 << 64) - 1

def murmur(data, seed=11):
    h = seed ^ ((len(data) * M) & MASK)
    n = len(data) // 8 * 8
    for i in range(0, n, 8):
        k = int.from_bytes(data[i:i+8], "little")
        k = (k * M) & MASK; k ^= k >> R; k = (k * M) & MASK
        h ^= k; h = (h * M) & MASK
    tail = data[n:]
    if tail:
        for i, b in enumerate(tail): h ^= b << (8 * i)
        h = (h * M) & MASK
    h ^= h >> R; h = (h * M) & MASK; h ^= h >> R
    return h

def mix(h, k):
    k = (k * M) & MASK; k ^= k >> R; k ^= M
    return ((h ^ k) * M) & MASK

for f in sys.argv[1:]:
    data = open(f, "rb").read()
    if f.endswith(".lean"): data = data.replace(b"\r\n", b"\n")
    print(f"{mix(1723, murmur(data)):016x}  {f}")
```

Run it on the outputs from the example above. The values are the same as in the `.hash` files and in the trace:

```console
$ python3 lakehash.py Hello/Basic.olean Hello/Basic.ilean
1e0c5d5743febf83  Hello/Basic.olean
d88ce434a973de39  Hello/Basic.ilean
```

## In zan

The `zan-hash` crate has these functions. The tests in `crates/zan-hash/tests/lake_golden.rs` compare them with files that Lake wrote.

| Function | Value |
|---|---|
| `murmur64a(data, seed)` | the base hash |
| `mix(h, k)` | Lean's `mixHash` |
| `Hash::NIL` | 1723 |
| `Hash::of_bytes(c)` | hash of a binary file |
| `Hash::of_text(c)` | hash of a text file, with CRLF changed to LF |
| `Hash::of_str(u)` | hash of a string |
| `Hash::of_inputs(xs)` | fold of `mix` from `Hash::NIL` |
| `Hash::parse_hex(s)` | reads exactly 16 hex digits |
