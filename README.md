# 汇编语言作业 1-9

丁子峻　2454357　｜　8086 汇编语言及系统程序设计

第 1–9 次作业及进制转换、BIOS 中断两次课堂练习。使用 Open Watcom 构建 16 位 DOS EXE，在 DOSBox-X 中运行。

## 提交内容

| 作业 | 源码 | 可执行程序 | 文档与记录 |
|---|---|---|---|
| 1 Hello World | `src/01_hello/hello.asm`、`hellomov.asm` | `bin/hello.exe`、`hellomov.exe` | `reports/01_hello.pdf`，`debug/HELLO_E.DBG`、`HELLO_U.DBG`，`evidence/HELLO_*.TXT` |
| 2 ASCII 表 | `src/02_ascii/ascloop.asm`、`ascjcc.asm`、`ascii.c` | `bin/ascloop.exe`、`ascjcc.exe`、`asciic.exe` | `reports/02_ascii.pdf`，`evidence/asciic.annotated.txt`、`ASCIIC_U.TXT` |
| 3 求和 | `src/03_sum/sumreg.asm`、`sumdata.asm`、`sumstack.asm`、`suminput.asm`、`sum.c` | `bin/sumreg.exe`、`sumdata.exe`、`sumstack.exe`、`suminput.exe`、`sumc.exe` | `reports/03_sum.pdf`，`evidence/sumc.annotated.txt`、`SUMC_U.TXT` |
| 4 乘法表纠错 | `src/04_table/check9.asm`、`check9.c` | `bin/check9.exe`、`c4glob.exe`、`c4local.exe` | [作业4说明](docs/04_table.md)，`evidence/04_table/` |
| 5 递归 Fibonacci | `src/05_fibonacci/fib100.asm`、`fib100.c` | `bin/fib100.exe`、`c5fib.exe` | [作业5说明](docs/05_fibonacci.md)，`evidence/05_fibonacci/` |
| 6 两个代码段的月历 | `src/06_calendar/calendar.asm`、`calendar.c` | `bin/calendar.exe`、`c6cal.exe` | [作业6说明](docs/06_calendar.md)，`evidence/06_calendar/` |
| 7 四模块月历与宏 | `src/07_modules/` 下四个 ASM 及两个 INC | `bin/calmod.exe` | [作业7说明](docs/07_modules.md)，`evidence/07_modules/` |
| 8 工资计算 | [三个汇编模块](src/08_salary/) | `bin/salary.exe` | [工资表、除法与显存核对](docs/08_salary.md) |
| 9 溢出中断 | [C 与内联汇编](src/09_into/overflow.c) | `bin/overflow.exe` | [INTO、标志和中断栈](docs/09_into.md) |
| 课堂练习 · BIOS | [键盘与显示](src/extra_bios/biokeys.asm) | `bin/biokeys.exe` | [Shift 退出及回显](docs/extra_bios.md) |
| 课堂练习 · 进制转换 | `src/extra_conversion/hexdec.asm`、`dechex.asm` | `bin/hexdec.exe`、`dechex.exe` | 本文使用说明及 `evidence/test-results.json` |

`src/common/io.inc` 和 `io_data.inc` 是求和、进制转换的公共依赖，提交这些程序时必须带上。`submissions/` 提供按作业拆分的 ZIP，包含各自必需文件。未将教师提供的 PDF、截图、第三方工具包纳入 Git。

第 4-7 次作业依赖 `src/common/labio.inc`。对应提交包为 `04_table.zip`、`05_fibonacci.zip`、`06_calendar.zip`、`07_modules.zip`；原有 `04_conversion.zip` 是补充课堂练习，不是第 4 次作业。

## 第 8、9 次作业及 BIOS 课堂练习

双击 **Start-DOS.cmd** 后，在 DOSBox-X 内分别执行下列命令。

| 命令 | 观察内容 | 单独提交 |
|---|---|---|
| `salary` | 1975–1995 年的四列红色报表 | [08_salary.zip](submissions/08_salary.zip) |
| `overflow` | 四组 CF、OF 演示。也可输入 `overflow 32767 1` | [09_into.zip](submissions/09_into.zip) |
| `biokeys` | 输入字符并回显，按左或右 Shift 退出 | [extra_bios.zip](submissions/extra_bios.zip) |

在仓库根目录运行以下命令可重建、核查和打包本批作业。首次配置请先运行 `./scripts/setup.ps1`。

```powershell
python scripts/build_8_9.py
python scripts/verify_8_9.py
python scripts/package_8_9.py
```

DOSBox-X 使用 normal/8086，244 个检查点全部通过，包括 6 份 DEBUG 记录。[工资表 50 项](evidence/08_salary/tests.json)逐行核对数据段记录和文本显存，[溢出中断 181 项](evidence/09_into/tests.json)核对结果、标志和向量恢复，[BIOS 13 项](evidence/extra_bios/tests.json)检查回显、空队列、Shift 状态及禁用指令。键盘测试由 DEBUG 在模拟器内设置 BIOS 数据区，未测试实体键盘。第 9 次用 16 位 Open Watcom C 的内联汇编和中断扩展。早期的 MASM 批处理仅供前几次作业参考。

## 第 4-7 次作业的运行与复现

在 DOSBox-X 内输入 `check9`、`fib100`、`calendar`、`calmod`。Fibonacci 支持完整的 1..100，F(100)=354224848179261915075；月历支持 1900..2099 的全部月份。代码段链接显式使用 PACKCODE=0，保留真实的段间远调用。

