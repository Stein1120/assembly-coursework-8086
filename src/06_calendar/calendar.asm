.8086
DATASEG segment para public 'DATA'
readbyte db 0
public year,month
year dw 0
month dw 0
weekday dw 0
ndays dw 0
yprompt db 'Please input year (1900-2099): $'
mprompt db 'Please input month (1-12): $'
invalid db 'Invalid input.',13,10,'$'
weekhead db 'Su Mo Tu We Th Fr Sa',13,10,'$'
blankcell db '   $'
months db 31,28,31,30,31,30,31,31,30,31,30,31
names db 'January$  ','February$ ','March$    ','April$    '
 db 'May$      ','June$     ','July$     ','August$   '
 db 'September$','October$  ','November$ ','December$ '
DATASEG ends
STACKSEG segment para stack 'STACK'
 db 4096 dup(?)
STACKSEG ends
MAINCODE segment para public 'CODE'
assume cs:MAINCODE,ds:DATASEG,ss:STACKSEG
public start,input_call,input_after,calc_call,calc_after,finish_cal,view_call
start:
 mov ax,DATASEG
 mov ds,ax
input_call:
 call ReadInputs
input_after:
 jc bad_input
 mov ax,year
 mov dx,month
calc_call:
 call far ptr CalcMonth
calc_after:
 mov weekday,ax
 mov ndays,bx
view_call:
 call PrintCalendar
finish_cal:
 mov ax,4c00h
 int 21h
bad_input:
 lea dx,invalid
 call PrintString
 mov ax,4c01h
 int 21h
ReadInputs proc near
 lea dx,yprompt
 call PrintString
 call ReadNum
 jc input_bad
 cmp ax,1900
 jb input_bad
 cmp ax,2099
 ja input_bad
 mov year,ax
 lea dx,mprompt
 call PrintString
 call ReadNum
 jc input_bad
 cmp ax,1
 jb input_bad
 cmp ax,12
 ja input_bad
 mov month,ax
 clc
 ret
input_bad:
 stc
 ret
ReadInputs endp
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
 call PrintNewline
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
 call PrintNewline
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
 call PrintNewline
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
CALCCODE segment para public 'CODE'
assume cs:CALCCODE,ds:DATASEG
public CalcMonth,MonthDays,IsLeap,calc_ret
; Register parameters: AX=year, DX=month. Return AX=weekday, BX=days.
CalcMonth proc far
 push bp
 mov bp,sp
 sub sp,4
 mov [bp-2],ax
 mov [bp-4],dx
 push cx
 push dx
 push si
 push di
 mov si,1                  ; 1900-01-01 was Monday (Sunday=0)
 mov bx,1900
year_loop:
 cmp bx,[bp-2]
 jae years_done
 mov ax,bx
 call IsLeap
 add si,ax
 inc si                    ; 365 mod 7 = 1
 inc bx
 jmp short year_loop
years_done:
 mov di,1
month_loop:
 cmp di,[bp-4]
 jae months_done
 mov ax,[bp-2]
 mov dx,di
 call MonthDays
 add si,ax
 inc di
 jmp short month_loop
months_done:
 mov ax,[bp-2]
 mov dx,[bp-4]
 call MonthDays
 mov bx,ax
 mov ax,si
 xor dx,dx
 mov cx,7
 div cx
 mov ax,dx
 pop di
 pop si
 pop dx
 pop cx
 mov sp,bp
 pop bp
calc_ret:
 retf
CalcMonth endp
; AX=year, DX=month; AX=28..31; preserve BX,CX,DX.
MonthDays proc near
 push bx
 push cx
 push dx
 mov cx,ax
 mov bx,dx
 dec bx
 xor ax,ax
 mov al,months[bx]
 cmp dx,2
 jne md_done
 push ax
 mov ax,cx
 call IsLeap
 mov bx,ax
 pop ax
 add ax,bx
md_done:
 pop dx
 pop cx
 pop bx
 ret
MonthDays endp
; AX=year -> AX=0/1; Gregorian rule, including 1900 and 2000.
IsLeap proc near
 push bx
 push cx
 push dx
 mov cx,ax
 mov bx,4
 xor dx,dx
 div bx
 or dx,dx
 jnz leap_no
 mov ax,cx
 mov bx,100
 xor dx,dx
 div bx
 or dx,dx
 jnz leap_yes
 mov ax,cx
 mov bx,400
 xor dx,dx
 div bx
 or dx,dx
 jnz leap_no
leap_yes:
 mov ax,1
 jmp short leap_done
leap_no:
 xor ax,ax
leap_done:
 pop dx
 pop cx
 pop bx
 ret
IsLeap endp
CALCCODE ends
end start
