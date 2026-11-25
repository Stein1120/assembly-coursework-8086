; Shared 8086 DOS I/O. All routines preserve registers except documented results.
PutChar proc near
 push ax
 mov ah,2
 int 21h
 pop ax
 ret
PutChar endp
PrintString proc near
 push ax
 mov ah,9
 int 21h
 pop ax
 ret
PrintString endp
PrintSpace proc near
 push dx
 mov dl,32
 call PutChar
 pop dx
 ret
PrintSpace endp
PrintNewline proc near
 push dx
 mov dl,13
 call PutChar
 mov dl,10
 call PutChar
 pop dx
 ret
PrintNewline endp
PrintU16 proc near
 push ax
 push bx
 push cx
 push dx
 xor cx,cx
 mov bx,10
pu_div:
 xor dx,dx
 div bx
 push dx
 inc cx
 or ax,ax
 jnz pu_div
pu_out:
 pop dx
 add dl,'0'
 call PutChar
 loop pu_out
 pop dx
 pop cx
 pop bx
 pop ax
 ret
PrintU16 endp
; ReadNum: AX=0..9999, CF=0; invalid/EOF => CF=1.
; Read STDIN handle 0 one byte at a time, so EOF cannot hang redirected tests.
; Console input is line-buffered by DOS. Skip the LF left by CR LF input.
ReadNum proc near
 push bx
 push cx
 push dx
 push si
 push di
 push bp
 xor si,si
 xor di,di
 xor bp,bp
rn_read:
 mov ah,3fh
 xor bx,bx
 mov cx,1
 lea dx,readbyte
 int 21h
 jc rn_fail
 or ax,ax
 jz rn_end
 mov al,readbyte
 cmp al,13
 je rn_end
 cmp al,10
 jne rn_char
 or di,di
 jz rn_read
 jmp short rn_end
rn_char:
 inc di
 cmp di,4
 ja rn_badchar
 cmp al,'0'
 jb rn_badchar
 cmp al,'9'
 ja rn_badchar
 sub al,'0'
 xor ah,ah
 mov bx,ax
 mov ax,si
 mov cx,10
 mul cx
 add ax,bx
 mov si,ax
 jmp short rn_read
rn_badchar:
 mov bp,1
 jmp short rn_read
rn_end:
 call PrintNewline
 or di,di
 jz rn_fail
 or bp,bp
 jnz rn_fail
 mov ax,si
 clc
 jmp short rn_done
rn_fail:
 stc
rn_done:
 pop bp
 pop di
 pop si
 pop dx
 pop cx
 pop bx
 ret
ReadNum endp
