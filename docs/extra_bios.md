# 课堂作业 · BIOS 键盘与显示中断

丁子峻　2454357　｜　汇编语言及系统程序设计　｜　2026-12-24

在已配置工具链的仓库根目录执行 `python scripts/build_8_9.py` 重建本批程序，执行 `python scripts/verify_8_9.py` 复核运行结果与 DEBUG 记录。

在 DOSBox-X 中运行 `biokeys`，直接输入字符。按回车换行，按下左 Shift 或右 Shift 即退出，无需再按其他键。[源程序](../src/extra_bios/biokeys.asm)与[完整反汇编](../evidence/extra_bios/biokeys.dis.txt)均可核对。

## 为什么先查状态

单独按下 Shift 通常不会产生可供字符读取的键值。如果先用阻塞读取，程序可能一直等在读键操作上。循环按以下顺序执行。

| 顺序 | 调用 | 处理 |
|---|---|---|
| 1 | INT 16h，AH=02h | 检查 AL 的低两位。位 0 为右 Shift，位 1 为左 Shift，任一置位就退出 |
| 2 | INT 16h，AH=01h | ZF=1 表示缓冲区为空，立即回到第一步 |
| 3 | INT 16h，AH=00h | 取出一个键，AH 是扫描码，AL 是字符。AL=0 的功能键只取出，不显示 |
| 4 | INT 10h，AH=0Eh | 在当前活动页回显 AL。回车先输出 0Dh，再输出 0Ah |

入口通过 `INT 10h/AH=0Fh` 取得显示页 BH。退出时输出换行，再用 `RETF` 取出预先压栈的偏移 0000 和 PSP 段值，转到 DOS 程序段前缀的 `INT 20h` 终止入口。键盘和屏幕 I/O 都通过 BIOS 完成，程序没有调用 INT 21h。DOS 的 INT 21h 提供文件、设备、标准输入输出等系统服务，标准输入可被重定向。这里直接查 BIOS 键盘状态，因此用文本文件重定向不能模拟 Shift。

参考 [BIOS Shift 状态位](https://fd.lod.bz/rbil/interrup/bios/1602.html)、[键盘缓冲区检查](https://fd.lod.bz/rbil/interrup/bios/1601.html)和 [DOS 终止入口](https://fd.lod.bz/rbil/interrup/dos_kernel/20.html)。

## DEBUG 调试记录

`U 0 3B` 可见 `000A` 为循环入口、`0016` 为缓冲区为空时的条件跳转、`002A` 为回显位置、`0030` 为退出分支。以下测试在独立 DOSBox-X 会话里通过 DEBUG 的 `E` 命令设置 BIOS 数据区，程序仍实际执行 INT 16h 和 INT 10h。测试没有使用实体键盘。

| 命令文件 | 输入与观测 | 实测记录 |
|---|---|---|
| [LEFT.DBG](../debug/extra_bios/LEFT.DBG) | 保留 Ctrl 状态，注入 a、F1、5、回车、z。两行显存分别以 `a5` 和 `z` 开头。设置左 Shift 后 AL=02h | [左 Shift](../evidence/extra_bios/left.debug.txt) |
| [RIGHT.DBG](../debug/extra_bios/RIGHT.DBG) | 缓冲区为空，IP=0016，ZF=1。用 `T` 回到 000A。再置右 Shift，AL=01h 即退出 | [右 Shift](../evidence/extra_bios/right.debug.txt) |
| [BOTH.DBG](../debug/extra_bios/BOTH.DBG) | 两侧同时置位，AL=03h，也到达 0030 | [双 Shift](../evidence/extra_bios/both.debug.txt) |

复现时在新开的 DOSBox-X 中先执行 `CLS`，再执行 `Z:\DOS\DEBUG.EXE BIOKEYS.EXE < LEFT.DBG > LEFT.LOG`。脚本改动的是模拟器内的键盘队列和状态字节，建议用单独的模拟器会话。日常使用直接运行 `biokeys` 即可。

退出前 `D SS:SP L 4` 读到 `00 00 F2 0D`，对应 `0DF2:0000`，段值与入口 DS 相同。三次运行均正常结束。[13 项检查](../evidence/extra_bios/tests.json)还包含对最终 EXE 的 `CD 21` 机器码扫描。

## 学习心得参考

判断一个键是否被按下和读取一个字符是两件事。空队列时的那条跳转决定了程序能否继续看到 Shift。把队列清空再单步，能直接看出程序为什么不会卡在等字符的位置。
