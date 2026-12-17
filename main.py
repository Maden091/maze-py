import os
import sys


def solve_maze(raw: bytes) -> int:
    s = raw.find(b"S")
    e = raw.find(b"E")
    nl = raw.find(b"\n")

    # Single-row maze (R == 1)
    if nl == -1:
        lo, hi = (s, e) if s < e else (e, s)
        return hi - lo if raw.find(b"#", lo + 1, hi) == -1 else -1

    # Single-column maze (C == 1, stride == 2)
    if nl == 1:
        lo, hi = (s, e) if s < e else (e, s)
        return (hi - lo) >> 1 if raw.find(b"#", lo + 2, hi) == -1 else -1

    stride = nl + 1
    diff = s - e if s > e else e - s
    if diff == 1 or diff == stride:
        return 1

    # Exact 0-turn / 1-turn Manhattan L-path shortcut: if a wall-free straight
    # or single-bend path connects S and E, its length equals the Manhattan
    # lower bound and is guaranteed shortest (subsumes wall-free grids and
    # bordered open grids while touching only O(R + C) bytes).
    sr, sc = divmod(s, stride)
    er, ec = divmod(e, stride)
    if sr == er:
        lo, hi = (s, e) if s < e else (e, s)
        if raw.find(b"#", lo + 1, hi) == -1:
            return hi - lo
    elif sc == ec:
        lo, hi = (s, e) if s < e else (e, s)
        if b"#" not in raw[lo + stride : hi : stride]:
            return (hi - lo) // stride
    else:
        c_lo, c_hi = (sc, ec) if sc < ec else (ec, sc)
        r_lo, r_hi = (sr, er) if sr < er else (er, sr)
        if raw.find(b"#", sr * stride + c_lo, sr * stride + c_hi + 1) == -1:
            if b"#" not in raw[r_lo * stride + ec : r_hi * stride + ec + 1 : stride]:
                return (r_hi - r_lo) + (c_hi - c_lo)
        if raw.find(b"#", er * stride + c_lo, er * stride + c_hi + 1) == -1:
            if b"#" not in raw[r_lo * stride + sc : r_hi * stride + sc + 1 : stride]:
                return (r_hi - r_lo) + (c_hi - c_lo)

    # Zero-padded flat grid: top padding row (stride bytes), maze bytes with '\n'
    # barriers intact, and bottom padding (stride + 1 bytes covering the missing
    # trailing newline of the last row plus a full guard row).
    # Byte values: 0 (padding), 1 (forward-visited), 10 ('\n'), 35 ('#') are all
    # < 46; 46 ('.') is open; 69 ('E', reused in-place) is backward-visited.
    # Side 1 therefore rejects all walls/self-visited with a single v >= 46 test.
    n = len(raw)
    grid = bytearray(n + (stride << 1) + 1)
    grid[stride : stride + n] = raw

    s_pos = s + stride
    e_pos = e + stride
    grid[s_pos] = 1
    # grid[e_pos] is already 69 (ord('E'))

    f1 = [s_pos]
    f2 = [e_pos]
    dist = 0

    while f1 and f2:
        if len(f1) <= len(f2):
            if len(f1) == 1:
                p = f1[0]
                while True:
                    dist += 1
                    cnt = 0
                    q = 0
                    np = p - 1
                    v = grid[np]
                    if v >= 46:
                        if v == 46:
                            grid[np] = 1
                            q = np
                            cnt = 1
                        else:
                            return dist
                    np = p + 1
                    v = grid[np]
                    if v >= 46:
                        if v == 46:
                            grid[np] = 1
                            if cnt == 0:
                                q = np
                                cnt = 1
                            else:
                                nxt = [q, np]
                                cnt = 2
                        else:
                            return dist
                    np = p - stride
                    v = grid[np]
                    if v >= 46:
                        if v == 46:
                            grid[np] = 1
                            if cnt == 0:
                                q = np
                                cnt = 1
                            elif cnt == 1:
                                nxt = [q, np]
                                cnt = 2
                            else:
                                nxt.append(np)
                        else:
                            return dist
                    np = p + stride
                    v = grid[np]
                    if v >= 46:
                        if v == 46:
                            grid[np] = 1
                            if cnt == 0:
                                q = np
                                cnt = 1
                            elif cnt == 1:
                                nxt = [q, np]
                                cnt = 2
                            else:
                                nxt.append(np)
                        else:
                            return dist
                    if cnt == 1:
                        p = q
                    elif cnt == 0:
                        return -1
                    else:
                        f1 = nxt
                        break
                continue

            dist += 1
            nxt = []
            nxt_append = nxt.append
            for p in f1:
                np = p - 1
                v = grid[np]
                if v >= 46:
                    if v == 46:
                        grid[np] = 1
                        nxt_append(np)
                    else:
                        return dist

                np = p + 1
                v = grid[np]
                if v >= 46:
                    if v == 46:
                        grid[np] = 1
                        nxt_append(np)
                    else:
                        return dist

                np = p - stride
                v = grid[np]
                if v >= 46:
                    if v == 46:
                        grid[np] = 1
                        nxt_append(np)
                    else:
                        return dist

                np = p + stride
                v = grid[np]
                if v >= 46:
                    if v == 46:
                        grid[np] = 1
                        nxt_append(np)
                    else:
                        return dist
            f1 = nxt
        else:
            if len(f2) == 1:
                p = f2[0]
                while True:
                    dist += 1
                    cnt = 0
                    q = 0
                    np = p - 1
                    v = grid[np]
                    if v == 46:
                        grid[np] = 69
                        q = np
                        cnt = 1
                    elif v == 1:
                        return dist
                    np = p + 1
                    v = grid[np]
                    if v == 46:
                        grid[np] = 69
                        if cnt == 0:
                            q = np
                            cnt = 1
                        else:
                            nxt = [q, np]
                            cnt = 2
                    elif v == 1:
                        return dist
                    np = p - stride
                    v = grid[np]
                    if v == 46:
                        grid[np] = 69
                        if cnt == 0:
                            q = np
                            cnt = 1
                        elif cnt == 1:
                            nxt = [q, np]
                            cnt = 2
                        else:
                            nxt.append(np)
                    elif v == 1:
                        return dist
                    np = p + stride
                    v = grid[np]
                    if v == 46:
                        grid[np] = 69
                        if cnt == 0:
                            q = np
                            cnt = 1
                        elif cnt == 1:
                            nxt = [q, np]
                            cnt = 2
                        else:
                            nxt.append(np)
                    elif v == 1:
                        return dist
                    if cnt == 1:
                        p = q
                    elif cnt == 0:
                        return -1
                    else:
                        f2 = nxt
                        break
                continue

            dist += 1
            nxt = []
            nxt_append = nxt.append
            for p in f2:
                np = p - 1
                v = grid[np]
                if v == 46:
                    grid[np] = 69
                    nxt_append(np)
                elif v == 1:
                    return dist

                np = p + 1
                v = grid[np]
                if v == 46:
                    grid[np] = 69
                    nxt_append(np)
                elif v == 1:
                    return dist

                np = p - stride
                v = grid[np]
                if v == 46:
                    grid[np] = 69
                    nxt_append(np)
                elif v == 1:
                    return dist

                np = p + stride
                v = grid[np]
                if v == 46:
                    grid[np] = 69
                    nxt_append(np)
                elif v == 1:
                    return dist
            f2 = nxt

    return -1


def solve_bytes(data: bytes) -> bytes:
    if data.endswith(b"\n"):
        data = data[:-1]
    if not data:
        return b""
    out = [str(solve_maze(chunk)) for chunk in data.split(b"\n\n")]
    return ("\n".join(out) + "\n").encode("ascii")


def main() -> None:
    env_in = os.environ.get("MAKEFUN_INPUT_DIR")
    env_out = os.environ.get("MAKEFUN_OUTPUT_DIR")

    if env_in and os.path.isdir(env_in):
        in_dir = env_in
        out_dir = env_out if env_out else "/output"
    elif os.path.isdir("/input"):
        in_dir = "/input"
        out_dir = env_out if env_out else "/output"
    else:
        data = sys.stdin.buffer.read()
        res = solve_bytes(data)
        if res:
            sys.stdout.buffer.write(res)
        return

    if not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        in_path = os.path.join(in_dir, name)
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(in_path, "rb") as f:
            data = f.read()
        res = solve_bytes(data)
        with open(out_path, "wb") as f:
            f.write(res)


if __name__ == "__main__":
    main()
