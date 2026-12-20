# Fastest run-length encoder

[![Competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![Rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![Reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/mikeytenji/rle61/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Python 3.13 entry for the make.fun fastest run-length encoder bounty.
Reads the single file in `/input`, writes the run-length encoding
(`aaabbc` -> `a3b2c1`) to the matching file in `/output`.

Algorithm: a hybrid chosen from a 2048-byte sample. A single uniform run
is answered directly. Mostly-singleton inputs are interleaved with `1`
counts and repeated pairs are collapsed by one compiled `_sre` pattern
(no `re` import), with a runtime self-test and a plain-loop fallback.
Run-heavy inputs use a tight byte loop with a precomputed
letter+count table for counts under 65.
