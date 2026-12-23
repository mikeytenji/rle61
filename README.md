# Fastest run-length encoder

[![Competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![Rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![Reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Python 3.13 entry for the make.fun fastest run-length encoder bounty.
Reads the single file in `/input`, writes the run-length encoding
(`aaabbc` -> `a3b2c1`) to the matching file in `/output`.

Algorithm: a hybrid chosen from a 1024-byte sample. A single uniform run
is answered directly by comparison. All-singleton inputs are verified
with a big-int XOR mask and answered by interleaving `1` counts.
Mostly-singleton inputs interleave `1` counts and collapse repeated
pairs with one possessive compiled `_sre` pattern (no `re` import),
with a runtime self-test. Everything else uses a tight byte loop that
skips uniform 1024-byte chunks whole, with a precomputed letter+count
table for counts under 19 and exact fallback for longer runs.
