from small import *
import subprocess
def pdfextract(c,addr,pattern,context=1,n=660):
 path=fn(refs(c)[addr]).with_suffix('.pdf')
 a=subprocess.run(['pdftotext','-layout',str(path),'-'],capture_output=True)
 print(addr,path.stat().st_size,a.returncode)
 if a.returncode!=0:return
 lines=[' '.join(s.split())for s in a.stdout.decode().splitlines()if s.strip()]
 hits=[i for i,s in enumerate(lines)if re.search(pattern,s,re.I)]
 keys=sorted({j for i in hits for j in range(max(0,i-context),min(len(lines),i+context+1))})
 print((' / '.join(lines[j]for j in keys)if hits else'No pattern, '+' '.join(lines[:7]))[:n])
if __name__=='__main__':exec(sys.argv[1])
