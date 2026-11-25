"""Build Markdown reports from verified outputs, maps and actual DEBUG snapshots."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs';DOC.mkdir(exist_ok=True)
debug=json.loads((ROOT/'evidence/debug-4-7.json').read_text())
def head(n,title):return f'# 第 {n} 次作业：{title}\n\n姓名：丁子峻  \n学号：2454357  \n整理日期：2026-11-25  \n环境：8086 指令、16 位 DOS EXE、DOSBox-X 2026.10.01、Open Watcom MASM 兼容模式。\n\n'
def code(s,lang='text'):return f'```{lang}\n{s.rstrip()}\n```\n\n'
def read(p):return (ROOT/p).read_text().strip()
def states(name,labels):
 out='|观察点|CS:IP|SP|AX|\n|---|---|---|---|\n'
 for label,r in zip(labels,debug[name]['register_snapshots']):out+=f'|{label}|{r["CS"]:04X}:{r["IP"]:04X}|{r["SP"]:04X}|{r["AX"]:04X}|\n'
 return out+'\n'
def checked(group):
 s=json.loads((ROOT/'evidence'/group/'tests.json').read_text())['summary']
 assert s['failed']==0
 return f'本次实际 DOS 自动测试 **{s["passed"]}/{s["total"]} 通过**。详细输入、状态码和输出校验值见 [tests.json](../evidence/{group}/tests.json)。\n\n'
common='''## 构建、运行与重做调试

在仓库根目录执行：

```powershell
python scripts/build_4_7.py
python scripts/verify_4_7.py
python scripts/debug_4_7.py
python scripts/annotate_4_7.py
```

双击 `Start-DOS.cmd` 后在 DOSBox-X 内运行本作业程序。DEBUG 命令脚本已复制到交互目录，可通过 `Z:\\DOS\\DEBUG.EXE 程序.EXE < 对应.DBG` 重做；`debug_4_7.py` 会依据实际链接映射重新生成断点地址，重新构建后不应照抄旧 IP。

DEBUG 基本步骤：先 `u` 查看机器码及 IP，再 `g 断点偏移` 执行到目标指令，`t` 跟入 CALL，`p` 整体执行 CALL，`r` 看寄存器，`d ss:sp l 10` 看栈顶，最后 `g` 运行完成，`q` 退出。`g 地址` 是运行到断点，`g=地址` 是另设起点，二者不能混淆。段地址由加载位置决定，下面记录只代表本次实际运行。

自动调试第 5～7 次作业时，先执行 DS 初始化，再用 `e`、`r` 固定 n 或年月及调用点，专门观察 CALL/RET；键盘输入路径另由实际 DOS 输入重定向测试覆盖。DEBUG 与被调试程序不能简单共用同一输入脚本来读取数字，所以没有把手填的输出当成调试记录。

'''

s=head(4,'九九乘法表纠错与过程调用')
s+='''## 需求与实现

- 数据与题目逐字一致，9 行、每行 9 个 DB 字节，按行存放。
- `BX` 为行号、`DI` 为列号，均从 1 开始；`DS:SI` 指向当前元素。
- 用 `MUL DL` 计算 `AL*DL -> AX`，比较内存中的原值与乘积。
- 外层 9 行和内层 9 列都使用 `LOOP`；内层开始前 PUSH CX，行结束 POP CX。
- 不匹配时 `CALL ReportError`；该过程实际使用主过程的 AX/BX/CX/DX/SI/DI，并逐一 PUSH/POP 保存恢复。

数组地址公式：`table + (row-1)*9 + (col-1)`。本程序每检查一项将 SI 加 1，避免把行列号直接误当地址。

源码：[check9.asm](../src/04_table/check9.asm)；C 对照：[check9.c](../src/04_table/check9.c)。

## 检查结果

五处错误是 `(1,1):7→1`、`(2,3):7→6`、`(4,5):7→20`、`(6,6):7→36`、`(8,8):7→64`。本作业定位并报告错误，不改写题目的原始数组。

'''+code(read('evidence/04_table/check9.run.txt'))
s+='## 真实 DEBUG 过程\n\n'+code(read('debug/04_table/CHECK9.DBG'))
s+=states('check9',['第一处错误 CALL 前','t 跟入，尚未执行保存寄存器','保存值已恢复，RET 前','t 执行 RET 后','第二处错误 CALL 前','p 整体执行 CALL 后'])
s+='''栈顶的 `2A 00` 是返回 IP=002AH；CALL 后 SP 从 0FFEH 变成 0FFCH。这里 0FFEH 而非 1000H，是因为外层 CX 已先压栈。ReportError 返回后 AX/BX/CX/DX/SI/DI 均与调用前一致。第二次用 P 执行整个过程，SP 直接恢复到原值。

完整记录：[check9.debug.txt](../evidence/04_table/check9.debug.txt)。机器码中 `F6 E2` 是 MUL DL，`E8 21 00` 是同段近 CALL，`C3` 是近 RET；不能把栈中的返回 IP 当成业务数据。

## C：全局数组与局部数组的真实差异

同一份 C 用 `-dLOCAL_TABLE` 再编译一次。两份 EXE 都运行并核对了相同输出。

|项目|全局 table|自动局部 table|
|---|---|---|
|栈帧分配|`sub sp,0008H`|`sub sp,005AH`（90 字节）|
|数组位置|DGROUP 内全局 `_table`，默认 DS|SS:[BP-90]，含 BP 的寻址默认 SS|
|读取示例|`mov al,_table-1[bx]`|`mov al,-5BH[bp+si]`|
|初始化|可执行文件数据区中的初值|先把 ES 设为 SS，REP MOVSW 复制 80 字节，再 MOVSB 复制第 81 字节|
|生命周期|整个程序运行期间|当前函数调用期间|

局部数组有初始化模板，并不代表运行时数组也在全局数据区；需同时查看复制过程和 BP 寻址。

逐条注释：[全局](../evidence/04_table/c4glob.annotated.txt)、[局部](../evidence/04_table/c4local.annotated.txt)；最终 EXE 反汇编：[全局 DEBUG](../evidence/04_table/c4glob.debug.txt)、[局部 DEBUG](../evidence/04_table/c4local.debug.txt)。对象文件里的外部 CALL 还未重定位，最终地址应以 EXE 记录为准。

## 核查

'''+checked('04_table')
s+='''除题目数据及两个 C 版本外，还将实际 EXE 的表数据分别改成全正确、全部错误，以及 81 个“仅一处错误”的表再运行。变体只保存在忽略的 `.local/` 测试目录，正式 EXE 保持题目给定的五处错误。

## 学习心得参考

这次调试说明“输出看起来正确”和“过程遵守寄存器约定”是两个检查点。保存外层 CX 解决双循环计数问题，保存过程内会改写的寄存器解决调用后状态问题；二者不能互相替代。先用 U 找到 CALL 的真实 IP，再用 T/P 比较，比盲目连续单步更容易看清返回地址与栈平衡。

'''+common
(DOC/'04_table.md').write_text(s,encoding='utf-8')

s=head(5,'递归 Fibonacci 与栈空间')
s+='''## 需求与实现

输入 `1<=n<=100`，以 F(0)=0、F(1)=1 定义输出 F(n)。汇编源码：[fib100.asm](../src/05_fibonacci/fib100.asm)；C：[fib100.c](../src/05_fibonacci/fib100.c)。

F(24)=46368 已接近 16 位无符号范围，F(25)=75025 超出；F(100) 为 21 位，甚至超出 64 位无符号整数。不能只用 AX 累加，也不能默默溢出。正式程序用两个 21 字节数组，各字节保存一个十进制数字，低位在前。

`Fib(n)` 真正 CALL 自身一次得到 `(a,b)=(F(n-1),F(n-2))`，再在递归返回阶段执行 `(a,b)=(a+b,a)`。内部 n=0 的基态为 `(0,1)`，于是第一次返回得到 `(1,0)`，与 F(1)、F(0) 一致。每层先保存 BP/AX/BX/CX/DX/SI，返回时恢复；进位用 BL，旧 a 的当前位用 DL。

这仍是递归实现，但没有采用会重复计算大量子问题的双分支朴素递归。递归深度 O(n)，数位运算 O(21n)。两个结果数组共享，接口不具备重入性；本作业单次计算使用该约定。

## 结果

'''+code(read('evidence/05_fibonacci/fib100.run.txt'))
s+='''## 栈空间估算与初始化

`.stack 1000H`，链接器显式配置 4096 字节。每层的近 CALL 返回 IP 占 2 字节，6 次 PUSH 占 12 字节，稳态合计 **14 字节/层**。n=100 包含 n=0 的基态，共 101 层，递归主体最深占 **1414 字节**；进入递归前的输入过程已经返回，十进制打印在递归全部返回后才进行。预留 4096 字节可容纳本程序调用及中断额外开销，全部 n=1..100 已实测。

C 版本由编译器建立更大的栈帧并插入 __STK 检查，不能把汇编的 14 字节直接套给 C。C 版本同样用 4096 字节栈，输入 1..100 均实际通过。

## 真实单步记录（n=3）

'''+states('fib100',['主调 Fib 前','t 进入 Fib，返回 IP 已压栈','第一层保存完 6 个寄存器，准备递归','t 进入下一层 Fib','基态已恢复寄存器，RET 前','RET 回到上一层 fib_after','全部递归返回到主调 fib_done'])
s+='''由 1000H→0FFEH 可以直接看到 CALL 的 2 字节返回地址；到 0FF2H 时，第一层额外保存 12 字节。基态 RET 后 0FD4H→0FD6H，最后主过程的 SP 恢复为 1000H。CALL 对应 E8，RET 对应 C3。

完整 [DEBUG 脚本](../debug/05_fibonacci/FIB100.DBG)、[原始记录](../evidence/05_fibonacci/fib100.debug.txt)。脚本固定 AX=3、number=3 并跳到 fib_call 观察递归；真实输入路径由自动测试覆盖。

## C 反汇编分析

`fib_pair_` 的参数 n、a、b 由 AX、DX、BX 传入。目标文件 0148H 的 DEC AX 后，0149H 的 `CALL fib_pair_` 是实际递归指令；返回后才开始当前层的数位加法。DIV 10 的余数保存在数组中，商成为下一位进位。

函数序言建立 BP 栈帧并保存参数，函数尾部恢复 SP/BP 和寄存器。完整逐条注释：[c5fib.annotated.txt](../evidence/05_fibonacci/c5fib.annotated.txt)；最终 EXE 主函数反汇编：[c5fib.debug.txt](../evidence/05_fibonacci/c5fib.debug.txt)。

## 核查

'''+checked('05_fibonacci')
s+='''汇编与 C 都覆盖 n=1..100，并与 Python 任意精度整数独立计算的结果比较。另检查空输入、EOF、0、101、超长数字、负号、字母及首尾空格，非法输入状态码为 1。

## 学习心得参考

递归作业需要同时考虑数值表示、算法计算量、调用深度。只增加栈空间不能修复整数溢出，只换大整数也不能消除朴素递归的指数级重复计算。用“返回相邻数对”的接口既保留递归 CALL/RET，又能明确计算每层保存多少字节。

'''+common
(DOC/'05_fibonacci.md').write_text(s,encoding='utf-8')

s=head(6,'输入年月输出月历，两个代码段')
s+='''## 需求与程序结构

[calendar.asm](../src/06_calendar/calendar.asm) 是一个源文件，明确声明 MAINCODE 与 CALCCODE 两个代码段。MAINCODE 负责输入输出和主调；CALCCODE 封装 CalcMonth、MonthDays、IsLeap。主过程通过远 CALL 调用 CalcMonth，后者以 RETF 返回。DATASEG 和 STACKSEG 分开声明。

- 键盘输入年份 1900..2099 和月份 1..12，逐行验证范围。
- 星期从 Sunday=0 开始，1900-01-01 作为 Monday=1 的基准。
- 闰年采用 `y%4==0 && (y%100!=0 || y%400==0)`；1900 非闰，2000 为闰。
- 累计前面年份的星期增量及本年前面月份的天数，再模 7；不把接近 73000 的总天数放进 16 位 WORD，避免溢出。
- 输出字段宽 2，列之间一个空格，末列或月末换行。

## 三种传参方式的实际应用

|方式|程序中位置|优点|代价|
|---|---|---|---|
|寄存器|CalcMonth 输入 AX=year、DX=month，输出 AX=weekday、BX=days|快，调用处简明|要约定哪些寄存器是返回值、哪些保留|
|数据段共享|PrintCalendar 从 year/month/weekday/ndays 取值|参数多时易组织|与全局状态耦合，不易重入|
|栈|PUSH day；CALL PrintDay；[BP+4] 取参数，RET 2 清理|支持多层调用和固定偏移|必须统一参数次序和清栈责任|

CalcMonth 的 BX 是返回值，调用者不能把旧 BX 当作保留值；PrintDay 的 BP+2 是近返回 IP，BP+4 才是参数。若过程改为 FAR，该偏移必须重新计算。

## 本次实际输出

'''+code(read('evidence/06_calendar/calendar.run.txt'))
s+='## 真实远调用与返回\n\n'+states('calendar',['远 CALL 前','t 进入 CALCCODE','RETF 前，过程保存值已恢复','t 执行 RETF 后'])
s+='''CALL 前的 SP=1100H 是本次链接布局下的初始栈顶，不能误以为有效栈只有 1100H 字节；栈实际分配为 1000H 字节，栈底也有布局偏移。

主调 0F12:0011 的指令为 `9A 00 00 2C 0F`，即 CALL 0F2C:0000。执行后 SP 减 4，栈顶低地址依次保存返回 IP=0016H、原 CS=0F12H，字节顺序为 `16 00 12 0F`。0058H 的 CB 是 RETF，先弹回 IP，再弹回 CS。

完整 [calendar.debug.txt](../evidence/06_calendar/calendar.debug.txt)、[脚本](../debug/06_calendar/CALENDAR.DBG)、[链接映射](../evidence/06_calendar/calendar.map.txt)。段地址会随 DEBUG 加载位置变化。

链接使用 `OPTION PACKCODE=0`，避免 WLINK 默认把逻辑代码段合并到同一个物理段；这保证本次观察到 CS 实际切换。该行为见 [Open Watcom 官方链接手册的 PACKCODE 说明](https://open-watcom.github.io/open-watcom-v2-wikidocs/lguide.html)。

## 短跳、近跳、远跳与距离超限

|形式|8086 典型机器码|修改对象/要点|
|---|---|---|
|短 JMP|EB rel8|同段，按下一条 IP 加有符号 8 位位移|
|条件 Jcc|70..7F rel8|8086 只有短条件跳转，位移为 -128..127；整个指令通常 2 字节|
|近 JMP|E9 rel16|同段，只改变 IP；位移是 16 位|
|远 JMP|EA off16 seg16|同时装入 IP 与 CS，不保存返回地址|
|近 CALL|E8 rel16|先压入返回 IP；与 JMP 不同|
|远 CALL|9A off16 seg16|先压原 CS 再压返回 IP；栈顶先看到 IP|

位移从**下一条指令**计算。8086 上条件目标太远时，可用反条件短跳越过一条近 JMP，例如：

```asm
; Original intent: JZ far_away (same code segment, beyond rel8)
jnz short continue_here
jmp near ptr far_away
continue_here:
```

如果目标在别的代码段，使用显式 FAR JMP/CALL，并正确处理 DS 和返回类型。CALL 必须与相应的 RET/RETF 匹配。不同源文件不是远调用的充分条件，最终以链接后的段布局为准。

## C 对照与核查

[calendar.c](../src/06_calendar/calendar.c) 实现相同输入输出功能。反汇编中 leap 的模 4 检查被编译成 TEST 低两位；取模/除法、条件分支、函数调用都能在 [带注释反汇编](../evidence/06_calendar/c6cal.annotated.txt) 查到。最终 EXE 的主函数反汇编见 [c6cal.debug.txt](../evidence/06_calendar/c6cal.debug.txt)。

'''+checked('06_calendar')
s+='''汇编和 C 均覆盖 1900..2099 的全部 2400 个月份，与 Python calendar 独立核对每行的星期位置、天数、空格和换行；另测试无效年月、空输入及 EOF。

## 学习心得参考

模块之间最先要写清楚的是接口与寄存器约定。日历看似只是打印数字，但正确性依赖世纪闰年、首日星期和行尾处理。调试段间调用时，除了 IP，还必须看 CS 和栈顶两个返回字；只有检查最终 EXE，才能确认链接器是否保留了预期的物理代码段。

'''+common
(DOC/'06_calendar.md').write_text(s,encoding='utf-8')

s=head(7,'多模块月历、过程调用与宏')
s+='''## 四个可独立汇编的源模块

|源文件|职责|对外接口|
|---|---|---|
|[calmain.asm](../src/07_modules/calmain.asm)|入口、数据定义、调用调度|PUBLIC year/month 等数据；调用外部过程|
|[calinput.asm](../src/07_modules/calinput.asm)|输入与范围验证|PUBLIC ReadInputs，近过程|
|[calcalc.asm](../src/07_modules/calcalc.asm)|星期、闰年、每月天数计算|PUBLIC CalcMonth，远过程|
|[calview.asm](../src/07_modules/calview.asm)|月历排版、栈参数 PrintDay、通用 I/O|PUBLIC PrintCalendar 等近过程|

另有 extern.inc 统一外部数据声明，macros.inc 定义 NEWLINE 和 EXIT_DOS。四个 ASM 各自生成 OBJ，再由 WLINK 一起链接成 CALMOD.EXE；不是把四个文件文本拼接后只汇编一次。共用 include 文件不计为第五个独立模块。

MAINCODE 在多个 OBJ 中使用同名 PUBLIC 段，链接后合并成同一代码段；CALCCODE 则通过 PACKCODE=0 保持独立物理段。

## 三种 CALL 情况与机器码

|情况|本作业实例|实际机器码/栈效果|
|---|---|---|
|同一源文件、同一段|作业4 ReportError；作业6 IsLeap 等|E8 rel16，返回 IP 占 2 字节，C3 返回|
|不同源文件、同一段|calmain → calview 的 PrintCalendar|仍是 E8 rel16；OBJ 中位移暂为 0，链接后填入；SP 减 2、CS 不变|
|不同代码段|calmain → calcalc 的 CalcMonth|9A off16 seg16；返回 IP+CS 占 4 字节，CB 返回|

源文件边界不改变 CPU 执行语义。EXTRN/PUBLIC 让链接器解析符号，决定近远的是过程类型和最终代码段，而不是“文件数量”。

## 本次实际跟踪

'''+states('calmod',['远 CALL CalcMonth 前','t 进入不同 CS 的 CalcMonth','RETF 前','RETF 后','跨文件近 CALL PrintCalendar 前','t 进入同 CS 的 PrintCalendar','PrintCalendar 返回后'])
s+='''远调用 `0F12:0011 9A00002E0F` 的返回栈字为 `0016H,0F12H`；近调用 `0F12:001D E86000` 只保存返回 IP=0020H，栈顶字节为 `20 00`。两次返回后的 SP 都回到 1100H。实际原始栈转储与寄存器见 [calmod.debug.txt](../evidence/07_modules/calmod.debug.txt)，脚本见 [CALMOD.DBG](../debug/07_modules/CALMOD.DBG)。

PrintDay 通过 `RET 2` 在弹出返回 IP 后再移除一个参数字；不要把额外清理参数的 2 字节误算成远返回保存的 CS。

## 宏与过程的区别

```asm
NEWLINE macro
 call PrintNewline
endm

EXIT_DOS macro status
 mov ax,4c00h+status
 int 21h
endm
```

calview.asm 用 NEWLINE 宏，calmain.asm 用 EXIT_DOS 0/1 宏。宏在汇编时展开，不是运行时的一个额外过程；NEWLINE 展开出来的 CALL 才在运行时压栈。EXIT_DOS 直接展开成 MOV/INT，不额外产生宏的返回地址。PUBLIC/EXTRN 管理链接符号，宏处理代码文本，职责不同。

可对照 [calmain.dis.txt](../evidence/07_modules/calmain.dis.txt) 和 [calview.dis.txt](../evidence/07_modules/calview.dis.txt) 查看实际展开结果。宏简单且只使用明确的实参/外部过程，没有额外改写未声明的寄存器。

## 功能结果与核查

'''+code(read('evidence/07_modules/calmod.run.txt'))+checked('07_modules')
s+='''CALMOD 覆盖全部 2400 个月份与非法输入；使用与作业 6 相同的独立 Python 日历作为 oracle。作业 7 的 C 功能对照沿用作业 6 已验证的 calendar.c；本次新增要求的多文件链接与宏由上述四个汇编模块完成。

## 学习心得参考

把程序拆文件之后，最容易忽视的是链接而非算法：符号要有唯一的定义，其他模块必须声明匹配的 BYTE/WORD/NEAR/FAR 类型；同名 PUBLIC 段是否合并会影响最终 CS。观察 E8、9A、C3、CB 以及栈顶保存内容，比根据文件名猜调用类型更可靠。宏适合统一短小固定操作，复杂逻辑仍用接口清楚的过程。

'''+common
(DOC/'07_modules.md').write_text(s,encoding='utf-8')
print('Generated four Markdown reports with actual DEBUG states and test counts.')
