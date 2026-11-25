from pathlib import Path
import subprocess,os
ROOT=Path(__file__).resolve().parents[1]
def run_dos(directory,commands,tag='lab47',cpu=True,timeout=180):
 directory=Path(directory).resolve();directory.mkdir(parents=True,exist_ok=True)
 (directory/'RUN.BAT').write_bytes(('\r\n'.join(['@echo off',*commands,'exit'])+'\r\n').encode('ascii'))
 config=ROOT/'.local'/(tag+'.conf')
 config.write_text('[sdl]\noutput=surface\nautolock=false\n'+('[cpu]\ncore=normal\ncputype=8086\ncycles=max\n' if cpu else '')+f'''[midi]
mpu401=none
mididevice=none
[sblaster]
sbtype=none
[autoexec]
mount c "{directory}"
c:
RUN.BAT
''',encoding='ascii')
 startup=None
 if os.name=='nt':
  startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
 with (ROOT/'.local'/(tag+'.log')).open('w') as log:
  subprocess.run([str(ROOT/'.tools/dosbox/mingw-build/mingw/dosbox-x.exe'),'-conf',str(config),'-fastlaunch','-nopromptfolder'],cwd=ROOT,stdout=log,stderr=log,timeout=timeout,startupinfo=startup,check=True)
