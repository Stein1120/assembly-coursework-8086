.8086
include extern.inc
include macros.inc
MAINCODE segment para public 'CODE'
assume cs:MAINCODE,ds:DATASEG
public PrintCalendar,PrintDay,PrintString,PrintNewline,ReadNum
PrintCalendar proc near
 mov ax,year
 call PrintU16
 call PrintSpace
 mov ax,month
 dec ax
 mov cx,10
 mul cx
 add ax,offset names
 mov dx,ax
 call PrintString
 NEWLINE
 lea dx,weekhead
 call PrintString
 xor si,si
blank_loop:
 cmp si,weekday
 jae begin_days
 lea dx,blankcell
 call PrintString
 inc si
 jmp short blank_loop
begin_days:
 mov di,weekday
 mov si,1
day_loop:
 mov ax,si
 push ax                   ; stack parameter, caller supplies one word
 call PrintDay
 inc di
 cmp di,7
 jb day_space
 NEWLINE
 xor di,di
 jmp short next_day
day_space:
 cmp si,ndays
 je next_day
 call PrintSpace
next_day:
 inc si
 cmp si,ndays
 jbe day_loop
 or di,di
 jz render_done
 NEWLINE
render_done:
 ret
PrintCalendar endp
PrintDay proc near
 push bp
 mov bp,sp
 push ax
 mov ax,[bp+4]             ; BP+0 old BP; BP+2 return IP; BP+4 parameter
 cmp ax,10
 jae day_two_digits
 call PrintSpace
day_two_digits:
 call PrintU16
 pop ax
 pop bp
 ret 2                     ; callee removes one word parameter
PrintDay endp
include labio.inc
MAINCODE ends
end
