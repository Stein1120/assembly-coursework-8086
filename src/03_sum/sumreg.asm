.8086
.model small
.stack 200h
.data
include io_data.inc
.code
start:
    mov ax,@data
    mov ds,ax
    xor ax,ax                 ; register AX holds the partial sum
    mov bx,1
    mov cx,100
add_next:
    add ax,bx
    inc bx
    loop add_next
    call PrintDec
    call PrintNewline
    mov ax,4c00h
    int 21h
include io.inc
end start
