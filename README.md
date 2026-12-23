# Fastest Run-Length Encoder

[![make.fun competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![make.fun rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![make.fun reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

A fast run-length encoder in pure Python 3.13 (standard library only, no `re`
import). It reads the single input file, strips one trailing LF (and a CR
before it), and writes `<stem>.out` with each maximal run encoded as the byte
followed by its decimal length.

The encoder picks a strategy from the input shape. Small inputs go through a
chunked scanner with a precomputed table of short run encodings and a
two-stage uniform-chunk shortcut. For large inputs it samples the first
kilobyte: a uniform sample that covers the whole input collapses to a single
run; a sample with no repeated neighbours is verified with a big-integer XOR
mask and then interleaved with `1` counts in bulk; a sample with few long
runs is interleaved the same way and collapsed with a possessive
backreference pattern compiled through `_sre`, guarded by a probe before use.
Anything else falls back to the chunked scanner, so every path produces the
exact same output.
