"""Execute real EXEs on an emulated 8086. Python integers/calendar are independent oracles."""
from pathlib import Path
import sys,shutil,json,re,calendar,hashlib,struct,time
from dos_runner import ROOT,run_dos
D=ROOT/'.local/tests47';D.mkdir(parents=True,exist_ok=True)
smoke='--smoke' in sys.argv
cases=[]
def add(group,prog,data,expected,invalid=False):
 cases.append(dict(group=group,program=prog,input=data,expected=expected,invalid=invalid))
def table_text(values):
 out='row col actual expected\n';count=0
 for i,x in enumerate(values):
  row,col=divmod(i,9);correct=(row+1)*(col+1)
  if x!=correct:out+=f'{row+1} {col+1} {x} {correct}\n';count+=1
 return out+f'Errors = {count}\n'
original=[7,2,3,4,5,6,7,8,9,2,4,7,8,10,12,14,16,18,3,6,9,12,15,18,21,24,27,4,8,12,16,7,24,28,32,36,5,10,15,20,25,30,35,40,45,6,12,18,24,30,7,42,48,54,7,14,21,28,35,42,49,56,63,8,16,24,32,40,48,56,7,72,9,18,27,36,45,54,63,72,81]
for n in ['check9','fib100','calendar','calmod','c4glob','c4local','c5fib','c6cal']:
 shutil.copyfile(ROOT/'bin'/(n+'.exe'),D/(n+'.exe'))
for p in ['check9','c4glob','c4local']:add('04_table',p,None,table_text(original))
exe=(ROOT/'bin/check9.exe').read_bytes();at=exe.find(bytes(original));assert at>=0 and exe.find(bytes(original),at+1)<0
correct=[r*c for r in range(1,10) for c in range(1,10)]
mutations=[('ok9',correct),('allbad9',[v+1 for v in correct])]
if not smoke:
 for i in range(81):
  a=correct.copy();a[i]+=1;mutations.append((f'M{i:02}',a))
for n,values in mutations:
 b=bytearray(exe);b[at:at+81]=bytes(values);(D/(n+'.exe')).write_bytes(b)
 add('04_table',n,None,table_text(values))

a,b=0,1;fib=[0]
for i in range(1,101):a,b=b,a+b;fib.append(a)
for n in ([1,2,3,20,24,100] if smoke else range(1,101)):
 for prog in ['fib100','c5fib']:add('05_fibonacci',prog,f'{n}\r\n',f'F({n}) = {fib[n]}\n')
for prog in ['fib100','c5fib']:
 for s in ['', '0','101','9999','10000','-1','1a',' 1','1 ']:add('05_fibonacci',prog,s+'\r\n','Invalid input.\n',True)
 add('05_fibonacci',prog,'','Invalid input.\n',True)

def expected_calendar(y,m):
 rows=calendar.Calendar(firstweekday=6).monthdayscalendar(y,m)
 return f'{y} {calendar.month_name[m]}\nSu Mo Tu We Th Fr Sa\n'+'\n'.join(' '.join(f'{n:2}' if n else '  ' for n in row).rstrip() for row in rows)+'\n'
pairs=[(1900,2),(2000,2),(2026,11),(2099,12)] if smoke else [(y,m) for y in range(1900,2100) for m in range(1,13)]
for y,m in pairs:
 for prog,group in [('calendar','06_calendar'),('c6cal','06_calendar'),('calmod','07_modules')]:
  add(group,prog,f'{y}\r\n{m}\r\n',expected_calendar(y,m))
for prog,group in [('calendar','06_calendar'),('c6cal','06_calendar'),('calmod','07_modules')]:
 for s in ['','\r\n','1899\r\n1\r\n','2100\r\n1\r\n','abcd\r\n','2026\r\n0\r\n','2026\r\n13\r\n','2026\r\n-1\r\n','2026\r\nabc\r\n','2026\r\n','20260\r\n1\r\n','2026\r\n 1\r\n']:
  add(group,prog,s,'Invalid input.\n',True)
start=time.perf_counter()
for batch in range(0,len(cases),400):
 commands=[]
 for i,c in enumerate(cases[batch:batch+400],batch):
  base=f'T{i:04}'
  inp=''
  if c['input'] is not None:
   (D/(base+'.IN')).write_bytes(c['input'].encode());inp=f' < {base}.IN'
  commands.extend([f"{c['program']}.exe{inp} > {base}.OUT",f'if errorlevel 1 goto E{i:04}',f'echo 0 > {base}.RC',f'goto N{i:04}',f':E{i:04}',f'echo 1 > {base}.RC',f':N{i:04}'])
 run_dos(D,commands,f'verify47-{batch}',timeout=180)
 print(f'Executed {min(batch+400,len(cases))}/{len(cases)} DOS cases',flush=True)
results=[];samples=set()
for i,c in enumerate(cases):
 out=(D/f'T{i:04}.OUT').read_bytes().decode('ascii',errors='replace').replace('\r\n','\n')
 rc=(D/f'T{i:04}.RC').read_text().strip()
 pos=out.find(c['expected'].splitlines()[0]);actual=out[pos:] if pos>=0 else out
 ok=actual==c['expected'] and rc==('1' if c['invalid'] else '0')
 result={k:v for k,v in c.items() if k not in ['expected']}
 result.update(passed=ok,exit_status=rc,output_sha256=hashlib.sha256(out.encode()).hexdigest())
 if not ok:result.update(expected=c['expected'],actual=out);print('FAIL',result,flush=True)
 results.append(result)
 key=c['program']
 sample=key not in samples or (c['program'] in ['calendar','calmod','c6cal'] and c['input']=='2026\r\n11\r\n') or (c['program'] in ['fib100','c5fib'] and c['input']=='100\r\n')
 if sample and not c['invalid'] and key in ['check9','c4glob','c4local','fib100','c5fib','calendar','calmod','c6cal']:
  (ROOT/'evidence'/c['group']/(key+'.run.txt')).write_text(out,encoding='ascii');samples.add(key)
summary={}
for group in ['04_table','05_fibonacci','06_calendar','07_modules']:
 rr=[r for r in results if r['group']==group]
 info=dict(total=len(rr),passed=sum(r['passed'] for r in rr),failed=sum(not r['passed'] for r in rr),environment='DOSBox-X 2026.10.01 normal/8086',
           binaries={n:hashlib.sha256((ROOT/'bin'/n).read_bytes()).hexdigest() for n in sorted({r['program']+'.exe' for r in rr}) if (ROOT/'bin'/n).exists()})
 (ROOT/'evidence'/group/'tests.json').write_text(json.dumps(dict(summary=info,cases=rr),indent=2),encoding='utf-8');summary[group]=info
print(json.dumps(dict(summary=summary,elapsed_seconds=round(time.perf_counter()-start,2)),indent=2))
assert all(r['passed'] for r in results)
