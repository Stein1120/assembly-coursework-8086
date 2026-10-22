.8086
.model small
.stack 200h
.data
prompt db 'Input n (1..100): $'
answer db 'Sum = $'
badmsg db 'Invalid input: enter a decimal integer from 1 to 100.',0dh,0ah,'$'
include io_data.inc
.code
start:
    mov ax,@data
    mov ds,ax
    lea dx,prompt
    call PrintString
    call ReadDec
    jc bad_input
    cmp ax,1
    jb bad_input
    cmp ax,100
    ja bad_input
    mov cx,ax
    mov bx,1
    xor ax,ax
add_next:
    add ax,bx
    inc bx
    loop add_next
    lea dx,answer
    call PrintString
    call PrintDec
    call PrintNewline
    mov ax,4c00h
    int 21h
bad_input:
    lea dx,badmsg
    call PrintString
    mov ax,4c01h
    int 21h
include io.inc
end start
