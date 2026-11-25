.8086
include extern.inc
MAINCODE segment para public 'CODE'
assume cs:MAINCODE,ds:DATASEG
extrn PrintString:near,ReadNum:near
public ReadInputs
ReadInputs proc near
 lea dx,yprompt
 call PrintString
 call ReadNum
 jc input_bad
 cmp ax,1900
 jb input_bad
 cmp ax,2099
 ja input_bad
 mov year,ax
 lea dx,mprompt
 call PrintString
 call ReadNum
 jc input_bad
 cmp ax,1
 jb input_bad
 cmp ax,12
 ja input_bad
 mov month,ax
 clc
 ret
input_bad:
 stc
 ret
ReadInputs endp
MAINCODE ends
end
