"""Build the three DOS programs and save map files and object disassembly."""
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
W = ROOT / '.tools/watcom'
ENV = dict(os.environ, WATCOM=str(W), INCLUDE=str(W / 'h'),
           PATH=str(W / 'binnt64') + os.pathsep + os.environ['PATH'])
APPS = {
    '08_salary': ('salary', ['salary.asm', 'fill.asm', 'show.asm']),
    '09_into': ('overflow', ['overflow.c']),
    'extra_bios': ('biokeys', ['biokeys.asm'])
}


def run(tool, *args):
    subprocess.run([str(W / 'binnt64' / (tool + '.exe')), *args],
                   cwd=ROOT, env=ENV, check=True)


def tidy(text):
    return '\n'.join(line.rstrip() for line in text.splitlines()).rstrip() + '\n'


def build():
    (ROOT / 'build/lab89').mkdir(parents=True, exist_ok=True)
    (ROOT / 'bin').mkdir(exist_ok=True)
    for group, (name, sources) in APPS.items():
        dest = ROOT / 'evidence' / group
        dest.mkdir(parents=True, exist_ok=True)
        objects = []
        for src in sources:
            stem = Path(src).stem
            obj = f'build/lab89/{stem}.obj'
            objects.append(obj)
            args = ['-fo=' + obj, f'src/{group}/{src}']
            if src.endswith('.c'):
                run('wcc', '-q', '-0', '-ms', '-bt=dos', '-od', '-s', '-d1', *args)
            else:
                run('wasm', '-q', '-0', '-zcm=masm', *args)
            listing = dest / (stem + '.dis.txt')
            run('wdis', obj, '-l=' + str(listing))
            listing.write_text(tidy(listing.read_text().replace(str(ROOT), '$PROJECT')))
        mapfile = f'build/lab89/{name}.map'
        run('wlink', 'system', 'dos', 'option', 'quiet', 'option', 'stack=4096',
            *(['option', 'packdata=0'] if name == 'salary' else []),
            'option', 'map=' + mapfile, 'name', 'bin/' + name + '.exe',
            'file', ','.join(objects))
        text = (ROOT / mapfile).read_text().replace(str(ROOT), '$PROJECT')
        (dest / (name + '.map.txt')).write_text(tidy(text).replace("\n======= ", "\n------- "))
        print('Built', name + '.exe')


if __name__ == '__main__':
    build()
