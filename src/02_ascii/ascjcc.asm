.8086
.model small
.stack 200h
.code
start:
    mov bl,'a'
    mov si,2                  ; outer counter, independent of CX
row_again:
    mov cx,13
column_again:
    mov ah,02h
    mov dl,bl
    int 21h
    inc bl
    cmp cx,1
    je last_column
    mov dl,' '
    int 21h
last_column:
    dec cx
    jnz column_again          ; conditional branch instead of LOOP
    mov dl,0dh
    int 21h
    mov dl,0ah
    int 21h
    dec si
    jnz row_again
    mov ax,4c00h
    int 21h
end start
