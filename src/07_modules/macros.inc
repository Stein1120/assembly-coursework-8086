NEWLINE macro
 call PrintNewline
endm
EXIT_DOS macro status
 mov ax,4c00h+status
 int 21h
endm
