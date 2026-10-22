from pathlib import Path
from xml.sax.saxutils import escape
import json, re
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports';OUT.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Song',r'C:/Windows/Fonts/simsun.ttc',subfontIndex=0))
pdfmetrics.registerFont(TTFont('Mono',r'C:/Windows/Fonts/consola.ttf'))
NAVY=colors.HexColor('#16324F');TEAL=colors.HexColor('#087E8B');GRAY=colors.HexColor('#526477')
styles={
 'title':ParagraphStyle('title',fontName='Song',fontSize=23,leading=30,textColor=NAVY,spaceAfter=12),
 'sub':ParagraphStyle('sub',fontName='Song',fontSize=10,leading=16,textColor=GRAY,spaceAfter=16),
 'h':ParagraphStyle('h',fontName='Song',fontSize=13,leading=20,textColor=TEAL,spaceBefore=9,spaceAfter=7,keepWithNext=True),
 'p':ParagraphStyle('p',fontName='Song',fontSize=10,leading=16,wordWrap='CJK',spaceAfter=7),
 'small':ParagraphStyle('small',fontName='Song',fontSize=8.5,leading=13,wordWrap='CJK',spaceAfter=5),
 'code':ParagraphStyle('code',fontName='Mono',fontSize=7.8,leading=10,backColor=colors.HexColor('#F2F5F8'),borderPadding=7,spaceBefore=5,spaceAfter=9),
}
story=[]
def p(s,style='p'):story.append(Paragraph(escape(s),styles[style]))
def h(s):p(s,'h')
def code(s,size=None):
    style=styles['code']
    if size:style=ParagraphStyle('code'+str(size),parent=style,fontSize=size,leading=size+2)
    story.append(Preformatted(s.rstrip(),style))
