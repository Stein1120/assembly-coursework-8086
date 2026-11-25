.8086
.model small
.stack 1000h
.data
readbyte db 0
digits_a db 21 dup(0)
digits_b db 21 dup(0)
prompt db 'Input n (1..100): $'
prefix db 'F($'
middle db ') = $'
invalid db 'Invalid input.',13,10,'$'
public number
number dw 0
.code
public start,fib_call,fib_done,Fib,fib_recurse,fib_after,fib_ret
start:
 mov ax,@data
 mov ds,ax
 lea dx,prompt
 call PrintString
 call ReadNum
 jc bad_input
 cmp ax,1
 jb bad_input
 cmp ax,100
 ja bad_input
 mov number,ax
fib_call:
 call Fib
fib_done:
 lea dx,prefix
 call PrintString
 mov ax,number
 call PrintU16
 lea dx,middle
 call PrintString
 mov si,20
skip_zero:
 cmp si,0
 je emit_digits
 cmp digits_a[si],0
 jne emit_digits
 dec si
 jmp short skip_zero
emit_digits:
 mov dl,digits_a[si]
 add dl,'0'
 call PutChar
 dec si
 jns emit_digits
 call PrintNewline
 mov ax,4c00h
 int 21h
bad_input:
 lea dx,invalid
 call PrintString
 mov ax,4c01h
 int 21h
; Fib(n) computes pair (F(n),F(n-1)) in decimal arrays, least digit first.
; Base n=0 returns (0,1). Each recursive return transforms (a,b)->(a+b,a).
; One recursive call per level: O(n), not the exponential two-call algorithm.
; Frame: return IP + BP,AX,BX,CX,DX,SI = 14 bytes. AX input n.
Fib proc near
 push bp
 mov bp,sp
 push ax
 push bx
 push cx
 push dx
 push si
 cmp ax,0
 jne do_recursive
 xor si,si
 mov cx,21
clear_pair:
 mov digits_a[si],0
 mov digits_b[si],0
 inc si
 loop clear_pair
 mov digits_b,1
 jmp short fib_cleanup
do_recursive:
 dec ax
fib_recurse:
 call Fib
fib_after:
 xor si,si
 mov cx,21
 xor bx,bx
add_digit:
 mov dl,digits_a[si]
 mov al,dl
 add al,digits_b[si]
 add al,bl
 xor bl,bl
 cmp al,10
 jb store_digit
 sub al,10
 mov bl,1
store_digit:
 mov digits_a[si],al
 mov digits_b[si],dl
 inc si
 loop add_digit
fib_cleanup:
 pop si
 pop dx
 pop cx
 pop bx
 pop ax
 pop bp
fib_ret:
 ret
Fib endp
include labio.inc
end start
