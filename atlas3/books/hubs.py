from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,sys
path=Path(__file__).resolve().parent
def launch(c):
 here=path/c
 with (here/'log/start.txt').open('w')as f:
  subprocess.run([sys.executable,'get.py','start.tsv'],stdout=f,cwd=here,check=True)
 subprocess.run([sys.executable,'catalog.py'],cwd=here,check=True)
 print(c,'started',flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(max_workers=3)as pool:list(pool.map(launch,'ty sz tw ky bj hk os sg'.split()))
