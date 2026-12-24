"""Package only the reviewed programs, sources, reports, and verification files."""
import hashlib
import json
import re
from zipfile import ZipFile, ZIP_DEFLATED

from build_8_9 import APPS, ROOT

OUT = ROOT / 'submissions'
IDENTITY = '丁子峻　2454357'
REPO = 'https://github.com/Stein1120/assembly-coursework-8086'


def package(path, paths, readme):
    files = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in sorted(paths)}
    files['Readme.txt'] = (IDENTITY + '\n' + readme + '\n' + REPO + '\n').encode()
    manifest = {key: hashlib.sha256(data).hexdigest() for key, data in files.items()}
    with ZipFile(path, 'w', ZIP_DEFLATED) as z:
        for key, data in files.items():
            z.writestr(key, data)
        z.writestr('MANIFEST.json', json.dumps(manifest, indent=2))
    with ZipFile(path) as z:
        assert not z.testzip()
        for key, sha in json.loads(z.read('MANIFEST.json')).items():
            assert hashlib.sha256(z.read(key)).hexdigest() == sha
    print(path.name, len(files), 'files verified')


def main():
    OUT.mkdir(exist_ok=True)
    combined = {ROOT / 'Start-DOS.cmd'}
    for stem in ('build_8_9.py', 'verify_8_9.py', 'package_8_9.py', 'dos_runner.py',
                 'setup.ps1', 'toolchain-lock.json', 'start-dos.ps1'):
        combined.add(ROOT / 'scripts' / stem)
    for group, (name, sources) in APPS.items():
        doc = ROOT / 'docs' / (group + '.md')
        exe = ROOT / 'bin' / (name + '.exe')
        files = {doc, exe}
        files.update(ROOT / 'src' / group / src for src in sources)
        for folder, ext in [('debug', '*.DBG'), ('evidence', '*.txt'), ('evidence', 'tests.json')]:
            files.update((ROOT / folder / group).glob(ext))
        summary = json.loads((ROOT / 'evidence' / group / 'tests.json').read_text())
        assert summary['failed'] == 0 and summary['passed'] == len(summary['checks'])
        assert hashlib.sha256(exe.read_bytes()).hexdigest() == summary['sha256']
        text = doc.read_text(encoding='utf8')
        assert IDENTITY in text and f"{summary['passed']} 项检查" in text
        for link in re.findall(r'\]\((\.\./[^)]+)\)', text):
            assert (doc.parent / link).resolve() in files, link
        target = OUT / (group + '.zip')
        package(target, files, f"""汇编语言及系统程序设计　{group}
阅读 docs/{group}.md 了解算法、调试过程与学习心得参考。
在 DOSBox-X 内运行 bin/{name}.exe，源码位于 src/{group}/。
debug/ 为命令文件，evidence/ 为实测记录、链接映射和反汇编。
本作业使用 AI 辅助编写和验证。构建与核查脚本见仓库。""")
        combined.update(files)
        combined.add(target)
    package(ROOT.parent / 'assembly-8-9-bios-2454357.zip', combined,
            """汇编语言第 8、9 次作业与 BIOS 课堂练习
docs/ 内为三份报告，submissions/ 内为三个独立提交包。
已有 DOSBox-X 时可直接运行 bin/ 下的程序。Windows 下首次配置请在 PowerShell 7 执行
./scripts/setup.ps1
然后运行 Start-DOS.cmd。可输入 salary、overflow、biokeys（按 Shift 退出）。
使用 Python 3 重建及验证本批作业
python scripts/build_8_9.py
python scripts/verify_8_9.py
本包限本批作业，完整课程工程与工具配置见仓库。""")


if __name__ == '__main__':
    main()
