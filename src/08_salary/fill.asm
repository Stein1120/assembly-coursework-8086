.8086
data segment para public 'DATA'
extrn years:byte,income:dword,staff:word
data ends
table segment para public 'DATA'
extrn rows:byte
table ends
code segment para public 'CODE'
assume cs:code,ds:data,es:table
public FillTable,divide_avg
; DS = source columns, ES = packed rows. CF=1 if DIV would fail.
; SI advances by 4, BX by 2, DI by 16. Bytes 4,9,12,15 stay spaces.
FillTable proc near
 xor si,si
 xor bx,bx
 mov di,offset rows
 mov cx,21
next_row:
 mov ax,word ptr years[si]
 mov es:[di],ax
 mov ax,word ptr years[si+2]
 mov es:[di+2],ax
 mov ax,word ptr income[si]
 mov dx,word ptr income[si+2]
 mov es:[di+5],ax
 mov es:[di+7],dx
 mov ax,staff[bx]
 mov es:[di+10],ax
 cmp dx,ax                 ; high word >= divisor includes division by zero
 jae rejected
 mov ax,es:[di+5]
divide_avg:
 div word ptr es:[di+10]
 mov es:[di+13],ax
 add si,4
 add bx,2
 add di,16
 loop next_row
 clc
 ret
rejected:
 stc
 ret
FillTable endp
code ends
end
