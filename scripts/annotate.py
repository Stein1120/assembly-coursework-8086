"""Add explanatory comments to the real WDIS object disassembly."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
ascii_notes={
0x0000:'为栈检查准备所需空间大小；这是编译器运行库机制。',
0x0012:"ch='a'，字符变量在 SS:[BP-2]。",
0x0016:'row=0，行计数保存在 SS:[BP-6]。',
0x001e:'比较 row 与 2，配合 JL 实现外层 for 的条件。',
0x0022:'有符号小于则进入循环体。',
0x0027:'每一行开始前令 col=0，列计数在 SS:[BP-4]。',
0x002c:'比较 col 与 13，配合 JL 实现内层循环条件。',
0x0035:'把当前 ch 装入 AL，作为 putchar 的实参。',
0x0038:'ch++：先取得旧字符，再把内存中的字符加 1。',
0x003b:'将 unsigned char 零扩展成 16 位 int。',
0x003d:'调用 putchar；Watcom 的寄存器调用约定通过 AX 传参。',
0x0040:'col==12 时不输出空格，避免行尾多余空格。',
0x0049:"把空格 ASCII 20H 作为参数装入 AX。",
0x004f:'col++。',0x0052:'回到内层条件比较；C for 被翻译成条件跳转和回跳。',
0x0054:'换行字符 0AH；DOS C 文本输出会转换为 CR LF。',
0x005a:'row++。',0x005d:'回到外层条件比较。',
0x005f:'准备 main 的返回值 0。',0x0064:'把返回值送入 AX。',
}
sum_notes={
0x0000:'临时保存 AX 中的参数 n，避免栈检查覆盖它。',
0x0014:'保存参数 n 到 SS:[BP-8]。',
0x0017:'result=0，16 位无符号局部变量位于 SS:[BP-2]。',
0x001c:'i=1，循环变量位于 SS:[BP-4]。',
0x0024:'AX=i。',0x0027:'比较无符号 i 与 n。',
0x002a:'JA 为无符号大于；i>n 时跳出循环。',
0x002c:'取 i 到 AX，作为本次加数。',
0x002f:'result += i，把 AX 加到栈帧中的 result。',
0x0032:'i++。',0x0035:'回到条件判断，继续下一次累加。',
0x0037:'读取 result，准备函数返回值。',
0x003d:'AX=result，16 位返回值通过 AX 传回调用者。',
0x005b:'AX=100，向 sum_to 传入参数 n=100。',
0x005e:'调用 sum_to，返回时 AX=5050。',
0x0061:'printf 是可变参数函数，结果通过栈传参。',
0x0062:'取格式串 "%u\\n" 的偏移地址。',
0x0065:'压入格式串偏移地址。',0x0066:'调用 printf，打印十进制结果。',
0x0069:'调用者清理两个 16 位参数，共 4 字节。',
}
for name,notes in [('asciic',ascii_notes),('sumc',sum_notes)]:
    raw=(ROOT/f'evidence/listings/{name}.dis.txt').read_text()
    lines=['; 实际 C 目标文件的 WDIS 反汇编及中文注释',
           '; 编译参数：wcc -0 -ms -bt=dos -od -d1。偏移相对于该目标文件的 _TEXT。',
           '; E8 00 00 等外部符号引用尚待链接器重定位，并非最终 EXE 的绝对调用地址。',
           '; SS:[BP-x] 为局部变量；16 位 small 模型。原始文件与最终 EXE 另附。','']
    for line in raw.splitlines():
        if line.startswith('Module:'):line='Module: src/'+('02_ascii/ascii.c' if name=='asciic' else '03_sum/sum.c')
        m=re.match(r'^([0-9A-F]{4})  (?:[0-9A-F]{2} )+\s+(\w+)\s*(.*)',line)
        if m:
            addr=int(m[1],16);op=m[2];operand=m[3]
            note=notes.get(addr)
            if not note:
                if op=='push':note='保存寄存器/临时值，供返回或后续计算恢复。'
                elif op=='pop':note='恢复先前保存的寄存器/临时值。'
                elif op=='call' and '__STK' in operand:note='编译器插入的栈空间检查。'
                elif op=='mov' and 'bp,sp' in operand:note='建立 BP 栈帧，固定访问局部变量的位置。'
                elif op=='sub' and operand.startswith('sp,'):note='为局部变量分配栈空间。'
                elif op=='mov' and 'sp,bp' in operand:note='释放局部变量占用的栈空间。'
                elif op=='ret':note='弹出返回地址，回到调用者。'
                elif op in ['jl','jne','je','ja','jmp']:note='按照比较结果选择分支或跳回循环条件。'
            if note:line+='  ; '+note
        lines.append(line)
    (ROOT/f'evidence/{name}.annotated.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Annotated disassembly written.')
