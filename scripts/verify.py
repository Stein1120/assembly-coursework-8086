"""Run actual DOS binaries in DOSBox-X; no simulated replacement of programs."""
from pathlib import Path
import json, re, shutil, subprocess, time, os, hashlib

ROOT = Path(__file__).resolve().parents[1]
DOS = ROOT / '.local' / 'tests'
DOS.mkdir(parents=True, exist_ok=True)
EVIDENCE = ROOT / 'evidence'
EVIDENCE.mkdir(exist_ok=True)
for p in (ROOT/'bin').glob('*.exe'):
    shutil.copy2(p,DOS/p.name)
for p in (ROOT/'debug').glob('*.DBG'):
    shutil.copy2(p,DOS/p.name)

cases=[]
def case(program, input_text, expected, invalid=False):
    index=len(cases)
    base=f'T{index:04}'
    if input_text is not None:
        (DOS/(base+'.IN')).write_bytes(input_text.encode('ascii')+b'\r\n')
    cases.append(dict(id=base,program=program,input=input_text,expected=expected,invalid=invalid))

ascii_output='a b c d e f g h i j k l m\r\nn o p q r s t u v w x y z\r\n'
for p in ['hello','hellomov']:case(p,None,'Hello world!\r\n')
for p in ['ascloop','ascjcc','asciic']:case(p,None,ascii_output)
for p in ['sumreg','sumdata','sumstack','sumc']:case(p,None,'5050\r\n')
for n in range(1,101):case('suminput',str(n),f'Sum = {n*(n+1)//2}\r\n')
for n in range(256):
    case('hexdec',format(n,'x'),f'The Dec number: {n}\r\n')
    case('hexdec',format(n,'02X'),f'The Dec number: {n}\r\n')
    case('dechex',str(n),f'The Hex number: {n:X}\r\n')
for p,values in [('suminput',['','0','101','999','1000','-1','1a',' 1','1 ']),
                 ('hexdec',['','GG','100','-1','0xFF','F ',' F']),
                 ('dechex',['','256','999','1000','-1','ff',' 1','1 '])]:
    for v in values:case(p,v,'Invalid input',True)

commands=['@echo off']
for c in cases:
    base=c['id']
    redir=f' < {base}.IN' if c['input'] is not None else ''
    commands += [f"{c['program']}.exe{redir} > {base}.OUT",
                 'if errorlevel 1 goto err'+base,
                 f'echo 0 > {base}.RC',
                 'goto end'+base,
                 ':err'+base,
                 f'echo 1 > {base}.RC',
                 ':end'+base]
commands += ['echo complete > DONE.TXT','exit']
debug_commands=['@echo off','z:\\dos\\debug.exe < HELLO_E.DBG > HELLO_E.TXT',
             'z:\\dos\\debug.exe HELLO.EXE < HELLO_U.DBG > HELLO_U.TXT',
             'z:\\dos\\debug.exe HELLOMOV.EXE < HELLO_U.DBG > HELLO_M.TXT',
             'z:\\dos\\debug.exe ASCIIC.EXE < C_ASCII.DBG > ASCIIC_U.TXT',
             'z:\\dos\\debug.exe SUMC.EXE < C_SUM.DBG > SUMC_U.TXT',
             'echo complete > DONE.TXT', 'exit']
(DOS/'TEST.BAT').write_bytes(('\r\n'.join(commands)+'\r\n').encode('ascii'))
(DOS/'DBGTEST.BAT').write_bytes(('\r\n'.join(debug_commands)+'\r\n').encode('ascii'))
config=ROOT/'.local'/'verify.conf'
config.write_text(f'''[sdl]
output=surface
autolock=false
[cpu]
core=normal
cputype=8086
cycles=max
[midi]
mpu401=none
mididevice=none
[sblaster]
sbtype=none
[autoexec]
mount c "{DOS}"
c:
TEST.BAT
''',encoding='ascii')
exe=ROOT/'.tools/dosbox/mingw-build/mingw/dosbox-x.exe'
startup=None
if os.name=='nt':
    startup=subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow=0
start=time.perf_counter()
with (ROOT/'.local/dosbox-verify.log').open('w') as log:
    subprocess.run([str(exe),'-conf',str(config),'-fastlaunch','-nopromptfolder'],
                   cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=90,startupinfo=startup,check=True)
debug_config=ROOT/'.local'/'debug-verify.conf'
debug_config.write_text(f'''[sdl]
output=surface
autolock=false
[midi]
mpu401=none
mididevice=none
[sblaster]
sbtype=none
[autoexec]
mount c "{DOS}"
c:
DBGTEST.BAT
''',encoding='ascii')
with (ROOT/'.local/dosbox-debug.log').open('w') as log:
    subprocess.run([str(exe),'-conf',str(debug_config),'-fastlaunch','-nopromptfolder'],
                   cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=30,startupinfo=startup,check=True)
results=[]
for c in cases:
    p=DOS/(c['id']+'.OUT')
    out=p.read_bytes().decode('ascii',errors='replace') if p.exists() else '<missing output>'
    rc_path=DOS/(c['id']+'.RC')
    rc=rc_path.read_text().strip() if rc_path.exists() else '<missing exit status>'
    if c['input'] is None:
        ok=out==c['expected']
    else:
        ok=(c['expected'] in out) and (c['invalid'] or 'Invalid input' not in out)
    ok=ok and rc==('1' if c['invalid'] else '0')
    results.append({**c,'passed':ok,'output':out,'exit_status':rc})

debug_ok={}
for filename in ['HELLO_E.TXT','HELLO_U.TXT','HELLO_M.TXT','ASCIIC_U.TXT','SUMC_U.TXT']:
    p=DOS/filename
    txt=p.read_text(encoding='ascii',errors='replace') if p.exists() else ''
    expected='5050' if filename=='SUMC_U.TXT' else ('a b c d e f g h i j k l m' if filename=='ASCIIC_U.TXT' else 'Hello world!')
    debug_ok[filename]=expected in txt and ('CALL' in txt.upper() if filename in ['ASCIIC_U.TXT','SUMC_U.TXT'] else 'INT' in txt.upper())
    (EVIDENCE/filename).write_text(txt,encoding='ascii')
summary=dict(environment='DOSBox-X 2026.10.01; programs: normal/8086; DEBUG tool: auto CPU/core',
             total=len(results),passed=sum(x['passed'] for x in results),
             failed=sum(not x['passed'] for x in results),
             debug=debug_ok,elapsed_seconds=round(time.perf_counter()-start,2),
             binaries={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'bin').glob('*.exe'))})
(EVIDENCE/'test-results.json').write_text(json.dumps({'summary':summary,'cases':results},indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
for x in results:
    if not x['passed']:print('FAIL',json.dumps(x))
assert summary['failed']==0 and all(debug_ok.values()), 'DOS verification failed'
