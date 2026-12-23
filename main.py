import os


TT = [None] * 123
for _c in range(97, 123):
    TT[_c] = [bytes([_c]) + str(_k).encode() for _k in range(19)]
del _c


def chunk_encode(data):
    parts = []
    append = parts.append
    prev = data[0]
    row = TT[prev]
    cnt = 0
    n = len(data)
    for off in range(0, n, 1024):
        end = off + 1024
        if end > n:
            end = n
        marker = data[off:off + 1]
        head = off + 32
        if head > end:
            head = end
        if data.count(marker, off, head) == head - off and data.count(marker, off, end) == end - off:
            c0 = data[off]
            length = end - off
            if c0 == prev:
                cnt += length
            else:
                try:
                    append(row[cnt])
                except IndexError:
                    append(bytes([prev]) + str(cnt).encode())
                prev = c0
                row = TT[c0]
                cnt = length
        else:
            for c in data[off:end]:
                if c == prev:
                    cnt += 1
                else:
                    try:
                        append(row[cnt])
                    except IndexError:
                        append(bytes([prev]) + str(cnt).encode())
                    prev = c
                    row = TT[c]
                    cnt = 1
    try:
        append(row[cnt])
    except IndexError:
        append(bytes([prev]) + str(cnt).encode())
    return b"".join(parts)


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    if n == 1:
        return data + b"1"
    if n >= 20000:
        sample = data[:1024]
        if sample == sample[0:1] * 1024:
            if data == data[0:1] * n:
                return data[0:1] + str(n).encode()
            return chunk_encode(data)
        ge2 = 0
        run = 1
        prev = sample[0]
        for c in sample[1:]:
            if c == prev:
                run += 1
            else:
                if run >= 2:
                    ge2 += 1
                    if ge2 > 80:
                        break
                prev = c
                run = 1
        if ge2 == 0:
            x = int.from_bytes(data, "big")
            mask = (x ^ (x >> 8)).to_bytes(n, "big")
            if b"\x00" not in mask[1:]:
                buf = bytearray(b"1") * (2 * n)
                buf[0::2] = data
                return bytes(buf)
            return chunk_encode(data)
        if ge2 <= 80:
            try:
                import _sre

                code = [
                    14, 8, 4, 4, 4294967295, 22, 97, 122, 0, 17, 0, 13, 5,
                    22, 97, 122, 0, 16, 49, 17, 1, 28, 5, 1, 4294967295,
                    11, 0, 1, 1,
                ]
                pat = _sre.compile(
                    rb"([a-z]1)" + bytes([92]) + b"1++",
                    0,
                    code,
                    2,
                    {},
                    (None, 1),
                )
                buf = bytearray(b"1") * (2 * n)
                buf[0::2] = data
                src = bytearray(b"a1a1a1b1c1c1")

                def repl(match):
                    a, b = match.span()
                    length = (b - a) // 2
                    c = src[a]
                    try:
                        return TT[c][length]
                    except IndexError:
                        return bytes([c]) + str(length).encode()

                if pat.sub(repl, src) != b"a3b1c2":
                    return chunk_encode(data)
                src = bytes(buf)
                return pat.sub(repl, src)
            except Exception:
                return chunk_encode(data)
    return chunk_encode(data)


def main():
    name = os.listdir("/input")[0]
    with open(os.path.join("/input", name), "rb") as handle:
        data = handle.read()
    if data.endswith(b"\n"):
        data = data[:-1]
        if data.endswith(b"\r"):
            data = data[:-1]
    stem = name.rsplit(".", 1)[0]
    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", stem + ".out"), "wb") as handle:
        handle.write(encode(data))


if __name__ == "__main__":
    main()
