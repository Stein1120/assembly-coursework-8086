"""Attach instruction-level explanations to the actual C object disassemblies."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
special={
 'c4glob':{0x000e:'仅分配 8 字节局部栈空间；table 是全局数组，不占这块栈。',0x004a:'全局数组寻址：DS:[_table+9*(row-1)+col-1]。',0x0055:'无符号 MUL 计算 row*col；本题结果不超过 81。'},
 'c4local':{0x000e:'分配 90 字节栈空间，包含 81 字节自动数组及局部变量/对齐。',0x0012:'40 个 WORD=80 字节，将初始化模板复制到栈中。',0x0015:'取 SS，准备把 ES 指向局部数组所在栈段。',0x0019:'ES:DI 指向 SS:[BP-90] 的自动数组。',0x001f:'REP MOVSW 复制前 80 字节。',0x0021:'MOVSB 补齐第 81 字节；自动数组每次进入函数都需初始化。',0x005a:'含 BP 的地址默认使用 SS；局部数组位于当前栈帧。'},
 'c5fib':{0x00f6:'保存寄存器 AX 传入的 n。',0x00f9:'保存寄存器 DX 传入的 a 近指针。',0x00fc:'保存寄存器 BX 传入的 b 近指针。',0x0148:'把参数 n 减 1，准备递归调用。',0x0149:'真实递归 CALL fib_pair_；不是用迭代冒充递归。',0x0189:'除以 10，DX 中的余数是当前十进制数位。',0x0191:'把余数 DL 写入结果数组。',0x019d:'再次除以 10，AX 中商用作下一位的 carry。',0x019f:'保存进位。'},
 'c6cal':{0x00fb:'测试年份最低两位：与 3 按位与，判断是否被 4 整除。'}
}
for group,name in [('04_table','c4glob'),('04_table','c4local'),('05_fibonacci','c5fib'),('06_calendar','c6cal')]:
 p=ROOT/'evidence'/group/(name+'.dis.txt');s=p.read_text()
 out=['; 实际 WDIS 反汇编 + 中文注释。编译：wcc -0 -ms -bt=dos -od -d1。',
      '; 左侧偏移相对于 OMF 的 _TEXT；外部 CALL/数据符号尚需链接重定位。',
      '; .debug.txt 是最终 EXE 的 DEBUG 反汇编；不能将对象中的 E8 00 00 当最终地址。','']
 for line in s.splitlines():
  if line.startswith('Module:'):line='Module: src/'+group+'/'+('check9.c' if group=='04_table' else 'fib100.c' if group=='05_fibonacci' else 'calendar.c')
  m=re.match(r'^([0-9A-F]{4})  (?:[0-9A-F]{2} )+\s+(\w+)\s*(.*)',line)
  if m:
   addr=int(m[1],16);op=m[2];arg=m[3];note=special[name].get(addr)
   if not note:
    if op=='call':
     if '__STK' in arg:note='编译器插入的栈空间检查，属于运行库机制。'
     elif 'fib_pair_' in arg:note='调用递归数对过程，使用寄存器传参；返回后继续当前层计算。'
     elif any(w in arg for w in ['leap_','month_days_','first_day_']):note='调用按逻辑封装的日历辅助函数。'
     else:note='调用函数/运行库；链接器最终填写相对位移。'
    elif op=='push':note='压入参数、临时值或保存寄存器；SP 减 2。'
    elif op=='pop':note='恢复保存值；SP 加 2。'
    elif op=='ret':note='弹出 16 位返回 IP，回到同一代码段的调用者。'
    elif op=='mov' and arg=='bp,sp':note='建立 BP 栈帧；局部变量及参数以固定偏移访问。'
    elif op=='mov' and arg=='sp,bp':note='释放当前函数的局部变量栈空间。'
    elif op=='sub' and arg.startswith('sp,'):note='为当前函数分配局部变量栈空间。'
    elif op in ['mul','imul']:note='产生乘积；MUL 按无符号解释，IMUL 按有符号解释。'
    elif op=='div':note='无符号除法：DX:AX / 操作数 -> 商 AX、余数 DX。'
    elif op=='cmp':note='只设置标志，不保存减法结果；供后面的条件跳转使用。'
    elif op in ['je','jne','ja','jae','jb','jbe','jl','jle','jg','jge']:note='根据标志选择分支；JA/JB 系列按无符号数比较。'
    elif op=='jmp':note='无条件回跳或跨过另一分支；相对位移从下一条指令计算。'
   if note:line+=' ; '+note
  out.append(line)
 (p.parent/(name+'.annotated.txt')).write_text('\n'.join(out)+'\n',encoding='utf-8')
print('Annotated four C disassemblies.')
