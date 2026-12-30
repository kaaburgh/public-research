import sys,json,collections
m=collections.defaultdict(list)
for f in sys.argv[1:]:
 for r in map(json.loads,open(f)):
  if r['step']==1399:m[r['k'],r['size'],r['n']].append(r['correct'])
for k,l in m.items(): print(k,l,round(sum(l)/len(l),1))
