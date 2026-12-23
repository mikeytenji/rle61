"""Run-length encoder for the make.fun hazel-marten-61 bounty.

Input contract: /input holds exactly one file whose bytes are a string of
lowercase letters, optionally terminated by a single LF (or CRLF).  The
encoding replaces every maximal run of one letter with that letter followed
by the decimal length of the run, and the result is written to
/output/<stem>.out where <stem> is the input name without its extension.

The encoder is a hybrid chosen by a cheap look at the first kilobyte of
large inputs, because the hidden tests mix very different shapes:

* a uniform input collapses to one letter plus its length;
* an input whose runs are (almost) all singletons is interleaved with
  ``1`` bytes and, when a few short runs exist, collapsed by a possessive
  backreference pattern compiled straight through ``_sre`` -- no ``re``
  import, and a probe plus a broad ``except`` guard the private API;
* everything else goes through a chunked scan that skips uniform
  1024-byte blocks with C-speed ``bytes.count`` checks and otherwise
  counts runs byte by byte, appending prebuilt ``letter + count`` pieces
  for counts below 19 and formatting longer counts directly.

Every path produces exactly the same encoding; the dispatch only decides
how fast we get there, and any surprise falls back to the chunked scan.
"""

import os


def build_short_pieces():
    """Prebuild b'a1'..b'z18' so the hot loop never formats numbers."""
    table = [None] * 123
    for code in range(97, 123):
        letter = bytes([code])
        table[code] = [letter + str(k).encode() for k in range(19)]
    return table


SHORT = build_short_pieces()

# One-byte bytes objects, so chunk checks never allocate markers.
SINGLE = [bytes([code]) for code in range(123)]


def encode_chunked(data):
    """General path: 1024-byte chunks, uniform blocks skipped in C.

    A chunk is first probed on its first 32 bytes; only a chunk that
    looks uniform there earns a full ``bytes.count`` confirmation.  A
    confirmed uniform chunk extends (or replaces) the open run in O(1)
    Python work.  Any other chunk is scanned byte by byte.  The open run
    is carried across chunk boundaries, so runs longer than a chunk --
    and runs that merely straddle one -- stay exact.
    """
    pieces = []
    append = pieces.append
    table = SHORT
    single = SINGLE
    count = data.count
    size = len(data)
    current = data[0]
    row = table[current]
    run = 0
    for start in range(0, size, 1024):
        stop = start + 1024
        if stop > size:
            stop = size
        first = data[start]
        head = start + 32
        if head > stop:
            head = stop
        marker = single[first]
        if (count(marker, start, head) == head - start
                and count(marker, start, stop) == stop - start):
            length = stop - start
            if first == current:
                run += length
            else:
                try:
                    append(row[run])
                except IndexError:
                    append(single[current] + str(run).encode())
                current = first
                row = table[first]
                run = length
        else:
            # Iterating a slice beats indexing data[pos] per byte by a
            # wide margin; the 1024-byte copy is C-speed and tiny.
            for byte in data[start:stop]:
                if byte == current:
                    run += 1
                else:
                    try:
                        append(row[run])
                    except IndexError:
                        append(single[current] + str(run).encode())
                    current = byte
                    row = table[byte]
                    run = 1
    try:
        append(row[run])
    except IndexError:
        append(single[current] + str(run).encode())
    return b"".join(pieces)


def interleave_ones(data):
    """Return data with a b'1' after every byte: a1b1c1..."""
    buf = bytearray(b"1") * (2 * len(data))
    buf[0::2] = data
    return buf


def encode_sparse(data):
    """Collapse an almost-all-singleton input via a possessive pattern.

    Interleaving gives every singleton its final ``letter1`` form.  The
    only work left is merging the rare repeats: a run of length L shows
    up as ``x1x1...x1`` (L times), which the pattern ``([a-z]1)`` plus a
    possessive backreference ``\\1++`` matches greedily in C.  The match
    length therefore encodes the run length, and the callback just looks
    the finished piece up in the short table.

    The pattern is compiled through the private ``_sre`` module with a
    hardcoded code list, avoiding the ``re`` import and its compile
    cost.  A probe on a known input verifies the private API behaves as
    expected; any failure returns None so the caller can fall back to
    the chunked scan with no change in output.
    """
    try:
        import _sre

        table = SHORT

        def make_callback(source):
            def replace(match):
                begin, end = match.span()
                length = (end - begin) // 2
                code = source[begin]
                try:
                    return table[code][length]
                except IndexError:
                    return bytes([code]) + str(length).encode()

            return replace

        code_list = [
            14, 8, 4, 4, 4294967295, 22, 97, 122, 0, 17, 0, 13, 5,
            22, 97, 122, 0, 16, 49, 17, 1, 28, 5, 1, 4294967295,
            11, 0, 1, 1,
        ]
        pattern = rb"([a-z]1)" + bytes([92]) + b"1++"
        compiled = _sre.compile(pattern, 0, code_list, 2, {}, (None, 1))
        probe = bytearray(b"a1a1a1b1c1c1")
        if compiled.sub(make_callback(probe), probe) != b"a3b1c2":
            return None
        buf = interleave_ones(data)
        return compiled.sub(make_callback(buf), buf)
    except Exception:
        return None


def encode(data):
    """Dispatch on input shape; every branch is exact, speed differs."""
    size = len(data)
    if size == 0:
        return b""
    if size == 1:
        return data + b"1"
    if size >= 20000:
        sample = data[:1024]
        if sample == sample[0:1] * 1024:
            # Looks uniform up front; confirm over the whole input.
            if data == data[0:1] * size:
                return data[0:1] + str(size).encode()
        else:
            # Count finished runs of length >= 2 inside the sample.
            # The sample's final, possibly unfinished run is excluded,
            # and counting stops as soon as the sparse path is ruled out.
            repeats = 0
            run = 1
            previous = sample[0]
            for byte in sample[1:]:
                if byte == previous:
                    run += 1
                else:
                    if run >= 2:
                        repeats += 1
                        if repeats > 80:
                            break
                    previous = byte
                    run = 1
            if repeats == 0:
                # No repeat in the sample: verify globally with one
                # big-int XOR.  Byte i of the mask is zero exactly when
                # data[i] == data[i-1], so a zero past position 0 would
                # mean some run is longer than a singleton.
                value = int.from_bytes(data, "big")
                mask = (value ^ (value >> 8)).to_bytes(size, "big")
                if b"\x00" not in mask[1:]:
                    return bytes(interleave_ones(data))
            elif repeats <= 80:
                sparse = encode_sparse(data)
                if sparse is not None:
                    return sparse
    return encode_chunked(data)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as handle:
        data = handle.read()
    if data.endswith(b"\n"):
        data = data[:-1]
        if data.endswith(b"\r"):
            data = data[:-1]
    encoded = encode(data)
    stem = name.rsplit(".", 1)[0]
    with open("/output/" + stem + ".out", "wb") as handle:
        handle.write(encoded)


if __name__ == "__main__":
    main()