def source(name):return (ROOT/name).read_text().strip()
def page():story.append(PageBreak())
def table(rows,widths=None):
    headerStyle=ParagraphStyle('th',parent=styles['small'],textColor=colors.white)
    cells=[[Paragraph(escape(str(c)),headerStyle if i==0 else styles['small']) for c in row] for i,row in enumerate(rows)]
    t=Table(cells,colWidths=widths or [115,400],hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('TEXTCOLOR',(0,0),(-1,0),colors.white),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#CCD6DF')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    story.append(t);story.append(Spacer(1,8))
def title(n,t):
    p(f'第 {n} 次作业 | {t}','title')
    p('姓名：丁子峻    学号：2454357','small')
    p('汇编语言及系统程序设计  /  8086 · DOS  /  2026-10-22','sub')
def footer(canvas,doc):
    canvas.saveState();w,ht=A4
    canvas.setStrokeColor(colors.HexColor('#D6DFE7'));canvas.line(40,40,w-40,40)
    canvas.setFont('Song',8);canvas.setFillColor(GRAY)
    canvas.drawString(40,27,'汇编语言课程实验 · AI 辅助生成与实际运行验证')
    canvas.drawRightString(w-40,27,str(doc.page));canvas.restoreState()
def save(name):
    doc=SimpleDocTemplate(str(OUT/name),pagesize=A4,leftMargin=40,rightMargin=40,topMargin=38,bottomMargin=55,title=name,author='丁子峻（2454357）')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

title(1,'Hello World')
h('1. 实验目标与环境')
p('完成“源代码 → 汇编 → 链接 → EXE”的传统流程；用 DEBUG 的 u 命令检查机器码；再用 e 命令直接写入代码和数据并执行。提交源程序、EXE 和直接写内存实验文档。')
p('环境：Windows 64 位；DOSBox-X 2026.10.01 运行 16 位 DOS 程序，使用其自带的 Z:\\DOS\\DEBUG.EXE。构建器为 Open Watcom 2.0（2026-10-01）WASM/WLINK，使用 MASM 兼容模式和 8086 指令。课程的 MASM/LINK 命令另附脚本，但未在本机实测。')
h('2. 传统方式：源程序')
code(source('src/01_hello/hello.asm'))
p('DS 初值通常指向 PSP，不是本程序的数据段，因此先将 @data 装入 AX，再写 DS。INT 21H/AH=09H 从 DS:DX 输出字符串，到 $ 停止；0DH、0AH 形成 DOS 换行。INT 21H/AX=4C00H 以状态码 0 返回 DOS。')
h('3. 汇编、链接与运行')
code('wasm -0 -zcm=masm -fo=build/hello.obj src/01_hello/hello.asm\nwlink system dos option stack=512 name bin/hello.exe file build/hello.obj\n\nC:\\>hello\nHello world!',7.5)
p('完整构建入口：scripts/build.ps1。所有源程序位于 src/，二进制位于 bin/；Start-DOS.cmd 会自动挂载并准备运行目录。','small')

page();h('4. LEA 与 OFFSET 的实际机器码比较')
p('hellomov.asm 只将 LEA DX,Hello 换成 MOV DX,OFFSET Hello。下面数值来自本次链接后 EXE 的 DEBUG 记录；段地址随加载位置变化，不能照搬为固定常数。')
table([['指令','本次 EXE 反汇编及含义'],['LEA DX,Hello','CS:0005  8D 16 02 00  → LEA DX,[0002]；4 字节，计算有效偏移地址。'],['MOV DX,OFFSET Hello','CS:0005  BA 02 00  → MOV DX,0002；3 字节，装入链接后确定的偏移立即数。'],['相同点','两种写法均令 DX=0002H；都不读取字符串内容，也不修改标志位。']])
p('本次 WLINK 对段进行了排列，DGROUP 内 Hello 的最终偏移为 0002H。目标文件符号表中 _DATA 内的相对偏移为 0000H，二者并不矛盾。链接与重定位后应以 EXE 的真实地址为准。')
h('5. DEBUG 查看传统 EXE')
code('Z:\\DOS\\DEBUG.EXE HELLO.EXE\nr\nu cs:0000 0010\nt\nt\nd ds:0000 0010\ng\nq')
p('前两次 t 分别执行 MOV AX,@data 和 MOV DS,AX，之后才按 DS 查看字符串。u 显示“地址、机器码、指令”的对应关系。遇到 INT 时可以用 p 越过系统调用；g 运行到程序退出。')
raw=source('evidence/HELLO_U.TXT')
lines=raw.splitlines()
snippet='\n'.join([x for x in lines if re.match(r'^[0-9A-F]{4}:',x)][:8])
code(snippet,7.2)
p('完整记录：evidence/HELLO_U.TXT 与 HELLO_M.TXT。两种 EXE 均实际输出 Hello world!，状态码为 0。','small')

page();h('6. 另类方式：只用 e 写机器码和数据')
p('启动无待调试文件的 DEBUG，使用默认 CS:0100 作为代码入口，CS:0120 保存数据。PUSH CS / POP DS 使 DS=CS，避免使用课程示例中依赖具体机器的固定段地址。该实验没有借助汇编器生成代码。')
code(source('debug/HELLO_E.DBG'),7.5)
table([['字节/地址','解释'],['0100: 0E 1F','PUSH CS / POP DS；代码段与字符串数据共用当前段。'],['0102: BA 20 01','MOV DX,0120H；x86 立即数按小端序存放。'],['0105: B4 09 / CD 21','AH=09H，调用 DOS 字符串输出功能。'],['0109: B8 00 4C / CD 21','AX=4C00H，正常退出；不是直接跳回 DEBUG 的内部代码。'],['0120 起 15 字节','Hello world! + CR + LF + $。代码区 0100..010D 与数据区不重叠。']])
h('7. 实际执行记录')
e=source('evidence/HELLO_E.TXT')
code(e[e.find('-u '):].strip(),7.5)
p('结果来自 DOSBox-X 中真实 DEBUG 执行。e 输入后的 d 内存转储和 u 反汇编均已保存在 evidence/HELLO_E.TXT。两种 EXE 的精确输出测试通过，三个 Hello DEBUG 脚本通过。')
h('8. 提交文件')
p('src/01_hello/*.asm；bin/hello.exe、hellomov.exe；本报告；debug/HELLO_E.DBG、HELLO_U.DBG；evidence/HELLO_E.TXT、HELLO_U.TXT、HELLO_M.TXT。按作业打包见 submissions/01_hello.zip。','small')
save('01_hello.pdf')

story=[];title(2,'ASCII 小写字母表')
h('1. 实验要求与设计')
p('输出 ASCII 小写字母 a..z，每行 13 个字母；分别用 LOOP 和条件跳转实现；再用 C 实现，查看并注释真实反汇编。字母之间用一个空格，行尾不留空格，行结束输出 CR LF。')
p('a 的编码为 61H，z 为 7AH，连续 26 个字符可用递增产生。外层循环控制 2 行，内层控制 13 列。LOOP 总会先将 CX 减 1，再判断是否跳转，因此嵌套时必须保存和恢复外层 CX。')
h('2. LOOP 版本完整源程序')
code(source('src/02_ascii/ascloop.asm'),7.5)
p('PUSH CX 在进入内层前保存剩余行数，POP CX 在输出换行后恢复。内外层的 LOOP 使用不同时间段的 CX；两条路径都保持栈平衡。判断 CX=1 后省略最后一个空格。')

page();h('3. 条件跳转版本')
code(source('src/02_ascii/ascjcc.asm'),7.2)
p('用 DEC CX/JNZ 控制列，用 DEC SI/JNZ 控制行。DEC 修改 ZF，JNZ 在计数非零时回跳；这份主程序完全不使用 LOOP。行与列计数器独立，不需要将外层计数压栈。')
h('4. C 语言版本')
code(source('src/02_ascii/ascii.c'),7.2)
p('取消 putchar 宏，以保留清晰的库函数调用。C 编译禁用优化，避免循环被大幅改写；生成的是实际 16 位 DOS 程序，而非 Windows 64 位程序。','small')

page();h('5. C 生成机器码的反汇编注释')
p('wcc -0 -ms -bt=dos -od -d1 生成 OMF 目标文件，WDIS 反汇编后逐条注释；最终 ASCIIC.EXE 又由 DEBUG 反汇编并运行。目标文件的外部 E8 00 00 调用由链接器重定位，不应当作最终绝对调用地址。')
table([['栈帧位置','本次编译产生的局部变量'],['SS:[BP-2]，BYTE','ch，初值 61H；读取旧值后 INC 实现 ch++。'],['SS:[BP-4]，WORD','col；与 13 比较，INC 后回到内层条件。'],['SS:[BP-6]，WORD','row；与 2 比较，行末 INC 后回到外层条件。']])
code('0012 C6 46 FE 61       mov byte ptr -2[bp],61h ; ch=\'a\'\n0016 C7 46 FA 00 00    mov word ptr -6[bp],0   ; row=0\n001E 83 7E FA 02       cmp word ptr -6[bp],2   ; row<2 ?\n0022 7C 03             jl  ...\n0027 C7 46 FC 00 00    mov word ptr -4[bp],0   ; col=0\n002C 83 7E FC 0D       cmp word ptr -4[bp],13  ; col<13 ?\n0035 8A 46 FE          mov al,-2[bp]          ; old ch\n0038 FE 46 FE          inc byte ptr -2[bp]     ; ch++\n003B 30 E4             xor ah,ah               ; zero extend\n003D E8 00 00          call putchar_           ; relocated by linker\n0040 83 7E FC 0C       cmp word ptr -4[bp],12  ; last column?\n004F FF 46 FC          inc word ptr -4[bp]     ; col++\n0052 EB D8             jmp ...                 ; inner condition\n005A FF 46 FA          inc word ptr -6[bp]     ; row++\n005D EB BF             jmp ...                 ; outer condition',7.3)
p('C 的 for 最终也是比较、条件跳转和回跳。BP 指向固定栈帧，负偏移访问局部变量；手写汇编将计数保存在寄存器中，所以程序更短。完整逐条注释见 evidence/asciic.annotated.txt。')
h('6. 实际运行与验证')
code('C:\\>ascloop\na b c d e f g h i j k l m\nn o p q r s t u v w x y z\n\nC:\\>ascjcc\na b c d e f g h i j k l m\nn o p q r s t u v w x y z')
p('LOOP、条件跳转和 C 三个版本的输出均逐字节匹配预期，两行各 13 个字母、无尾随空格、CR LF 换行；3 项通过。DEBUG 对最终 C EXE 的反汇编及运行也通过，记录位于 evidence/ASCIIC_U.TXT。')
h('7. 提交文件')
p('src/02_ascii/ 下两个 ASM 和 ascii.c；对应三个 EXE；本报告；C 的原始反汇编、中文注释和最终 EXE 的 DEBUG 记录。按作业打包见 submissions/02_ascii.zip。','small')
save('02_ascii.pdf')

story=[];title(3,'求和与十进制输出')
h('1. 要求与数据范围')
p('求 1+2+...+100，将十进制 5050 显示到屏幕；尝试将中间结果分别存放在寄存器、数据段、栈中；支持用户输入 1..100 的 n，输出 1..n 的和；附 C 实现与反汇编注释。')
table([['数据','表示范围及选择'],['输入 n','合法范围 1..100，以 16 位无符号整数处理。'],['最大结果','100×101÷2=5050=13BAH；超过无符号 BYTE 的 255。'],['存储','使用 AX 或 DW（16 位，范围 0..65535），不会在本题范围内溢出。'],['栈','汇编程序分配 512 字节；每次 POP/PUSH 成对，函数返回后恢复栈。']])
h('2. 三种存储位置的核心实现')
code('; sumreg.asm: register AX\nxor ax,ax\nmov bx,1\nmov cx,100\nadd_next:\n    add ax,bx\n    inc bx\n    loop add_next\n\n; sumdata.asm: total DW 0 in the data segment\nmov bx,1\nmov cx,100\nadd_next:\n    add total,bx\n    inc bx\n    loop add_next\nmov ax,total',7.5)
code('; sumstack.asm: one word on the stack\nxor ax,ax\npush ax\nmov bx,1\nmov cx,100\nadd_next:\n    pop ax\n    add ax,bx\n    push ax\n    inc bx\n    loop add_next\npop ax                      ; remove the result before CALL',7.5)
p('三个版本均初始化 DS，计算后调用 PrintDec、PrintNewline，再通过 INT 21H/4C00H 退出。栈版在调用打印函数前弹出最终和，避免 CALL 压入的返回地址与结果混淆。','small')

page();h('3. 用户输入 n 并求和')
code(source('src/03_sum/suminput.asm'),7.3)
p('ReadDec 使用 INT 21H/AH=0AH 的缓冲行输入：缓冲区第 0 字节是容量，第 1 字节是实际长度，第 2 字节起保存字符，最后有 CR。例：输入 100，对应 ASCII 31H、30H、30H，不能直接按数值相加。')
p('解析采用 value=value×10+(ch−30H)。先限制长度为 1..3，再检查每个字符是否为数字，保证中间值不超过 999；调用者随后验证 1≤n≤100。空串、非数字、负号和超范围输入显示错误并以 1 退出。','small')

page();h('4. 将数值转换为十进制字符')
p('不能把二进制数值 13BAH 直接作为字符串打印。反复除以 10，余数按个位到高位得到；把余数压栈，再依次弹出并加 30H，得到字符 5、0、5、0。DIV BX 使用 DX:AX 作被除数，所以每次先清 DX。')
io=source('src/common/io.inc');pr=io[io.find('PrintDec proc'):io.find('PrintDec endp')+len('PrintDec endp')]
code(pr,7.6)
p('该过程保存 AX、BX、CX、DX，循环的 PUSH DX 与 POP DX 数量相等；即使 AX=0 也会输出一位 0。最大 5050 只需压入 4 个余数字，共 8 字节。')
h('5. C 语言实现')
code(source('src/03_sum/sum.c'),7.4)
p('16 位 small 模型下 unsigned int 为 16 位。使用循环累加保留与汇编相同的算法；函数返回值位于 AX。printf 的 %u 按无符号十进制输出，文本模式将换行转换为 DOS CR LF。','small')

page();h('6. C 实际反汇编及注释')
table([['位置','解释'],['SS:[BP-8]','参数 n 的本地副本。Watcom 此调用通过 AX 传递 n。'],['SS:[BP-4]','循环变量 i，初值为 1。'],['SS:[BP-2]','累加结果 result，初值为 0。'],['JA','按无符号比较在 i>n 时退出；对应 unsigned int。']])
code('0014 89 46 F8          mov -8[bp],ax      ; save n\n0017 C7 46 FE 00 00    mov word ptr -2[bp],0\n001C C7 46 FC 01 00    mov word ptr -4[bp],1\n0024 8B 46 FC          mov ax,-4[bp]       ; i\n0027 3B 46 F8          cmp ax,-8[bp]       ; i versus n\n002A 77 0B             ja  ...              ; unsigned i>n\n002C 8B 46 FC          mov ax,-4[bp]\n002F 01 46 FE          add -2[bp],ax       ; result += i\n0032 FF 46 FC          inc word ptr -4[bp]\n0035 EB ED             jmp ...              ; next condition\n0037 8B 46 FE          mov ax,-2[bp]       ; result\n...\n005B B8 64 00          mov ax,100           ; argument\n005E E8 00 00          call sum_to_          ; linker relocation\n0061 50                push ax              ; printf argument\n0066 E8 00 00          call printf_\n0069 83 C4 04          add sp,4             ; caller cleans args',7.4)
p('上面地址是目标文件 _TEXT 内的偏移，完整逐条注释在 evidence/sumc.annotated.txt；最终链接 EXE 的真实调用地址及输出在 evidence/SUMC_U.TXT。编译器插入的 __STK 调用用于栈检查，函数入口/出口负责保存恢复寄存器和 BP 栈帧。')
h('7. 实际结果与边界验证')
code('C:\\>sumreg             C:\\>suminput\n5050                   Input n (1..100): 1\n                       Sum = 1\nC:\\>sumdata\n5050                   Input n (1..100): 50\n                       Sum = 1275\nC:\\>sumstack\n5050                   Input n (1..100): 100\n                       Sum = 5050\nC:\\>sumc\n5050',7.5)
p('4 个固定结果版本全部输出 5050；输入 1..100 的 100 个值全部与独立公式 n(n+1)/2 一致；空串、0、101、999、1000、-1、1a、前后空格共 9 类非法输入均正确拒绝。求和相关 113 项测试全部通过，另有最终 C EXE 的 DEBUG 验证。')
h('8. 提交文件')
p('src/03_sum/ 下四个 ASM、sum.c；src/common/ 两个 INC；五个 EXE；本报告；C 反汇编和注释及 DEBUG 记录。按作业打包见 submissions/03_sum.zip。','small')
save('03_sum.pdf')
print('Created three PDF reports.')
