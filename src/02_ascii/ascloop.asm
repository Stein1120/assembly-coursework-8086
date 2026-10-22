.8086
.model small
.stack 200h
.code
start:
    mov bl,'a'
    mov cx,2                  ; outer loop: two rows
row_loop:
    push cx                   ; save outer CX before reusing it
    mov cx,13
column_loop:
    mov ah,02h
    mov dl,bl
    int 21h
    inc bl
    cmp cx,1
    je no_space
    mov dl,' '
    int 21h
no_space:
    loop column_loop
    mov dl,0dh
    int 21h
    mov dl,0ah
    int 21h
    pop cx                    ; restore outer CX on every path
    loop row_loop
    mov ax,4c00h
    int 21h
end start
