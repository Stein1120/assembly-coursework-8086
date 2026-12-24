/* 16-bit Open Watcom C, DOS small model. All additions under test run in AX. */
#include <dos.h>
#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
#include <errno.h>

#if INT_MAX != 32767
#error Build for 16-bit int
#endif

typedef void (__interrupt __far *Vector)(void);
static volatile unsigned hits;
static unsigned result_bits, saved_flags;

void __interrupt __far on_overflow(void)
{
    ++hits;                 /* Leave all DOS and C library I/O to main. */
}

void checked_add(int left, int right)
{
    __asm {
        mov ax,left
        add ax,right
        into
        pushf
        pop saved_flags
        mov result_bits,ax
    }
}

static int demonstrate(int left, int right)
{
    Vector old = _dos_getvect(4);
    unsigned cf, of;
    hits = 0;
    _dos_setvect(4, on_overflow);
    checked_add(left, right);
    _dos_setvect(4, old);
    if (_dos_getvect(4) != old) {
        fputs("Vector restore failed.\n", stderr);
        return 2;
    }
    cf = saved_flags & 1u;
    of = (saved_flags >> 11) & 1u;
    printf("%d + %d: AX=%04X CF=%u OF=%u INT4=%u ", left, right,
           result_bits, cf, of, hits);
    if (hits)
        puts("ERROR: signed overflow");
    else
        printf("result=%d\n", (int)result_bits);
    return hits == of ? 0 : 2;
}

static int parse(const char *s, int *out)
{
    char *end;
    long value;
    errno = 0;
    value = strtol(s, &end, 10);
    if (errno || end == s || *end || value < INT_MIN || value > INT_MAX)
        return 0;
    *out = (int)value;
    return 1;
}

int main(int argc, char **argv)
{
    int a, b;
    if (argc == 1) {
        if (demonstrate(123, 456)) return 2;
        if (demonstrate(32767, 1)) return 2;
        if (demonstrate(-1, 1)) return 2;
        return demonstrate(-32768, -1);
    }
    if (argc != 3 || !parse(argv[1], &a) || !parse(argv[2], &b)) {
        puts("Usage: overflow <a> <b>  (-32768..32767)");
        return 1;
    }
    return demonstrate(a, b);
}
