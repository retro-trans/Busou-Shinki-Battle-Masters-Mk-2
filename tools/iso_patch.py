"""Make a patched copy of the game ISO by replacing individual files.

Usage:
  python tools/iso_patch.py <original.iso> <out.iso> <iso_path>=<file> [...]
  e.g. PSP_GAME/SYSDIR/EBOOT.BIN=work/output/vwf/PSP_GAME/SYSDIR/EBOOT.BIN

Everything not replaced stays byte-identical. A replacement that fits in the
sectors of the original file is written in place; a bigger one is appended at
the end of the image. Then its ISO 9660 directory record (extent and size) and,
when the image grows, the volume size in the primary volume descriptor are
updated.
"""

import os
import shutil
import struct
import sys

SECTOR = 2048
shutil_copy = lambda h, f: [f.write(b) for b in iter(lambda: h.read(1 << 22), b"")]


def both32(v):
    return struct.pack("<I", v) + struct.pack(">I", v)


def find_record(f, path):
    """Return (byte offset of the directory record, extent, size) for an ISO path."""
    f.seek(16 * SECTOR)
    pvd = f.read(SECTOR)
    if pvd[1:6] != b"CD001":
        raise ValueError("not an ISO 9660 image")
    root = pvd[156:156 + 34]
    ext, size = struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0]
    parts = [p for p in path.upper().split("/") if p]
    for depth, name in enumerate(parts):
        found = None
        pos = 0
        f.seek(ext * SECTOR)
        data = f.read(size)
        while pos < len(data):
            ln = data[pos]
            if ln == 0:  # records do not cross sectors
                pos = (pos // SECTOR + 1) * SECTOR
                continue
            rec = data[pos:pos + ln]
            nlen = rec[32]
            rname = rec[33:33 + nlen].decode("ascii", "replace").upper().split(";")[0]
            if rname == name:
                found = (ext * SECTOR + pos, struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0])
                break
            pos += ln
        if not found:
            raise FileNotFoundError(path)
        if depth < len(parts) - 1:
            _, ext, size = found
    return found


def all_files(f, path=""):
    """[(extent, size, record offset, path)] of every file, sorted by position"""
    out = []; _, ext, size = find_record(f, path) if path else (0, *_root(f)); f.seek(ext * SECTOR); d = f.read(size); pos = 0
    while pos < len(d):
        ln = d[pos]
        if ln == 0: pos = (pos // SECTOR + 1) * SECTOR; continue
        r = d[pos:pos+ln]; n = r[33:33+r[32]]
        if n not in (b"\0", b"\1"):
            q = path + "/" + n.decode("ascii").split(";")[0]
            if r[25] & 2: out += all_files(f, q)
            else: out.append((struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0], ext * SECTOR + pos, q.strip("/")))
        pos += ln
    return sorted(out)


def _root(f):
    f.seek(16 * SECTOR); r = f.read(SECTOR)[156:190]; return struct.unpack_from("<I", r, 2)[0], struct.unpack_from("<I", r, 10)[0]


def copy(g, src_ext, f, dst_ext, size):
    g.seek(src_ext * SECTOR); f.seek(dst_ext * SECTOR); left = -(-size // SECTOR) * SECTOR
    while left: d = g.read(min(left, 1 << 22)); f.write(d); left -= len(d)


def patch(src, out, replacements):
    """In place where the new file fits. A file that outgrows its place by a little may take the place of the next file, when that one fits into the
    hole left by a file that moved to the end of the image; otherwise the new file goes to the end."""
    # an earlier build of the same image is updated in place: everything it replaced is replaced again, moved neighbours ("!") are put back first
    side = out + ".files"; names = sorted(a for a, _ in replacements); old = open(side).read().split() if os.path.exists(side) else []
    sec = lambda n: -(-n // SECTOR)
    if os.path.exists(out) and old and os.path.getsize(out) >= os.path.getsize(src) and {x for x in old if x[0] != "!"} <= set(names):
        with open(src, "rb") as g, open(out, "r+b") as f:
            f.truncate(os.path.getsize(src))
            for x in old:
                if x[0] == "!": r, e, n = find_record(g, x[1:]); copy(g, e, f, e, n); f.seek(r + 2); f.write(both32(e) + both32(n))
    else: shutil.copyfile(src, out)
    if os.path.exists(side): os.remove(side)   # written again only when the image is complete
    holes = []; moved = []
    with open(src, "rb") as g, open(out, "r+b") as f:
        F = all_files(g); start = [x[0] for x in F]
        for iso_path, local in replacements:
            new = os.path.getsize(local); rec_off, ext, size = find_record(g, iso_path); where = "in place"; room = sec(size)
            if sec(new) > room:
                i = start.index(ext); nx = F[i+1] if i + 1 < len(F) else None; free = F[i+2][0] - ext if i + 2 < len(F) else 0
                h = next((h for h in holes if nx and h[1] >= sec(nx[1])), None)
                if h and sec(new) <= free and nx[3] not in names and nx[3] not in moved:
                    copy(g, nx[0], f, h[0], nx[1]); f.seek(nx[2] + 2); f.write(both32(h[0]) + both32(nx[1])); moved.append(nx[3])
                    where = "in place, %s moved to sector %d" % (nx[3], h[0]); step = -(-sec(nx[1]) // 16) * 16; h[0] += step; h[1] -= step; room = sec(new)
                else:
                    holes.append([ext, room]); f.seek(0, 2); ext = -(-f.tell() // SECTOR // 16) * 16; room = sec(new); where = "appended at sector %d" % ext
            f.seek(ext * SECTOR)
            with open(local, "rb") as h: shutil_copy(h, f)
            left = room * SECTOR - new
            while left: n = min(left, 1 << 22); f.write(bytes(n)); left -= n
            f.seek(rec_off + 2); f.write(both32(ext) + both32(new)); print("%s: %d -> %d bytes, %s" % (iso_path, size, new, where))
        f.seek(0, 2); f.write(bytes(-f.tell() % SECTOR)); n = f.tell() // SECTOR
        f.seek(16 * SECTOR + 80); f.write(both32(n)); print("image: %d bytes" % (n * SECTOR))
    open(side, "w").write("\n".join(names + ["!" + x for x in moved]))


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    reps = []
    for arg in sys.argv[3:]:
        iso_path, local = arg.split("=", 1)
        reps.append((iso_path, local))
    patch(sys.argv[1], sys.argv[2], reps)


if __name__ == "__main__":
    main()
