姓名：丁子峻
学号：2454357
专业：（提交前填写）
年级：（提交前填写）
课程名称：汇编语言及系统程序设计
内容：第 1-9 次平时作业，以及进制转换、BIOS 中断课堂练习
整理日期：2026-10-22
源文件、提交清单、构建方式、运行说明：见 README.md
实验报告：reports/01_hello.pdf、02_ascii.pdf、03_sum.pdf
第 4-7 次说明：docs/04_table.md、05_fibonacci.md、06_calendar.md、07_modules.md
第 4-7 次更新日期：2026-11-25；新增 7542 项实际 DOS 测试、8 份 DEBUG 记录通过。
2026-12-24 更新了工资计算、溢出中断和 BIOS 键盘回显。244 个检查点通过。
新说明见 docs/08_salary.md、docs/09_into.md、docs/extra_bios.md，运行 salary、overflow、biokeys。
按作业拆分的提交包：submissions/
验证记录见 evidence/test-results.json 和各作业 evidence 子目录的 tests.json。
环境：DOSBox-X 2026.10.01 + 内置 DEBUG；Open Watcom 2.0 2026-10-01 固定版本。
构建：PowerShell 7 执行 scripts/build.ps1；首次安装执行 scripts/setup.ps1。
运行：双击 Start-DOS.cmd，在 DOSBox-X 内输入程序名。
结果：Hello world!；两行各 13 个小写字母；固定求和 5050；输入 n 求和；双向进制转换。
主要技术：段初始化、INT 21H、LOOP、条件跳转、栈平衡、十进制解析与显示、目标文件及 EXE 反汇编。
改进方向：可扩展更大输入范围、循环重试和菜单，但应同步检查累加结果及输入解析的溢出。
说明：材料中的期末 Project 提交格式仅作参考。未向课程服务器或教学平台提交。
辅助方式：AI 辅助生成、构建与运行验证。姓名、学号已确认填写；个人感想由本人确认填写。
