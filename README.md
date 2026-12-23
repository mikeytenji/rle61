# Fastest Run-Length Encoder

[![make.fun competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![make.fun rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![make.fun reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

A run-length encoder for the make.fun hazel-marten-61 bounty. It reads the
single file in `/input` (lowercase letters, optionally ending in LF or
CRLF), replaces every maximal run of one letter with that letter followed
by the decimal run length — `aaabbc` becomes `a3b2c1` — and writes the
result to `/output/<stem>.out`.

The encoder is a hybrid dispatched by a cheap look at the first kilobyte
of large inputs, because the tests mix very different shapes. A uniform
input collapses to one letter plus its length. An input whose runs are
all singletons is verified with a single big-int XOR mask and emitted by
interleaving `1` bytes; when only a few short runs repeat, that
interleaved form is collapsed by a possessive backreference pattern
compiled directly through `_sre` with a hardcoded code list (no `re`
import), guarded by a probe and a fallback. Everything else goes through
a chunked scan: 1024-byte blocks that look uniform on their first 32
bytes are confirmed with C-speed `bytes.count` and skipped in O(1)
Python work, while mixed blocks are counted byte by byte. Finished runs
append prebuilt `letter + count` pieces for counts below 19 and format
longer counts directly, so digit-boundary runs (9/10, 99/100, 99999/
100000, and beyond) stay exact. Every path produces identical output;
the dispatch only decides how fast we get there.
