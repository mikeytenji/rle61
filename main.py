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
    else:
        out = None
        if n >= 20000:
            s = data[:1024]
            if s == s[0:1] * 1024:
                if data == data[0:1] * n:
                    out = data[0:1] + str(n).encode()
            else:
                ge2 = 0
                prev = s[0]
                run = 1
                for c in s[1:]:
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
                        out = bytes(buf)
                elif ge2 <= 80:
                    tt = [None] * 123
                    for c in range(97, 123):
                        b = bytes([c])
                        tt[c] = [b + str(k).encode() for k in range(19)]
                    try:
                        import _sre

                        pat = _sre.compile(
                            rb"([a-z]1)" + bytes([92]) + b"1++",
                            0,
                            [14, 8, 4, 4, 4294967295, 22, 97, 122, 0, 17, 0, 13, 5, 22, 97, 122, 0, 16, 49, 17, 1, 28, 5, 1, 4294967295, 11, 0, 1, 1],
                            2,
                            {},
                            (None, 1),
                        )

                        def make_cb(src):
                            def cb(m, src=src, tt=tt):
                                a, b = m.span()
                                length = (b - a) // 2
                                c = src[a]
                                try:
                                    return tt[c][length]
                                except IndexError:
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
            tt = [None] * 123
            for c in range(97, 123):
                b = bytes([c])
                tt[c] = [b + str(k).encode() for k in range(19)]
            parts = []
            ap = parts.append
            prev = data[0]
            row = tt[prev]
            cnt = 0
            for off in range(0, n, 1024):
                end = off + 1024
                if end > n:
                    end = n
                c0 = data[off]
                head = off + 32
                if head > end:
                    head = end
                if data.count(data[off:off + 1], off, head) == head - off and \
                        data.count(data[off:off + 1], off, end) == end - off:
                    if c0 == prev:
                        cnt += end - off
                    else:
                        try:
                            ap(row[cnt])
                        except IndexError:
                            ap(bytes([prev]) + str(cnt).encode())
                        prev = c0
                        row = tt[c0]
                        cnt = end - off
                else:
                    for c in data[off:end]:
                        if c == prev:
                            cnt += 1
                        else:
                            try:
                                ap(row[cnt])
                            except IndexError:
                                ap(bytes([prev]) + str(cnt).encode())
                            prev = c
                            row = tt[c]
                            cnt = 1
            try:
                ap(row[cnt])
            except IndexError:
                ap(bytes([prev]) + str(cnt).encode())
            out = b"".join(parts)
    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "wb") as f:
        f.write(out)


main()
