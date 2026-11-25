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
void fib_pair(unsigned n, unsigned char *a, unsigned char *b) {
 unsigned i,carry=0,old,sum;
 if(n==0) { for(i=0;i<21;++i)a[i]=b[i]=0;b[0]=1;return; }
 fib_pair(n-1,a,b);
 for(i=0;i<21;++i) {
  old=a[i];sum=old+b[i]+carry;
  a[i]=(unsigned char)(sum%10);carry=sum/10;b[i]=(unsigned char)old;
 }
}
int main(void) {
 unsigned n;int i;unsigned char a[21],b[21];
 printf("Input n (1..100): ");
 if(!readnum(&n)||n<1||n>100) {puts("Invalid input.");return 1;}
 fib_pair(n,a,b);printf("F(%u) = ",n);
 for(i=20;i>0 && a[i]==0;--i){}
 for(;i>=0;--i)putchar('0'+a[i]);putchar('\n');return 0;
}
