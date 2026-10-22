.8086
.model small
.stack 200h
.data
prompt db 'Please input a Hex number (1..2 digits): $'
answer db 'The Dec number: $'
badmsg db 'Invalid input.',0dh,0ah,'$'
include io_data.inc
.code
start:
    mov ax,@data
    mov ds,ax
    lea dx,prompt
    call PrintString
    call ReadHex
    jc bad_input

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
