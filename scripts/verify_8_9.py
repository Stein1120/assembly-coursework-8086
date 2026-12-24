"""Verify DOS EXEs and DEBUG transcripts inside a fresh isolated DOSBox-X mount."""
import hashlib
import itertools
import json
import random
import re
import shutil
import struct
import tempfile
from pathlib import Path

from build_8_9 import APPS, ROOT, tidy
from dos_runner import run_dos

SAL, OV, BIO = APPS
INCOME = [16, 22, 382, 1356, 2390, 8000, 16000, 24486, 50065, 97479,
          140417, 197514, 345980, 590827, 803530, 1183000, 1843000,
          2759000, 3753000, 4649000, 5937000]
STAFF = [3, 7, 9, 13, 28, 38, 130, 220, 476, 778, 1001, 1442, 2258,
         2793, 4037, 5635, 8226, 11542, 14430, 15257, 17800]
DEMO = [(123, 456), (32767, 1), (-1, 1), (-32768, -1)]
results = {k: [] for k in APPS}


def evidence(group, filename):
    return ROOT / 'evidence' / group / filename


def check(group, title, condition):
    if not condition:
        raise AssertionError(title)
    results[group].append(title)


def expected(a, b):
    bits = (a + b) & 65535
    carry = ((a & 65535) + (b & 65535)) >> 16
    overflow = int(not -32768 <= a + b <= 32767)
    outcome = 'ERROR: signed overflow' if overflow else f'result={a+b}'
    return (f'{a} + {b}: AX={bits:04X} CF={carry} OF={overflow} '
            f'INT4={overflow} {outcome}\n')


def runtime(d):
    cases = [('overflow', ''.join(expected(*pair) for pair in DEMO), 0)]
    edges = [-32768, -32767, -16384, -1, 0, 1, 16384, 32766, 32767]
    pairs = list(itertools.product(edges, repeat=2))
    rand = random.Random(8086)
    pairs += [(rand.randrange(-32768, 32768), rand.randrange(-32768, 32768))
              for _ in range(80)]
    for a, b in pairs:
        cases.append((f'overflow {a} {b}', expected(a, b), 0))
    for args in ['32768 0', '-32769 0', '0 32768', '1 2x', 'a 2', '0',
                 '1 2 3', '999999999999 3', '3 -999999999999', '+ 1']:
        cases.append(('overflow ' + args, 'Usage: overflow <a> <b>  (-32768..32767)\n', 1))
    cases.append(('salary', '', 0))
    image = (d / 'salary.exe').read_bytes()
    signature = struct.pack('<21I21H', *INCOME, *STAFF)
    assert image.count(signature) == 1
    for name, income, n, status in [('zero', 16, 0, 1), ('big', 65536, 1, 1),
                                    ('limit', 65535, 1, 0), ('nil', 0, 1, 0)]:
        altered = struct.pack('<21I21H', income, *INCOME[1:], n, *STAFF[1:])
        (d / (name + '.exe')).write_bytes(image.replace(signature, altered))
        message = 'Invalid staff or average out of range.\n' if status else ''
        cases.append((name, message, status))
    commands = []
    for i, (command, _, _) in enumerate(cases):
        commands += [f'{command} > T{i}.OUT', f'if errorlevel 2 goto fail',
                     f'if errorlevel 1 goto E{i}', f'echo 0 > T{i}.RC',
                     f'goto N{i}', f':E{i}', f'echo 1 > T{i}.RC', f':N{i}']
    run_dos(d, commands + [':fail'], 'run89', timeout=90)
    for i, (command, wanted, status) in enumerate(cases):
        actual = (d / f'T{i}.OUT').read_text(encoding='ascii')
        rc = int((d / f'T{i}.RC').read_text())
        group = OV if command.startswith('overflow') else SAL
        check(group, f'{command} (exit {rc})', actual == wanted and rc == status)
        if not i:
            evidence(OV, 'overflow.run.txt').write_text(actual)


def symbols(group):
    text = evidence(group, APPS[group][0] + '.map.txt').read_text()
    return {k: int(v, 16) for v, k in re.findall(
        r'^[0-9a-f]{4}:([0-9a-f]{4})[*+]?\s+(\w+)\s*$', text, re.M | re.I)}


