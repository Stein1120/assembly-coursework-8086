from pathlib import Path
import zipfile,json,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'submissions';OUT.mkdir(exist_ok=True)
all_files=set()
groups=[('04_table',['check9','c4glob','c4local']),('05_fibonacci',['fib100','c5fib']),('06_calendar',['calendar','c6cal']),('07_modules',['calmod'])]
def writezip(path,files,intro):
 records=[]
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('Readme.txt',intro.encode('utf-8'))
  for p in sorted(files):
   data=p.read_bytes();rel=p.relative_to(ROOT).as_posix();z.writestr(rel,data)
   records.append(dict(path=rel,sha256=hashlib.sha256(data).hexdigest(),size=len(data)))
  z.writestr('MANIFEST.json',json.dumps(records,indent=2).encode())
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None
  for x in records:assert hashlib.sha256(z.read(x['path'])).hexdigest()==x['sha256']
for group,names in groups:
 summary=json.loads((ROOT/'evidence'/group/'tests.json').read_text())['summary'];assert summary['failed']==0
 files={ROOT/'src/common/labio.inc',ROOT/'docs'/(group+'.md')}
 for folder in ['src','evidence','debug']:
  files.update(p for p in (ROOT/folder/group).rglob('*') if p.is_file())
 files.update(ROOT/'bin'/(n+'.exe') for n in names)
 for n,sha in summary['binaries'].items():assert hashlib.sha256((ROOT/'bin'/n).read_bytes()).hexdigest()==sha
 intro=f'''汇编语言课程作业：{group}
姓名：丁子峻
学号：2454357
日期：2026-11-25
说明与学习要点：docs/{group}.md
源码：src/{group}/；公共依赖：src/common/labio.inc
正式 EXE：{', '.join(names)}；请在 DOSBox-X 内运行。
实际 DOS 测试：{summary['passed']}/{summary['total']} 通过。
原始 DEBUG、链接映射、反汇编和测试记录位于 evidence/{group}/。
完整构建环境及脚本见仓库：https://github.com/Stein1120/assembly-coursework-8086
本包只包含该作业需要的文件，不包含第三方工具、教师原始资料或临时变体。
学习心得为结合实际调试整理的参考文字，请按自己的理解复习和修改。
'''
 writezip(OUT/(group+'.zip'),files,intro);all_files.update(files)
 print(group,len(files),'files packaged')
all_files.add(ROOT/'evidence/debug-4-7.json')
for n in ['build_4_7.py','verify_4_7.py','debug_4_7.py','annotate_4_7.py','docs_4_7.py','package_4_7.py','dos_runner.py','setup.ps1','toolchain-lock.json','start-dos.ps1']:
 all_files.add(ROOT/'scripts'/n)
all_files.add(ROOT/'Start-DOS.cmd')
for group,n in groups:all_files.add(OUT/(group+'.zip'))
writezip(ROOT.parent/'assembly-assignments-4-7-2454357.zip',all_files,'''汇编语言第 4-7 次作业
姓名：丁子峻；学号：2454357
四份 Markdown 报告位于 docs/；四个可分别提交的 ZIP 位于 submissions/。
源码、正式 EXE、实际测试与 DEBUG 记录均已配齐。
先用 PowerShell 7 运行 scripts/setup.ps1 配置工具，再运行 Start-DOS.cmd。
重新构建：python scripts/build_4_7.py；核查：python scripts/verify_4_7.py。
GitHub：https://github.com/Stein1120/assembly-coursework-8086
''')
print('Combined assignments 4-7 package verified.')
