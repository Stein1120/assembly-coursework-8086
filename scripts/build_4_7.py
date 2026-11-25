"""Build 8086 DOS assignments 4-7 with the pinned local Watcom toolchain."""
from pathlib import Path
import subprocess,os
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'.tools/watcom';B=ROOT/'build/lab47';B.mkdir(parents=True,exist_ok=True)
env={**os.environ,'WATCOM':str(W),'INCLUDE':str(W/'h'),'PATH':str(W/'binnt64')+os.pathsep+os.environ['PATH']}
groups={
 '04_table':{'check9':['check9.asm']},
 '05_fibonacci':{'fib100':['fib100.asm']},
 '06_calendar':{'calendar':['calendar.asm']},
 '07_modules':{'calmod':['calmain.asm','calinput.asm','calcalc.asm','calview.asm']}}
def run(tool,args):
 p=subprocess.run([str(W/'binnt64'/(tool+'.exe')),*args],cwd=ROOT,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError(' '.join([tool,*args])+'\n'+p.stdout+'\n'+p.stderr)
 return p.stdout+p.stderr
def link(name,objs,e):
 packing=['option','packcode=0'] if name in ['calendar','calmod'] else []
 run('wlink',['system','dos','option','quiet','option','stack=4096',*packing,'option',f'map=build/lab47/{name}.map','name',f'bin/{name}.exe','file',','.join(objs)])
 t=(B/(name+'.map')).read_text()
 t=t.replace(str(ROOT),'$PROJECT').replace(str(ROOT).replace('\\','/'),'$PROJECT')
 (e/(name+'.map.txt')).write_text(t)
for group,progs in groups.items():
 e=ROOT/'evidence'/group;e.mkdir(parents=True,exist_ok=True)
 for name,files in progs.items():
  objs=[]
  for f in files:
   obj=f'build/lab47/{Path(f).stem}.obj';objs.append(obj)
   run('wasm',['-q','-0','-zcm=masm','-i=src/common','-i=src/07_modules','-fo='+obj,'src/'+group+'/'+f])
   run('wdis',[obj,'-l='+str(e/(Path(f).stem+'.dis.txt'))])
  link(name,objs,e)
for group,file,name,defs in [('04_table','check9.c','c4glob',[]),('04_table','check9.c','c4local',['-dLOCAL_TABLE']),('05_fibonacci','fib100.c','c5fib',[]),('06_calendar','calendar.c','c6cal',[])]:
 e=ROOT/'evidence'/group
 obj=f'build/lab47/{name}.obj'
 run('wcc',['-q','-0','-ms','-bt=dos','-od','-d1',*defs,'-fo='+obj,'src/'+group+'/'+file])
 run('wdis',[obj,'-l='+str(e/(name+'.dis.txt'))])
 link(name,[obj],e)
for group in groups:
 for p in (ROOT/'evidence'/group).glob('*.dis.txt'):
  p.write_text(p.read_text().replace(str(ROOT),'$PROJECT'))
print('Built 4 assembly EXEs (7 ASM source files) and 4 C reference EXEs.')