def debug_runs(d):
    commands, logs = [], []

    def add(group, key, lines, args=''):
        name = APPS[group][0]
        dest = ROOT / 'debug' / group
        dest.mkdir(parents=True, exist_ok=True)
        data = ('\r\n'.join(lines + ['g', 'q']) + '\r\n').encode('ascii')
        (dest / (key + '.DBG')).write_bytes(data)
        (d / (key + '.DBG')).write_bytes(data)
        commands.extend(['cls', f'z:\\dos\\debug.exe {name}.exe{args} < {key}.DBG > {key}.TXT'])
        logs.append((group, key))

    s = symbols(SAL)
    assert s['rows'] == 0
    add(SAL, 'SALARY', ['u 0 16', 'u 30 7f', f'g {s["divide_avg"]:x}', 'r',
                        't', 'r', f'g {s["filled"]:x}', 'r', 'd es:0 l 150',
                        f'g {s["displayed"]:x}', 'r', 'd b800:a0 l d20'])
    s = symbols(OV)
    base = s['on_overflow_']
    listing = evidence(OV, 'overflow.dis.txt').read_text()
    def addr(pattern):
        return base + int(re.search(r'^([0-9A-F]{4}) +.*?\s' + pattern, listing, re.M)[1], 16)
    trap, iret = addr(r'into\b'), addr(r'iret\b')
    restores = re.findall(r'^([0-9A-F]{4}) +E8 00 00\s+call\s+_dos_setvect_', listing, re.M)
    restored = base + int(restores[1], 16) + 3
    assert not re.search(r'\sjn?o\s', listing, re.I)
    for key, args, hit in [('INT4', ' 32767 1', True), ('CARRY', ' -1 1', False)]:
        inside = [f'g {base:x}', 'r', 'd ss:sp l 6', f'g {iret:x}', 'r'] if hit else []
        add(OV, key, [f'u {base:x} {trap+9:x}', 'd 0:10 l 4', f'g {trap:x}', 'r',
                      'd 0:10 l 4', *inside, f'g {trap+1:x}', 'r', f'g {restored:x}',
                      'd 0:10 l 4'], args)
    s = symbols(BIO)
    poll = f'g {s["poll"]:x}'
    for key, flags in [('LEFT', 2), ('RIGHT', 1), ('BOTH', 3)]:
        # BIOS keyboard queue: a, F1 (AL=0), 5, Enter, z. Ctrl alone must not exit.
        keys = ['e 40:17 04', 'e 40:1a 1e 00 28 00 61 1e 00 3b 35 06 0d 1c 7a 2c']
        keys += [f'g {s["echo_key"]:x}', 'r', poll, 'r'] * 4
        keys += ['d b800:0 l 10', 'd b800:a0 l 10']
        # With no keys, AH=01 must set ZF and the branch must go back to poll.
        empty = ['e 40:17 00', 'e 40:1a 1e 00 1e 00', 'g 16', 'r', 't', 'r']
        add(BIO, key, ['u 0 3b', poll, 'r', *(keys if flags == 2 else empty),
                       f'e 40:17 {flags:02x}', f'g {s["leave_keys"]:x}', 'r',
                       'e 40:17 00', 'd ss:sp l 4'])
    run_dos(d, commands, 'debug89', timeout=30)
    out = {}
    for group, key in logs:
        text = (d / (key + '.TXT')).read_text(encoding='ascii')
        check(group, key + ' DEBUG exit', 'Program terminated normally (0000)' in text)
        evidence(group, key.lower() + '.debug.txt').write_text(tidy(text), encoding='ascii')
        out[key] = text
    return out


def dumps(text, command):
    values = []
    for section in text.split('-' + command + '\n')[1:]:
        raw = bytearray()
        for line in section.splitlines():
            if not re.match(r'^[0-9A-F]{4}:[0-9A-F]{4}  ', line):
                break
            raw.extend(bytes.fromhex(line[11:58].replace('-', ' ')))
        values.append(bytes(raw))
    return values


def registers(text):
    return [{k: int(v, 16) for k, v in re.findall(r'\b([A-Z]{2})=([0-9A-F]{4})', part.split("\n-", 1)[0])}
            for part in re.split(r'(?m)^-r\n', text)[1:]]


