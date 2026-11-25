# 第 6 次作业：输入年月输出月历，两个代码段

姓名：丁子峻  
学号：2454357  
整理日期：2026-11-25  
环境：8086 指令、16 位 DOS EXE、DOSBox-X 2026.10.01、Open Watcom MASM 兼容模式。

## 需求与程序结构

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

## 真实远调用与返回

|观察点|CS:IP|SP|AX|
|---|---|---|---|
|远 CALL 前|0F12:0011|1100|07EA|
|t 进入 CALCCODE|0F2C:0000|10FC|07EA|
|RETF 前，过程保存值已恢复|0F2C:0058|10FC|0000|
|t 执行 RETF 后|0F12:0016|1100|0000|

CALL 前的 SP=1100H 是本次链接布局下的初始栈顶，不能误以为有效栈只有 1100H 字节；栈实际分配为 1000H 字节，栈底也有布局偏移。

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

本次实际 DOS 自动测试 **4824/4824 通过**。详细输入、状态码和输出校验值见 [tests.json](../evidence/06_calendar/tests.json)。

汇编和 C 均覆盖 1900..2099 的全部 2400 个月份，与 Python calendar 独立核对每行的星期位置、天数、空格和换行；另测试无效年月、空输入及 EOF。

## 学习心得参考

模块之间最先要写清楚的是接口与寄存器约定。日历看似只是打印数字，但正确性依赖世纪闰年、首日星期和行尾处理。调试段间调用时，除了 IP，还必须看 CS 和栈顶两个返回字；只有检查最终 EXE，才能确认链接器是否保留了预期的物理代码段。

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

