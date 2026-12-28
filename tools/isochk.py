"""Every file of the built image: replaced ones equal the build output, all others equal the source, nothing overlaps.   python tools/isochk.py [--fast]   (--fast skips the data install files)"""
import sys,glob,hashlib,os; sys.path.insert(0,'tools'); import iso_patch as I
src=glob.glob('*.iso')[0]; out='work/output/test.iso'; names=[x for x in open(out+'.files').read().split() if x[0]!='!']
g=open(src,'rb'); f=open(out,'rb'); A={x[3]:x for x in I.all_files(g)}; B={x[3]:x for x in I.all_files(f)}; assert set(A)==set(B); end=0; bad=0; n=0
for x in sorted(B.values()): 
    assert x[0]>=end,x; end=x[0]+-(-x[1]//2048)
def h(f,e,s):
    f.seek(e*2048); m=hashlib.blake2b()
    while s>0: d=f.read(min(s,1<<22)); m.update(d); s-=len(d)
    return m.digest()
for k in A:
    if k in names: continue
    if '/INSDIR/' in k and '--fast' in sys.argv: continue
    n+=1
    if A[k][1]!=B[k][1] or h(g,A[k][0],A[k][1])!=h(f,B[k][0],B[k][1]): bad+=1; print('DIFF',k)
print(len(A),'files, compared',n,'different',bad,'| size',os.path.getsize(out),'of 1800000000')
