# 第 4 次作业：九九乘法表纠错与过程调用

姓名：丁子峻  
学号：2454357  
整理日期：2026-11-25  
环境：8086 指令、16 位 DOS EXE、DOSBox-X 2026.10.01、Open Watcom MASM 兼容模式。

## 需求与实现

- 数据与题目逐字一致，9 行、每行 9 个 DB 字节，按行存放。
- `BX` 为行号、`DI` 为列号，均从 1 开始；`DS:SI` 指向当前元素。
- 用 `MUL DL` 计算 `AL*DL -> AX`，比较内存中的原值与乘积。
- 外层 9 行和内层 9 列都使用 `LOOP`；内层开始前 PUSH CX，行结束 POP CX。
- 不匹配时 `CALL ReportError`；该过程实际使用主过程的 AX/BX/CX/DX/SI/DI，并逐一 PUSH/POP 保存恢复。

数组地址公式：`table + (row-1)*9 + (col-1)`。本程序每检查一项将 SI 加 1，避免把行列号直接误当地址。

源码：[check9.asm](../src/04_table/check9.asm)；C 对照：[check9.c](../src/04_table/check9.c)。

## 检查结果

五处错误是 `(1,1):7→1`、`(2,3):7→6`、`(4,5):7→20`、`(6,6):7→36`、`(8,8):7→64`。本作业定位并报告错误，不改写题目的原始数组。

```text
row col actual expected
1 1 7 1
2 3 7 6
4 5 7 20
6 6 7 36
8 8 7 64
Errors = 5
```

## 真实 DEBUG 过程

```text
u cs:001d 002a
g 0027
r
d ss:sp l 10
t
r
d ss:sp l 10
g cs:007b
r
d ss:sp l 10
t
r
g 0027
r
p
r
g
q
```

|观察点|CS:IP|SP|AX|
|---|---|---|---|
|第一处错误 CALL 前|0E02:0027|0FFE|0001|
|t 跟入，尚未执行保存寄存器|0E02:004B|0FFC|0001|
|保存值已恢复，RET 前|0E02:007B|0FFC|0001|
|t 执行 RET 后|0E02:002A|0FFE|0001|
|第二处错误 CALL 前|0E02:0027|0FFE|0006|
|p 整体执行 CALL 后|0E02:002A|0FFE|0006|

栈顶的 `2A 00` 是返回 IP=002AH；CALL 后 SP 从 0FFEH 变成 0FFCH。这里 0FFEH 而非 1000H，是因为外层 CX 已先压栈。ReportError 返回后 AX/BX/CX/DX/SI/DI 均与调用前一致。第二次用 P 执行整个过程，SP 直接恢复到原值。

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

本次实际 DOS 自动测试 **86/86 通过**。详细输入、状态码和输出校验值见 [tests.json](../evidence/04_table/tests.json)。

除题目数据及两个 C 版本外，还将实际 EXE 的表数据分别改成全正确、全部错误，以及 81 个“仅一处错误”的表再运行。变体只保存在忽略的 `.local/` 测试目录，正式 EXE 保持题目给定的五处错误。

## 学习心得参考

这次调试说明“输出看起来正确”和“过程遵守寄存器约定”是两个检查点。保存外层 CX 解决双循环计数问题，保存过程内会改写的寄存器解决调用后状态问题；二者不能互相替代。先用 U 找到 CALL 的真实 IP，再用 T/P 比较，比盲目连续单步更容易看清返回地址与栈平衡。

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

