.8086
include extern.inc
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
end
