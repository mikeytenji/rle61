import os


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    if data.endswith(b"\n"):
        data = data[:-1]
        if data.endswith(b"\r"):
            data = data[:-1]
    n = len(data)
    if n == 0:
        out = b""
    elif n == 1:
        out = data + b"1"
    elif n >= 20000 and data[:2048] == data[0:1] * 2048 and data.count(data[0:1]) == n:
        out = data[0:1] + str(n).encode()
    else:
        tt = [None] * 123
        for c in range(97, 123):
            b = bytes([c])
            tt[c] = [b + str(k).encode() for k in range(65)]
        out = None
        if n >= 20000:
            s = data[:2048]
            ge2 = 0
            prev = s[0]
            run = 1
            for c in s[1:]:
                if c == prev:
                    run += 1
                else:
                    if run >= 2:
                        ge2 += 1
                        if ge2 >= 171:
                            break
                    prev = c
                    run = 1
            if ge2 * 12 < 2048:
                try:
                    import _sre

                    pat = _sre.compile(
                        rb"([a-z]1)" + bytes([92]) + b"1+",
                        0,
                        [14, 8, 4, 4, 4294967295, 22, 97, 122, 0, 17, 0, 13, 5, 22, 97, 122, 0, 16, 49, 17, 1, 23, 5, 1, 4294967295, 11, 0, 18, 1],
                        2,
                        {},
                        (None, 1),
                    )

                    def make_cb(src):
                        def cb(m, src=src, tt=tt):
                            a, b = m.span()
                            length = (b - a) // 2
                            c = src[a]
                            if length < 65:
                                return tt[c][length]
                            return bytes([c]) + str(length).encode()

                        return cb

                    probe = bytearray(b"a1a1a1b1c1c1")
                    if pat.sub(make_cb(probe), probe) == b"a3b1c2":
                        buf = bytearray(b"1") * (2 * n)
                        buf[0::2] = data
                        out = pat.sub(make_cb(buf), buf)
                except Exception:
                    out = None
        if out is None:
            parts = []
            ap = parts.append
            prev = data[0]
            row = tt[prev]
            cnt = 1
            for c in data[1:]:
                if c == prev:
                    cnt += 1
                else:
                    if cnt < 65:
                        ap(row[cnt])
                    else:
                        ap(bytes([prev]) + str(cnt).encode())
                    prev = c
                    row = tt[c]
                    cnt = 1
            if cnt < 65:
                ap(row[cnt])
            else:
                ap(bytes([prev]) + str(cnt).encode())
            out = b"".join(parts)
    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "wb") as f:
        f.write(out)


main()
