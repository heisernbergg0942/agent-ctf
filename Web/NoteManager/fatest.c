#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <unistd.h>
static unsigned char buf[0x1000] __attribute__((aligned(0x1000)));
int main(){
    printf("hello\n");
    FILE *o=stdout;
    fprintf(stderr,"orig=%p printf=%p\n",(void*)o,(void*)&printf);
    return 0;
}