def audit(logs):
    sal = logs['SALARY']
    table, = dumps(sal, 'd es:0 l 150')
    video, = dumps(sal, 'd b800:a0 l d20')
    before, after, filled, shown = registers(sal)
    check(SAL, '16/3 => AX=5 DX=1', before['AX'] == 16 and before['DX'] == 0
          and after['AX'] == 5 and after['DX'] == 1)
    check(SAL, '21 rows, 336 bytes, 3360 screen bytes, stack balanced',
          len(table) == 336 and len(video) == 3360 and filled['DI'] == 336
          and filled['SP'] == shown['SP'] == before['SP'] + 2)
    screen = []
    for i, (income, n) in enumerate(zip(INCOME, STAFF)):
        year = str(1975+i)
        packed = struct.pack('<4scIcHcHc', year.encode(), b' ', income, b' ', n,
                             b' ', income//n, b' ')
        check(SAL, year + ' table record', table[i*16:i*16+16] == packed)
        line = f'     {year:<20}{income:<20}{n:<20}{income//n:<15}'
        row = video[i*160:i*160+160]
        check(SAL, year + ' screen text and color', row[::2] == line.encode()
              and row[1::2] == bytes(7 if ch == ' ' else 12 for ch in line))
        screen.append(row[::2].decode().rstrip())
    evidence(SAL, 'salary.screen.txt').write_text('\n'.join(screen) + '\n')

    for key, value in [('INT4', 0x8000), ('CARRY', 0)]:
        log = logs[key]
        old, new, final = dumps(log, 'd 0:10 l 4')
        rr = registers(log)
        first, last = rr[0], rr[-1]
        check(OV, key + ' vector installed and restored',
              old == final != new and new == struct.pack('<HH', symbols(OV)['on_overflow_'], first['CS']))
        check(OV, key + ' AX, SP, CS, next IP',
              first['AX'] == last['AX'] == value and first['SP'] == last['SP']
              and first['CS'] == last['CS'] and last['IP'] == first['IP'] + 1)
        if key == 'INT4':
            ip, cs, flags = struct.unpack('<HHH', dumps(log, 'd ss:sp l 6')[0])
            check(OV, 'interrupt frame IP, CS, OF, CF, 6-byte stack delta',
                  (ip, cs) == (last['IP'], last['CS']) and flags & 0x801 == 0x800
                  and rr[1]['SP'] == rr[2]['SP'] == first['SP'] - 6)
        check(OV, key + ' report', expected(*DEMO[1 if value else 2]) in log)

    check(BIO, 'no INT 21h opcode in executable', b'\xcd\x21' not in (ROOT/'bin/biokeys.exe').read_bytes())
    for key, mask in [('LEFT', 2), ('RIGHT', 1), ('BOTH', 3)]:
        log = logs[key]
        rr = registers(log)
        check(BIO, key + ' Shift reaches exit', rr[-1]['AX'] & 3 == mask
              and rr[-1]['IP'] == symbols(BIO)['leave_keys'])
        check(BIO, key + ' return address PSP:0',
              dumps(log, 'd ss:sp l 4') == [struct.pack('<HH', 0, rr[0]['DS'])])
    check(BIO, 'empty keyboard queue returns to poll',
          [r['IP'] for r in registers(logs['RIGHT'])[1:3]] == [0x16, symbols(BIO)['poll']])
    left = logs['LEFT']
    check(BIO, 'a, F1 skipped, 5, CR/LF, z with Ctrl flag', [x['AX'] & 255
          for x in registers(left)[1:-1:2]] == [97, 53, 10, 122])
    check(BIO, 'BIOS screen after echo', dumps(left, 'd b800:0 l 10')[0][::2] == b'a5      '
          and dumps(left, 'd b800:a0 l 10')[0][::2] == b'z       ')


def main():
    (ROOT / '.local').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT / '.local') as folder:
        d = Path(folder)
        for name, _ in APPS.values():
            shutil.copy(ROOT / 'bin' / (name + '.exe'), d)
        runtime(d)
        audit(debug_runs(d))
    for group, (name, _) in APPS.items():
        report = dict(cpu='DOSBox-X normal/8086', passed=len(results[group]), failed=0,
                      sha256=hashlib.sha256((ROOT/'bin'/(name+'.exe')).read_bytes()).hexdigest(),
                      checks=results[group])
        evidence(group, 'tests.json').write_text(json.dumps(report, indent=2) + '\n')
        print(group, report['passed'], 'checks passed')


if __name__ == '__main__':
    main()
