"""Generate breakpoint scripts from real linker maps, run DEBUG and check stack contracts."""
from pathlib import Path
import shutil,re,json
from dos_runner import ROOT,run_dos
D=ROOT/'.local/debug47';D.mkdir(parents=True,exist_ok=True)
def symbols(group,name):
 s=(ROOT/'evidence'/group/(name+'.map.txt')).read_text()
 return {m[3]:(int(m[1],16),int(m[2],16)) for m in re.finditer(r'^([0-9a-fA-F]{4}):([0-9a-fA-F]{4})[*+]?\s+(\w+)\s*$',s,re.M)}
spec=[]
def add(group,name,script,checks):
 dest=ROOT/'debug'/group;dest.mkdir(exist_ok=True)
 filename=name.upper()+'.DBG';text='\r\n'.join(script)+'\r\n'
 (dest/filename).write_bytes(text.encode());(D/filename).write_bytes(text.encode())
 shutil.copyfile(ROOT/'bin'/(name+'.exe'),D/(name+'.EXE'))
 spec.append((group,name,filename,checks))
s=symbols('04_table','check9');o=lambda n:f'{s[n][1]:04x}'
add('04_table','check9',[f'u cs:{o("check_cell")} {o("report_after")}',f'g {o("report_call")}','r','d ss:sp l 10','t','r','d ss:sp l 10',f'g cs:{o("report_ret")}','r','d ss:sp l 10','t','r',f'g {o("report_call")}','r','p','r','g','q'],'near4')
s=symbols('05_fibonacci','fib100');o=lambda n:f'{s[n][1]:04x}'
add('05_fibonacci','fib100',[f'u cs:{o("Fib")} {o("fib_ret")}', 't','t',f'e ds:{o("number")} 03 00','r ax','0003','r ip',o('fib_call'),'r','d ss:sp l 10','t','r','d ss:sp l 10',f'g cs:{o("fib_recurse")}','r','d ss:sp l 10','t','r','d ss:sp l 10',f'g cs:{o("fib_ret")}','r','d ss:sp l 10','t','r',f'g {o("fib_done")}','r','g','q'],'recursive5')
for group,name in [('06_calendar','calendar'),('07_modules','calmod')]:
 s=symbols(group,name);o=lambda n:f'{s[n][1]:04x}'
 setup=['t','t',f'e ds:{o("year")} ea 07',f'e ds:{o("month")} 0b 00','r ax','07ea','r dx','000b','r ip',o('calc_call')]
 near=[f'g {o("view_call")}','r','d ss:sp l 10','t','r','d ss:sp l 10',f'g {o("finish_cal")}','r'] if name=='calmod' else []
 add(group,name,['u cs:0000 002f',*setup,'r','d ss:sp l 10','t','r','d ss:sp l 10','u cs:0000 0058',f'g cs:{o("calc_ret")}','r','d ss:sp l 10','t','r','d ss:sp l 10',*near,'g','q'],'far7' if near else 'far6')
for group,name in [('04_table','c4glob'),('04_table','c4local'),('05_fibonacci','c5fib'),('06_calendar','c6cal')]:
 s=symbols(group,name);offset=s['main_'][1]
 add(group,name,[f'u cs:{offset:04x} {offset+0x90:04x}','q'],'disassembly')
run_dos(D,[f'z:\\dos\\debug.exe {n.upper()}.EXE < {f} > {n.upper()}.TXT' for g,n,f,c in spec],'debug47',cpu=False,timeout=60)
def state_records(text):
 records=[]
 for part in re.split(r'(?m)^-',text):
  lines=part.splitlines()
  if lines and lines[0].strip()=='r':
   records.append({k:int(v,16) for k,v in re.findall(r'\b(AX|BX|CX|DX|SP|BP|SI|DI|DS|ES|SS|CS|IP)=([0-9A-F]{4})',part)})
 return records
summary={}
for group,name,f,kind in spec:
 text=(D/(name.upper()+'.TXT')).read_text(encoding='ascii',errors='replace')
 (ROOT/'evidence'/group/(name+'.debug.txt')).write_text(text,encoding='ascii')
 rr=state_records(text)
 if kind=='near4':
  assert rr[0]['SP']-rr[1]['SP']==2
  assert rr[0]['SP']==rr[3]['SP']
  assert all(rr[0][k]==rr[3][k] for k in ['AX','BX','CX','DX','SI','DI','CS'])
  assert rr[4]['SP']==rr[5]['SP'] and rr[4]['CS']==rr[5]['CS']
  assert 'Errors = 5' in text
 elif kind=='recursive5':
  assert rr[0]['SP']-rr[1]['SP']==2
  assert rr[0]['SP']-rr[2]['SP']==14
  assert rr[2]['SP']-rr[3]['SP']==2
  assert rr[4]['SP']+2==rr[5]['SP']
  assert rr[0]['SP']==rr[6]['SP']
  assert 'F(3) = 2' in text
 elif kind in ['far6','far7']:
  if kind=='far7':
   assert rr[4]['SP']-rr[5]['SP']==2 and rr[4]['CS']==rr[5]['CS']
   assert rr[4]['SP']==rr[6]['SP'];r=rr[:4]
  else:r=rr
  assert r[0]['SP']-r[1]['SP']==4 and r[0]['CS']!=r[1]['CS']
  assert r[2]['SP']+4==r[3]['SP'] and r[0]['CS']==r[3]['CS']
  assert r[0]['SP']==r[3]['SP']
  assert '2026 November' in text
 else:assert 'CALL' in text and len(text)>300
 summary[name]=dict(passed=True,kind=kind,register_snapshots=rr)
(ROOT/'evidence/debug-4-7.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
