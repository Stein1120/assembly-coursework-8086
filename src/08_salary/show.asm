.8086
table segment para public 'DATA'
extrn rows:byte
table ends
code segment para public 'CODE'
assume cs:code,ds:table
public ShowTable,WriteDec
; ES on entry points to the complete binary table. Print only from it.
ShowTable proc near
 push ds
 push es
 mov ax,3                  ; 80x25 color text, page 0
 int 10h
 pop ds
 mov ax,0b800h
 mov es,ax
 cld
 mov si,offset rows
 mov bp,170                ; row 1, column 5, zero-based
 mov cx,21
draw_row:
 mov di,bp
 mov ah,0ch                ; bright red on black
 push cx
 mov cx,4
draw_year:
 lodsb
 stosw
 loop draw_year
 pop cx
 sub si,4
 lea di,[bp+40]            ; column 25
 mov ax,[si+5]
 mov dx,[si+7]
 call WriteDec
 lea di,[bp+80]            ; column 45
 mov ax,[si+10]
 xor dx,dx
 call WriteDec
 lea di,[bp+120]           ; column 65
 mov ax,[si+13]
 xor dx,dx
 call WriteDec
 add si,16
 add bp,160
 loop draw_row
 mov dx,1700h              ; put DOS prompt below table
 mov bh,0
 mov ah,2
 int 10h
 pop ds
 ret
ShowTable endp

; DX:AX unsigned -> ES:DI cells, including zero. Preserve CX, BP, SI.
WriteDec proc near
 push si
 push cx
 xor cx,cx
 mov bx,10
extract:
 mov si,ax
 mov ax,dx
 xor dx,dx
 div bx                    ; AX=qHigh, DX=rHigh < 10
 xchg ax,si                ; SI=qHigh, DX:AX=rHigh:low
 div bx
 push dx
 inc cx
 mov dx,si
 or si,ax
 jnz extract
emit_digit:
 pop ax
 add al,'0'
 mov ah,0ch
 stosw
 loop emit_digit
 pop cx
 pop si
 ret
WriteDec endp
code ends
end
