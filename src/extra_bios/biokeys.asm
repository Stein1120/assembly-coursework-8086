.8086
stk segment para stack 'STACK'
 db 4096 dup(?)
stk ends
code segment para public 'CODE'
assume cs:code,ss:stk
public start,poll,readkey,echo_key,leave_keys
start:
 push ds                   ; DOS EXE entry DS = PSP segment
 xor ax,ax
 push ax                   ; RETF to PSP:0000 on exit
 mov ah,0fh
 int 10h                   ; BH = active display page
 mov bl,7
poll:
 mov ah,02h
 int 16h
 test al,03h               ; bit 0 right, bit 1 left
 jnz leave_keys
 mov ah,01h
 int 16h
 jz poll                   ; never block waiting for a Shift character
readkey:
 xor ah,ah
 int 16h                   ; remove key, AH scan code, AL character
 or al,al
 jz poll                   ; skip non-character function keys
 cmp al,0dh
 jne echo_key
 mov ah,0eh
 int 10h
 mov al,0ah
echo_key:
 mov ah,0eh
 int 10h
 jmp poll
leave_keys:
 mov ax,0e0dh
 int 10h
 mov al,0ah
 mov ah,0eh
 int 10h
 retf
code ends
end start
