# 第 7 次作业：多模块月历、过程调用与宏

姓名：丁子峻  
学号：2454357  
整理日期：2026-11-25  
环境：8086 指令、16 位 DOS EXE、DOSBox-X 2026.10.01、Open Watcom MASM 兼容模式。

## 四个可独立汇编的源模块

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

|观察点|CS:IP|SP|AX|
|---|---|---|---|
|远 CALL CalcMonth 前|0F12:0011|1100|07EA|
|t 进入不同 CS 的 CalcMonth|0F2E:0000|10FC|07EA|
|RETF 前|0F2E:0058|10FC|0000|
|RETF 后|0F12:0016|1100|0000|
|跨文件近 CALL PrintCalendar 前|0F12:001D|1100|0000|
|t 进入同 CS 的 PrintCalendar|0F12:0080|10FE|0000|
|PrintCalendar 返回后|0F12:0020|1100|001E|

远调用 `0F12:0011 9A00002E0F` 的返回栈字为 `0016H,0F12H`；近调用 `0F12:001D E86000` 只保存返回 IP=0020H，栈顶字节为 `20 00`。两次返回后的 SP 都回到 1100H。实际原始栈转储与寄存器见 [calmod.debug.txt](../evidence/07_modules/calmod.debug.txt)，脚本见 [CALMOD.DBG](../debug/07_modules/CALMOD.DBG)。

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

```text
Please input year (1900-2099): 
Please input month (1-12): 
2026 November
Su Mo Tu We Th Fr Sa
 1  2  3  4  5  6  7
 8  9 10 11 12 13 14
15 16 17 18 19 20 21
22 23 24 25 26 27 28
29 30
```

本次实际 DOS 自动测试 **2412/2412 通过**。详细输入、状态码和输出校验值见 [tests.json](../evidence/07_modules/tests.json)。

CALMOD 覆盖全部 2400 个月份与非法输入；使用与作业 6 相同的独立 Python 日历作为 oracle。作业 7 的 C 功能对照沿用作业 6 已验证的 calendar.c；本次新增要求的多文件链接与宏由上述四个汇编模块完成。

## 学习心得参考

把程序拆文件之后，最容易忽视的是链接而非算法：符号要有唯一的定义，其他模块必须声明匹配的 BYTE/WORD/NEAR/FAR 类型；同名 PUBLIC 段是否合并会影响最终 CS。观察 E8、9A、C3、CB 以及栈顶保存内容，比根据文件名猜调用类型更可靠。宏适合统一短小固定操作，复杂逻辑仍用接口清楚的过程。

## 构建、运行与重做调试

在仓库根目录执行：

```powershell
python scripts/build_4_7.py
python scripts/verify_4_7.py
python scripts/debug_4_7.py
python scripts/annotate_4_7.py
```

双击 `Start-DOS.cmd` 后在 DOSBox-X 内运行本作业程序。DEBUG 命令脚本已复制到交互目录，可通过 `Z:\DOS\DEBUG.EXE 程序.EXE < 对应.DBG` 重做；`debug_4_7.py` 会依据实际链接映射重新生成断点地址，重新构建后不应照抄旧 IP。

DEBUG 基本步骤：先 `u` 查看机器码及 IP，再 `g 断点偏移` 执行到目标指令，`t` 跟入 CALL，`p` 整体执行 CALL，`r` 看寄存器，`d ss:sp l 10` 看栈顶，最后 `g` 运行完成，`q` 退出。`g 地址` 是运行到断点，`g=地址` 是另设起点，二者不能混淆。段地址由加载位置决定，下面记录只代表本次实际运行。

自动调试第 5～7 次作业时，先执行 DS 初始化，再用 `e`、`r` 固定 n 或年月及调用点，专门观察 CALL/RET；键盘输入路径另由实际 DOS 输入重定向测试覆盖。DEBUG 与被调试程序不能简单共用同一输入脚本来读取数字，所以没有把手填的输出当成调试记录。

