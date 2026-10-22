#include <stdio.h>

unsigned int sum_to(unsigned int n)
{
    unsigned int i;
    unsigned int result = 0;
    for (i = 1; i <= n; ++i) result += i;
    return result;
}

int main(void)
{
    printf("%u\n", sum_to(100));
    return 0;
}
