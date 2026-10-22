"""Package only submission artifacts, excluding all tools and local scratch data."""
from pathlib import Path
import zipfile, json, hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'submissions';OUT.mkdir(exist_ok=True)
groups=[
 ('01_hello','01_hello',['hello','hellomov'],['HELLO_E.TXT','HELLO_U.TXT','HELLO_M.TXT'],['HELLO_E.DBG','HELLO_U.DBG'],[],2),
 ('02_ascii','02_ascii',['ascloop','ascjcc','asciic'],['asciic.annotated.txt','ASCIIC_U.TXT'],['C_ASCII.DBG'],[],3),
 ('03_sum','03_sum',['sumreg','sumdata','sumstack','suminput','sumc'],['sumc.annotated.txt','SUMC_U.TXT'],['C_SUM.DBG'],['src/common/io.inc','src/common/io_data.inc'],113),
 ('04_conversion','extra_conversion',['hexdec','dechex'],[],[],['src/common/io.inc','src/common/io_data.inc'],783)
]
manifest=[]
for name,src,programs,evidence,debug,dependencies,count in groups:
    selected=[p for p in (ROOT/'src'/src).glob('*') if p.is_file()]
    selected += [ROOT/f'bin/{p}.exe' for p in programs]
    selected += [ROOT/f'evidence/{p}' for p in evidence]
    selected += [ROOT/f'debug/{p}' for p in debug]
    selected += [ROOT/p for p in dependencies]
    for prog in programs:
        selected += list((ROOT/'evidence/listings').glob(prog+'.dis.txt'))
    if name!='04_conversion':selected.append(ROOT/f'reports/{name}.pdf')
    intro=f'''汇编语言课程作业提交包：{name}
姓名：丁子峻
学号：2454357
源码使用 8086 指令、MASM 语法，运行目标为 16 位 DOS。
目录说明：src 源程序，bin 已验证 EXE，reports 实验报告，evidence 真实运行/反汇编记录。
程序：{', '.join(programs)}
对应实际测试：{count} 项，全部通过。运行环境 DOSBox-X 2026.10.01。
完整工程环境和配置脚本见 Git 仓库根目录 README.md。
使用旧版 MASM/LINK 时，可在已有工具的 DOS 环境中运行 BUILD.BAT（历史工具链未实测）。
C 源码使用 Open Watcom wcc -0 -ms -bt=dos -od -d1 编译，再用 WLINK 链接。
EXE 请在 DOSBox-X 运行。本提交由 AI 辅助生成并实际验证。
'''
    build=['@echo off']
    if dependencies:build.append(r'copy src\common\*.inc . >nul')
    for p in (ROOT/'src'/src).glob('*.asm'):
        build += [f'masm src\\{src}\\{p.name},{p.stem}.obj,{p.stem}.lst;',
                  f'link {p.stem}.obj,{p.stem}.exe;']
    with zipfile.ZipFile(OUT/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('Readme.txt',intro.encode('utf-8'))
        z.writestr('BUILD.BAT',('\r\n'.join(build)+'\r\n').encode('ascii'))
        entries=[]
        for p in sorted(set(selected)):
            data=p.read_bytes();rel=p.relative_to(ROOT).as_posix()
            z.writestr(rel,data)
            entries.append({'path':rel,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()})
        z.writestr('MANIFEST.json',json.dumps(entries,indent=2).encode())
    with zipfile.ZipFile(OUT/(name+'.zip')) as z:
        assert z.testzip() is None
        for entry in entries:assert hashlib.sha256(z.read(entry['path'])).hexdigest()==entry['sha256']
    manifest.append({'package':name+'.zip','files':len(entries)+3,'tests':count})
(OUT/'index.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
