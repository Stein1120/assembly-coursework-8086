.8086
.model small
.stack 1000h
.data
table db 7,2,3,4,5,6,7,8,9
 db 2,4,7,8,10,12,14,16,18
 db 3,6,9,12,15,18,21,24,27
 db 4,8,12,16,7,24,28,32,36
 db 5,10,15,20,25,30,35,40,45
 db 6,12,18,24,30,7,42,48,54
 db 7,14,21,28,35,42,49,56,63
 db 8,16,24,32,40,48,56,7,72
 db 9,18,27,36,45,54,63,72,81
readbyte db 0
errors dw 0
heading db 'row col actual expected',13,10,'$'
tailmsg db 'Errors = $'
.code
public start,check_cell,report_call,report_after,ReportError,report_ret,finish4
start:
 mov ax,@data
 mov ds,ax
 lea dx,heading
 call PrintString
 lea si,table
 mov bx,1
 mov cx,9
row_loop:
 push cx
 mov cx,9
 mov di,1
check_cell:
 mov ax,bx
 mov dx,di
 mul dl                    ; unsigned byte product: AL*DL -> AX
 cmp al,[si]               ; DS:SI, row-major table traversal
 je correct
report_call:
 call ReportError
report_after:
 inc errors
correct:
 inc si
 inc di
 loop check_cell
 inc bx
 pop cx
 loop row_loop
 lea dx,tailmsg
 call PrintString
 mov ax,errors
 call PrintU16
 call PrintNewline
finish4:
 mov ax,4c00h
 int 21h
ReportError proc near
 push ax
 push bx
 push cx
 push dx
 push si
 push di
 mov cx,ax                 ; preserve expected product while printing
 mov ax,bx
 call PrintU16
 call PrintSpace
 mov ax,di
 call PrintU16
 call PrintSpace
 xor ax,ax
 mov al,[si]
 call PrintU16
 call PrintSpace
 mov ax,cx
 call PrintU16
 call PrintNewline
 pop di
 pop si
 pop dx
 pop cx
 pop bx
 pop ax
report_ret:
 ret
ReportError endp
include labio.inc
end start
