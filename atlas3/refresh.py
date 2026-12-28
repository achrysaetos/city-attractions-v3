"""Run from /workspace/atlas3. Only for your own cities. Rebuild into pool using all committed team plus shared and root inputs."""
import os,sys
from tools.screen import export,names
for c in sys.argv[1:]:
 assert c in names
 export(c,'all','pool')
