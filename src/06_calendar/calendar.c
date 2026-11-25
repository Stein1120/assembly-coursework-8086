#include <stdio.h>
static int readnum(unsigned *v) {
 int c,count=0,bad=0;unsigned value=0;
 while((c=getchar())!='\n' && c!=EOF) {
  ++count;
  if(count>4 || c<'0' || c>'9') bad=1;
  else value=value*10+(unsigned)(c-'0');
 }
 if(!count || bad)return 0;
 *v=value;return 1;
}
unsigned leap(unsigned y) {return y%4==0 && (y%100!=0 || y%400==0);}
unsigned month_days(unsigned y,unsigned m) {
 static unsigned char days[12]={31,28,31,30,31,30,31,31,30,31,30,31};
 return days[m-1]+(m==2 && leap(y));
}
unsigned first_day(unsigned y,unsigned m) {
 unsigned k,offset=1;
 for(k=1900;k<y;++k)offset+=1+leap(k);
 for(k=1;k<m;++k)offset+=month_days(y,k);
 return offset%7;
}
int main(void) {
 unsigned y,m,col,d,i;
 static char *names[]={"January","February","March","April","May","June","July","August","September","October","November","December"};
 printf("Please input year (1900-2099): ");
 if(!readnum(&y)||y<1900||y>2099)goto invalid;
 printf("Please input month (1-12): ");
 if(!readnum(&m)||m<1||m>12)goto invalid;
 printf("%u %s\nSu Mo Tu We Th Fr Sa\n",y,names[m-1]);
 col=first_day(y,m);
 for(i=0;i<col;++i)printf("   ");
 for(d=1;d<=month_days(y,m);++d) {
  printf("%2u",d);++col;
  if(col==7){putchar('\n');col=0;}
  else if(d<month_days(y,m))putchar(' ');
 }
 if(col)putchar('\n');return 0;
invalid:puts("Invalid input.");return 1;
}
