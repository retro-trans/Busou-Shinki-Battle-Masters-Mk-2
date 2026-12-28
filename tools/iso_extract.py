"""Extract small/text-bearing files from the ISO: python tools/iso_extract.py <iso> <outdir> <regex>"""
import re, sys, os, pycdlib
def files(path):
    iso = pycdlib.PyCdlib(); iso.open(path); out = []
    for d, _, fs in iso.walk(iso_path='/'):
        for f in fs:
            p = d.rstrip('/') + '/' + f; r = iso.get_record(iso_path=p)
            out.append((p, r.extent_location(), r.get_data_length()))
    iso.close(); return out
if __name__ == '__main__':
    src, out, rx = sys.argv[1:4]
    with open(src, 'rb') as fh:
        for p, lba, n in files(src):
            if re.search(rx, p):
                q = os.path.join(out, p.lstrip('/').replace(';1', '')); os.makedirs(os.path.dirname(q), exist_ok=True)
                fh.seek(lba * 2048); open(q, 'wb').write(fh.read(n)); print(p, n)
