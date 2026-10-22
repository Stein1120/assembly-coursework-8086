#include <stdio.h>
#undef putchar /* Call the library function to keep disassembly readable. */

int main(void)
{
    int row, col;
    unsigned char ch = 'a';
    for (row = 0; row < 2; ++row) {
        for (col = 0; col < 13; ++col) {
            putchar(ch++);
            if (col != 12) putchar(' ');
        }
        putchar('\n');
    }
    return 0;
}
