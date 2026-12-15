from interference import *
C=get_boxes()
for g,q in json.loads(Path(sys.argv[1]+'.json').read_text(encoding='utf8'))['groups'].items():
 if '32 ' in g:continue
 pairs=[(i,j) for r,i,j in q if r=='INTERSECTING']
 if not pairs:continue
 print(g,len(pairs))
 for i,j in pairs[:(1 if '铺装' in g else 2)]:
  for k in (i,j):print(C[k][2],*[round(x,3) for x in C[k][0]])
 if '铺装' in g:print(set(i for p in pairs for i in p if '铺装' in C[i][2]))
