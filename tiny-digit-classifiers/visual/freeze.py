from pathlib import Path
import json
def collect(patterns,name):
 with open(name+'.jsonl','w') as f:
  for pattern in patterns:
   for file in sorted(Path('.').glob(pattern)):
    for r in map(json.loads,file.open()):
     if r['desc']=='oracle':
      r['weights']=r.pop('source')[12:]
      r['size']=None
     print(json.dumps(r),file=f)
collect(['trial6?','wide6?','extra6?'],'internal')
collect(['confirm?-7?'],'confirmation')
for size in [227,340]:
 r=max((r for r in map(json.loads,open('confirmation.jsonl')) if r['size']==size),key=lambda r:r['correct'])
 print(size,r['correct'],r['seed'],r['step'])
 Path('best%d.py'%size).write_bytes(r['source'].encode())
