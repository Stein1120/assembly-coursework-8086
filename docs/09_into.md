# 作业 9 · 重写溢出中断服务程序

丁子峻　2454357　｜　汇编语言及系统程序设计　｜　2026-12-24

在已配置工具链的仓库根目录执行 `python scripts/build_8_9.py` 重建本批程序，执行 `python scripts/verify_8_9.py` 复核运行结果与 DEBUG 记录。

在 DOSBox-X 中输入 `overflow` 查看四组演示。也可以用 `overflow 32767 1` 或 `overflow -1 1` 单独试算。操作数范围是 −32768 到 32767，参数格式或范围错误返回 1。一次正确识别并报告的溢出属于演示成功，程序返回 0。

## 先看四组结果

| 运算 | AX（十六进制） | CF | OF | 进入 4 号中断的次数 | 结论 |
|---|---|---:|---:|---:|---|
| 123 + 456 | 0243 | 0 | 0 | 0 | 579 |
| 32767 + 1 | 8000 | 0 | 1 | 1 | 正向溢出 |
| −1 + 1 | 0000 | 1 | 0 | 0 | 有符号结果为 0 |
| −32768 + (−1) | 7FFF | 1 | 1 | 1 | 负向溢出 |

[实际输出](../evidence/09_into/overflow.run.txt)中，CF 描述无符号加法是否向第 17 位进位，OF 描述有符号和能否用 16 位补码表示。比如 FFFFh 加 1 有进位，但按补码理解，−1 加 1 恰好为零。

## 从 C 到中断服务程序

[源文件](../src/09_into/overflow.c)用 Open Watcom 的 16 位小内存模型编译。`strtol` 先按长整数解析并检查范围。为避免在 C 表达式里先发生有符号溢出，把加法放在 `__asm` 块中。

1. `_dos_getvect(4)` 保存旧向量，清零 `volatile` 计数器 hits，再用 `_dos_setvect` 安装 `on_overflow`。
2. 在同一内联汇编块内执行 `ADD`，紧接 `INTO`。OF=1 时进入 4 号服务程序，OF=0 时继续执行。检测路径不使用 JO 或 JNO。
3. `__interrupt __far` 处理程序只递增 hits，编译器生成寄存器保护、数据段设置和 `IRET`。没有在中断内部调用 printf 或 DOS 输出服务。
4. 返回后立即用 `PUSHF` 保存标志，并保存 AX。主程序恢复旧向量并回读核对，然后根据 hits 报错或输出结果。提取 OF 只用于展示与交叉检查。

[实际目标文件反汇编](../evidence/09_into/overflow.dis.txt)与[最终 EXE 的 DEBUG 记录](../evidence/09_into/int4.debug.txt)中，地址相差本模块的装入偏移 0010h。下表按本次 EXE 的 IP 注释关键指令。

| IP | 机器码 | 指令及作用 |
|---|---|---|
| 0050 | 03 86 FC FF | `ADD AX,[BP-4]`，对两个 16 位操作数求和 |
| 0054 | CE | `INTO`，直接利用刚刚产生的 OF |
| 0010 | 50 | 服务程序入口，先保存 AX |
| 0028 | FF 06 6C 04 | `INC WORD PTR [046C]`，更新 hits |
| 003A | CF | `IRET`，弹出返回 IP、CS 和原标志 |
| 0055 | 9C | `PUSHF`，两条路径在此汇合，保存加法标志 |

## DEBUG 调试过程

在独立的 DOSBox-X 会话中运行以下命令。脚本中的地址适用于本次构建。手工调试时，让程序执行到恢复旧向量后再退出调试器。

```text
Z:\DOS\DEBUG.EXE OVERFLOW.EXE 32767 1 < INT4.DBG > INT4.LOG
Z:\DOS\DEBUG.EXE OVERFLOW.EXE -1 1 < CARRY.DBG > CARRY.LOG
```

[溢出脚本](../debug/09_into/INT4.DBG)先用 `U 10 5D` 找到关键 IP。实模式下每个向量占 4 字节，4 号向量在 `0000:0010`。三次 `D 0:10 L 4` 读出的地址依次为 `0070:000E`、`0E02:0010`、`0070:000E`，证实安装和恢复。旧向量和程序段值取决于运行环境。

| 断点 | CS:IP | SP | 观察 |
|---|---|---|---|
| G 54 | 0E02:0054 | 154A | AX=8000，OV、NC |
| G 10 | 0E02:0010 | 1544 | 进入服务程序，栈增加 6 字节 |
| G 3A | 0E02:003A | 1544 | 软件保存的寄存器已恢复，下一条为 IRET |
| G 55 | 0E02:0055 | 154A | 返回 INTO 下一条指令，OF 仍为 1 |
| G B7 | 0E02:00B7 | 155C | 已执行恢复向量的库调用 |

入口处 `D SS:SP L 6` 得 `55 00 02 0E 96 FA`。按小端序依次还原出 IP=0055、CS=0E02、FLAGS=FA96，FLAGS 的第 11 位为 1。[仅进位脚本](../debug/09_into/CARRY.DBG)的[实测记录](../evidence/09_into/carry.debug.txt)中，IP 从 0054 到 0055，SP 保持 154A，标志为 NV、CY，hits 为 0。

## 除法错误与加法溢出的区别

| 层次 | 整数除零 | 整数加法溢出 |
|---|---|---|
| 8086 硬件 | `DIV` 或 `IDIV` 的除数为零或商放不下时触发 0 号中断 | `ADD` 设置标志。执行 `INTO` 且 OF=1 才触发 4 号中断 |
| 系统 | DOS 实模式按向量表进入处理程序。Linux 上整数除零可向进程发送 SIGFPE | DOS 本实验通过向量 4 进入自定义服务程序。仅设置 OF 不会自行通知系统 |
| C | 整数除零是未定义行为 | 有符号结果超出类型范围是未定义行为（UB），无符号运算按模回绕 |
| Java | 整数除零抛出 ArithmeticException | 普通 int、long 相加保留低位 |
| Python | 整数除零引发 ZeroDivisionError | 内置 int 支持任意精度，受可用内存限制 |

硬件部分参考 [INTO](https://www.felixcloutier.com/x86/intn:into:int3:int1) 与 [DIV](https://www.felixcloutier.com/x86/div)，系统示例见 [Linux 的整数除零信号](https://man7.org/linux/man-pages/man2/sigaction.2.html)。语言规则见 [C11 草案第 6.5 和 6.5.5 节](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf)、[Java 语言规范第 15 章](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html)、[Python 数值类型](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)与 [ZeroDivisionError](https://docs.python.org/3/library/exceptions.html#ZeroDivisionError)。

## 验证与学习心得参考

[181 项检查](../evidence/09_into/tests.json)覆盖一次默认演示、81 组边界组合、80 组固定种子的随机输入、10 组非法参数以及 9 个 DEBUG 检查点。测试脚本用 Python 整数独立计算结果，逐行比对 AX、CF、OF、hits 和报告内容。

关键的一步是观察 `IRET` 前后的标志变化。中断服务程序里的 `INC` 也会改变 OF，但原标志已经保存在栈里，所以返回时还能读到加法产生的 OF。对照 `-1 + 1` 的结果，就能理解为什么只看进位会把合法的有符号加法误报为溢出。
