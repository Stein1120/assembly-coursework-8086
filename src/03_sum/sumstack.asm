.8086
.model small
.stack 200h
.data
include io_data.inc
.code
start:
    mov ax,@data
    mov ds,ax
    xor ax,ax
    push ax                   ; one stack word holds the partial sum
    mov bx,1
    mov cx,100
add_next:
    pop ax
    add ax,bx
    push ax                   ; balanced: SP unchanged per iteration
    inc bx
    loop add_next
    pop ax                    ; remove the final sum before CALL
    call PrintDec
    call PrintNewline
    mov ax,4c00h
    int 21h
include io.inc
end start
