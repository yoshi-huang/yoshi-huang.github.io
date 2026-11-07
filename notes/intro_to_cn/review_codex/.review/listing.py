from pathlib import Path
import re,itertools
def key(f):return (int(re.search(r'L(\d+)',f.name)[1]) if f.name.startswith('L') else 15,f.name)
fs=sorted(Path('materials').glob('*.pdf'),key=key)
def pages(i):return sorted(Path('原頁').glob(fs[i-1].stem+'-*.txt'),key=lambda f:int(f.stem.split('-')[-1]))
if __name__=='__main__':
 for i,f in enumerate(fs,1):
  rows=[p.read_text(encoding='utf8') for p in pages(i)]
  if not rows:continue
  print(i,f.name,len(rows),'SAFE',[j for j,r in enumerate(rows,1) if re.search('exam.{0,4}safe',r,re.I)])
  print(' '.join(str(j)+r[:19] for j,r in enumerate(rows,1) if j==1 or j%5==0))