```powershell
python scripts/build_4_7.py
python scripts/verify_4_7.py
python scripts/debug_4_7.py
python scripts/annotate_4_7.py
python scripts/docs_4_7.py
python scripts/package_4_7.py
```

新增 7542 项实际 8086 DOS 测试全部通过：作业4 86 项、作业5 220 项、作业6 4824 项、作业7 2412 项。覆盖三种月历程序各 2400 个月份、汇编与 C 的全部 F(1)..F(100)、非法输入与 EOF，以及乘法表 81 个单错误变体。完整核查约需 6-7 分钟，`--smoke` 仅作快速检查，会重写 tests.json；正式打包前需运行完整核查。

`evidence/debug-4-7.json` 保存 8 份真实 DEBUG 日志的检查结果。Markdown 包含调试过程、CS:IP/SP 记录、C 反汇编注释入口和学习心得参考；输入路径与 DEBUG 状态观察的范围均有明确说明。README、报告和 ZIP 已填写姓名、学号。

## 本机运行

双击仓库根目录的 **Start-DOS.cmd**，即可启动已配置的 DOSBox-X；自动挂载本项目的程序目录为 C 盘。在 DOSBox-X 中输入：

```text
hello
ascloop
ascjcc
sumreg
sumdata
sumstack
suminput
hexdec
dechex
```

`suminput` 输入 1..100，输出从 1 累加到该数的十进制结果。`hexdec` 接受 1..2 位十六进制字符，支持大小写；`dechex` 接受 0..255，输出大写十六进制，无前缀和多余前导零。输入后按回车；非法输入给出提示并以状态码 1 退出，合法输入状态码为 0。

直接写内存运行 Hello World：

```text
Z:\DOS\DEBUG.EXE < HELLO_E.DBG
Z:\DOS\DEBUG.EXE HELLO.EXE < HELLO_U.DBG
```

这两个脚本均已复制到交互目录。手动调试可输入 `Z:\DOS\DEBUG.EXE HELLO.EXE`，使用 `r`、`u cs:0 10`、`t`、`p`、`g`、`q`。遇到 `INT` 时使用 `p` 避免进入系统中断内部。

EXE 是 16 位 DOS 程序，应在 DOSBox-X 内运行；64 位 Windows 不能直接双击执行这类程序。

## 重建与复现

本机工具位于 `.tools/`。使用 PowerShell 7：

```powershell
./scripts/build.ps1
python ./scripts/verify.py
python ./scripts/annotate.py
```

若克隆到新电脑，先运行 `./scripts/setup.ps1`。脚本下载固定版本、验证 SHA-256，并解压至项目目录；不改变系统 PATH。构建使用 Open Watcom WASM 的 MASM 兼容模式和 WLINK，C 使用 `wcc -0 -ms -bt=dos -od -d1`，生成 8086 small 模型 DOS 程序。运行和 DEBUG 使用 DOSBox-X 2026.10.01，自带的 `Z:\DOS\DEBUG.EXE`。

课程材料列出 MASM/LINK 或 TASM/TLINK。本机使用上述开源兼容工具代替这些历史工具；没有声称已安装微软 MASM。另附 `scripts/BUILD_MASM.BAT` 和 `MASM_ONE.BAT`，可在已有 MASM 5.x/LINK 的 DOS 环境中重建汇编源码；这条历史工具链未在本机实测。C 反汇编以本仓库固定版本的实际输出为准。

`scripts/toolchain-lock.json` 记录下载地址和校验值。WDIS 的 `.dis.txt` 是实际 OMF 目标文件反汇编；其中外部 CALL 地址尚未重定位。`*_U.TXT` 则是 DEBUG 对最终 EXE 的实际反汇编及运行记录。

## 验证

`evidence/test-results.json` 记录 901 个实际 DOS 测试，全部通过：

- Hello World：2 个精确输出测试。
- ASCII：LOOP、条件跳转、C 三个版本，逐字节匹配两行、每行 13 个字母和 CR LF。
- 求和：4 个固定结果测试、1..100 的 100 个输入测试、9 个非法输入测试。
- 进制转换：512 个十六进制输入测试、256 个十进制输入测试、15 个非法输入测试。

所有程序测试使用 `core=normal, cputype=8086`；调试器工具在默认 CPU/core 下单独运行，5 个 DEBUG 脚本均通过。汇编程序栈为 512 字节，求和使用 16 位字，最大结果为 5050（13BAH）。

## Git 同步

仓库使用 `main` 分支，通过 HTTPS 和本机 Git Credential Manager 认证。已有远程配置后，日常同步：

```powershell
git status
git add src bin docs reports evidence debug scripts README.md Readme.txt submissions
git commit -m "Update assembly coursework"
git push
```

报告和提交包已填写姓名“丁子峻”、学号“2454357”。专业和年级尚未确认，如课程平台要求，请在 `Readme.txt` 补填。课程材料中的期末项目提交地址是历史参考，本次未向任何教学服务器或课程平台提交。

## 工具来源

- [Open Watcom 2026-10-01 固定版本](https://github.com/open-watcom/open-watcom-v2/releases/tag/2026-10-01-Build)
- [Open Watcom 工具手册](https://open-watcom.github.io/open-watcom-v2-wikidocs/ctools.html)
- [DOSBox-X 2026.10.01](https://github.com/joncampbell123/dosbox-x/releases/tag/dosbox-x-v2026.10.01)
- [DOSBox-X 使用说明](https://dosbox-x.com/wiki/Home)

本提交由 AI 辅助生成、构建与验证。源代码及报告用于逐步理解、运行与核对课程要求。
