"""Build in a fresh folder. Sculta is the only geometry engine used."""
from pathlib import Path
import os,sys,subprocess,re,collections,json
cwd=Path(__file__).resolve().parent
os.chdir(cwd)
os.environ['PYTHONUTF8']='1'
node=Path(os.environ.get('SCULTA_NODE', 'node'))
cli=Path(os.environ.get('SCULTA_CLI', str(cwd / 'sculta.mjs')))
def build_scripts():
 for b in ('dining','teaching','shop','campus','site'):
  subprocess.run([sys.executable,b+'_source.py'],check=True)
 subprocess.run([sys.executable,'detail.py'],check=True)
 from dining_source import write,Mesh,glazing_panel,parts,table_mesh,black
 write('JointTable',table_mesh())
 m=Mesh(True,'Window');glazing_panel(m,0,1,3,0,3.18,4,black,.64)
 write('JointWindow',parts)
 data=Path('Bridge.sculta').read_text(encoding='utf8').splitlines()
 assert data[8].startswith('inst(_p3,at=[(2.049,0,7.356)]')
 Path('Measure.sculta').write_text('\n'.join(data[:8]+['railB = _p3 | move(2.049,0,7.356)','clearance(p3,railB)']),encoding='utf8')
views={'Prototypes':('iso',800),'Poet':('front',1620),'Pond':('front',2048),'Court':('iso',1860),'North':('front',1920),'Yard':('iso',2048),'Block':('iso',2048),'Bridges':('iso',1830),'West':('front',1580),'Circuit':('iso',1720),'Route':('top',1950),'Campus':('iso',2560),'Main':('front',2180),'Dining':('front',1760),'DiningOpen':('iso',1920),'DiningDetail':('iso',1550),'Gallery':('front',1700),'Study':('iso',1440),'StudyOpen':('iso',1850),'Stairs':('iso',1280),'Corridor':('iso',1760),'Shop':('front',1630),'ShopOpen':('iso',1630),'Bridge':('iso',1530),'JointTable':('iso',830),'JointWindow':('iso',830),'Measure':('top',512)}
views.update(Annex=('iso',1740),Title=('front',2400),Tablet=('front',1300),Office=('front',1740),Library=('front',1740),Chengyun=('left',1930),Gate=('front',2240),Fold=('front',1900),Soffit=('top',1330),Emblem=('front',1220),Gym=('front',1880),Track=('iso',1660),Water=('front',1650),Pavilion=('iso',1630),Dorm=('iso',1580))
views.update(Stand=('iso',1800),NorthCourt=('iso',1740),Auxiliary=('iso',1700))
views['FrontLinks']=('iso',1350)
views.update(FourStairs=('top',1800),RearStairs=('iso',1600))
views.update(GymOpen=('iso',1920),GymRoof=('iso',1800),DiningCeiling14=('iso',1640),StandBase=('front',1840),FrontStairDetail=('iso',1600))
checks={}
def sc(name,view,res,models=True,preview=None):
 cmd=[node,cli,'eval','--strict','--scene']
 deliver=name not in ('Prototypes','Measure')
 if models:
  cmd+=['--critique']
  if deliver:cmd+=['--out',name+'.glb']
 if deliver:cmd+=['--render',(preview or name)+'.png','--size',str(res),'--view',view]
 if name in ('Campus','Prototypes') or len(Path(name+'.sculta').read_text(encoding='utf8').splitlines())>4096:
  cmd=[node,'scene.mjs',name,'full' if models else 'fast',preview or name,str(res),view]
 else:cmd.append(name+'.sculta')
 pr=subprocess.run(cmd,capture_output=True)
 s=pr.stdout.decode('utf8');Path((preview or name)+'.log').write_bytes(pr.stdout)
 if pr.returncode:raise RuntimeError(pr.stderr.decode('utf8')[:780])
 if not models:return
 head=re.search(r'parts=(\d+)(?: insts=(\d+))?',s);n=int(head[1]);i=int(head[2] or 0)
 health=re.findall(r'^- ([^:\n]+):[^\n]+WT=ok NM=0 B=0 ',s,re.M)
 assert len(set(health))==n,(name,n,len(set(health)))
 assert len(set(re.findall(r'^- ([^:\n]+):[^\n]+size=\[',s,re.M)))==n
 if name=='Poet':assert 'size=[2.10,1.82,5.59]' in s
 if name=='Prototypes':
  for key in ('size=[3.42,22.90,0.22]','size=[62.00,13.12,0.36]','size=[35.64,26.00,0.16]','size=[5.60,47.60,1.02]'):
   assert key in s,key
 if name=='Measure':assert 'CLEAR min_dist=4.0000' in s
 if deliver:assert Path(name+'.glb').stat().st_size>200
 warn=collections.Counter(re.findall(r'lint\[WARN\|([^\]]+)\]',s))
 if name=='Emblem':assert n+i==82 and not warn,dict(warn)
 print(name,n,i,dict(warn),flush=True)
 checks[name]=dict(parts=n,instances=i,WT='ok',NM=0,B=0,warnings=warn)
if __name__=='__main__':
 build_scripts()
 for name in dict.fromkeys(['Prototypes','Campus',*views]):sc(name,*views[name])
 for name,v,res,target in [('Chengyun','iso',1780,'ChengyunIso'),('Gate','iso',1790,'GateIso'),('Main','iso',1780,'MainIso'),('Pond','iso',1790,'PondIso'),('Yard','front',2130,'YardFront'),('Campus','top',2400,'Plan'),('Dining','iso',1600,'DiningIso'),('Gallery','iso',1480,'GalleryIso'),('Shop','iso',1490,'ShopIso')]:sc(name,v,res,False,target)
 subprocess.run([sys.executable,'stone_test.py'],check=True)
 subprocess.run([sys.executable,'route_test.py'],check=True)
 Path('checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
