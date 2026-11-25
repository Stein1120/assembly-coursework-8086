.8086
include macros.inc
DATASEG segment para public 'DATA'
public readbyte,year,month,weekday,ndays,yprompt,mprompt,invalid,weekhead,blankcell,months,names
readbyte db 0
year dw 0
month dw 0
weekday dw 0
ndays dw 0
yprompt db 'Please input year (1900-2099): $'
mprompt db 'Please input month (1-12): $'
invalid db 'Invalid input.',13,10,'$'
weekhead db 'Su Mo Tu We Th Fr Sa',13,10,'$'
blankcell db '   $'
months db 31,28,31,30,31,30,31,31,30,31,30,31
names db 'January$  ','February$ ','March$    ','April$    '
 db 'May$      ','June$     ','July$     ','August$   '
 db 'September$','October$  ','November$ ','December$ '
DATASEG ends
STACKSEG segment para stack 'STACK'
 db 4096 dup(?)
STACKSEG ends
MAINCODE segment para public 'CODE'
assume cs:MAINCODE,ds:DATASEG,ss:STACKSEG
extrn ReadInputs:near,PrintCalendar:near,PrintString:near
extrn CalcMonth:far
public start,input_call,input_after,calc_call,calc_after,finish_cal,view_call
start:
 mov ax,DATASEG
 mov ds,ax
input_call:
 call ReadInputs
input_after:
 jc bad_input
 mov ax,year
 mov dx,month
calc_call:
 call far ptr CalcMonth
calc_after:
 mov weekday,ax
 mov ndays,bx
view_call:
 call PrintCalendar
finish_cal:
 EXIT_DOS 0
bad_input:
 lea dx,invalid
 call PrintString
 EXIT_DOS 1
MAINCODE ends
end start
