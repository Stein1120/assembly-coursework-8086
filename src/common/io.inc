; All routines use 8086 instructions and DOS INT 21h only.
; PrintString: DS:DX -> '$'-terminated text. AX is preserved.
PrintString proc near
    push ax
    mov ah,09h
    int 21h
    pop ax
    ret
PrintString endp

; PrintNewline: emit CR LF; preserve AX and DX.
PrintNewline proc near
    push ax
    push dx
    mov ah,02h
    mov dl,0dh
    int 21h
    mov dl,0ah
    int 21h
    pop dx
    pop ax
    ret
PrintNewline endp

; PrintDec: unsigned AX -> decimal digits, including AX=0.
; Preserve AX, BX, CX and DX. Remainders are reversed on the stack.
PrintDec proc near
    push ax
    push bx
    push cx
    push dx
    xor cx,cx
    mov bx,10
pd_divide:
    xor dx,dx
    div bx
    push dx
    inc cx
    or ax,ax
    jnz pd_divide
pd_emit:
    pop dx
    add dl,'0'
    mov ah,02h
    int 21h
    loop pd_emit
    pop dx
    pop cx
    pop bx
    pop ax
    ret
PrintDec endp

; ReadDec: read a complete line; accept 1..3 decimal characters.
; Return AX=0..999, CF=0; reject empty/long/nondecimal input with CF=1.
; A caller must enforce its own numerical range. Preserve BX,CX,DX,SI.
ReadDec proc near
    push bx
    push cx
    push dx
    push si
    lea dx,inbuf
    mov ah,0ah
    int 21h
    call PrintNewline
    xor cx,cx
    mov cl,inbuf+1
    jcxz rd_bad
    cmp cx,3
    ja rd_bad
    lea si,inbuf+2
    xor ax,ax
rd_next:
    mov bl,[si]
    cmp bl,'0'
    jb rd_bad
    cmp bl,'9'
    ja rd_bad
    sub bl,'0'
    xor bh,bh
    mov dx,10
    mul dx
    add ax,bx
    inc si
    loop rd_next
    clc
    jmp short rd_done
rd_bad:
    stc
rd_done:
    pop si
    pop dx
    pop cx
    pop bx
    ret
ReadDec endp

; ReadHex: read 1..2 hexadecimal digits, case insensitive.
; Return AX=0..255, CF=0; otherwise CF=1. Preserve BX,CX,DX,SI.
ReadHex proc near
    push bx
    push cx
    push dx
    push si
    lea dx,inbuf
    mov ah,0ah
    int 21h
    call PrintNewline
    xor cx,cx
    mov cl,inbuf+1
    jcxz rh_bad
    cmp cx,2
    ja rh_bad
    lea si,inbuf+2
    xor ax,ax
rh_next:
    mov bl,[si]
    cmp bl,'0'
    jb rh_bad
    cmp bl,'9'
    jbe rh_digit
    and bl,0dfh
    cmp bl,'A'
    jb rh_bad
    cmp bl,'F'
    ja rh_bad
    sub bl,'A'-10
    jmp short rh_add
rh_digit:
    sub bl,'0'
rh_add:
    xor bh,bh
    shl ax,1
    shl ax,1
    shl ax,1
    shl ax,1
    add ax,bx
    inc si
    loop rh_next
    clc
    jmp short rh_done
rh_bad:
    stc
rh_done:
    pop si
    pop dx
    pop cx
    pop bx
    ret
ReadHex endp

; PrintHex: unsigned AX -> uppercase hexadecimal, no leading zeroes.
PrintHex proc near
    push ax
    push bx
    push cx
    push dx
    mov bx,16
    xor cx,cx
ph_divide:
    xor dx,dx
    div bx
    push dx
    inc cx
    or ax,ax
    jnz ph_divide
ph_emit:
    pop dx
    cmp dl,9
    jbe ph_digit
    add dl,'A'-10
    jmp short ph_print
ph_digit:
    add dl,'0'
ph_print:
    mov ah,02h
    int 21h
    loop ph_emit
    pop dx
    pop cx
    pop bx
    pop ax
    ret
PrintHex endp
