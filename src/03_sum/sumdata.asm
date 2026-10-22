.8086
.model small
.stack 200h
.data
total dw 0
include io_data.inc
.code
start:
    mov ax,@data
    mov ds,ax
    mov bx,1
    mov cx,100
add_next:
    add total,bx              ; data segment memory holds the sum
    inc bx
    loop add_next
    mov ax,total
    call PrintDec
    call PrintNewline
    mov ax,4c00h
    int 21h
include io.inc
end start
