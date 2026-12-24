.8086
data segment para public 'DATA'
public years,income,staff
years db '1975','1976','1977','1978','1979','1980','1981','1982','1983'
      db '1984','1985','1986','1987','1988','1989','1990','1991','1992'
      db '1993','1994','1995'
income dd 16,22,382,1356,2390,8000,16000,24486,50065,97479,140417,197514
       dd 345980,590827,803530,1183000,1843000,2759000,3753000,4649000,5937000
staff dw 3,7,9,13,28,38,130,220,476,778,1001,1442,2258,2793,4037,5635,8226
      dw 11542,14430,15257,17800
badmsg db 'Invalid staff or average out of range.',13,10,'$'
data ends

table segment para public 'DATA'
public rows
rows db 21 dup('year summ ne ?? ')
table ends

stk segment para stack 'STACK'
 db 4096 dup(?)
stk ends

code segment para public 'CODE'
assume cs:code,ds:data,es:table,ss:stk
extrn FillTable:near,ShowTable:near
public start,filled,displayed
start:
 mov ax,data
 mov ds,ax
 mov ax,table
 mov es,ax
 call FillTable
filled:
 jc invalid
 call ShowTable
displayed:
 mov ax,4c00h
 int 21h
invalid:
 mov dx,offset badmsg
 mov ah,9
 int 21h
 mov ax,4c01h
 int 21h
code ends
end start
