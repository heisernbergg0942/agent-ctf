
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>

static uint8_t SBOX[256];
static const uint8_t RCON[10]={1,2,4,8,16,32,64,128,0x1b,0x36};
static inline uint8_t gm(uint8_t a,uint8_t b){uint8_t r=0; for(int i=0;i<8;i++){if(b&1)r^=a; uint8_t hi=a&0x80; a<<=1; if(hi)a^=0x1b; b>>=1;} return r;}
static uint8_t gp(uint8_t a,int e){uint8_t r=1; while(e){if(e&1)r=gm(r,a);a=gm(a,a);e>>=1;}return r;}
static void init(){for(int x=0;x<256;x++)SBOX[x]=gp(x,23)^0x63;}
static void expand(const uint8_t key[16], uint8_t rk[5][16]){
    uint8_t words[20][4];
    for(int i=0;i<4;i++) memcpy(words[i], key+4*i,4);
    for(int i=4;i<20;i++){
      uint8_t t[4]; memcpy(t,words[i-1],4);
      if(i%4==0){uint8_t q=t[0];t[0]=SBOX[t[1]]^RCON[i/4-1];t[1]=SBOX[t[2]];t[2]=SBOX[t[3]];t[3]=SBOX[q];}
      for(int j=0;j<4;j++)words[i][j]=words[i-4][j]^t[j];
    }
    for(int r=0;r<5;r++)for(int i=0;i<4;i++)memcpy(rk[r]+4*i,words[4*r+i],4);
}
static inline void addrk(uint8_t s[16],const uint8_t rk[16]){for(int i=0;i<16;i++)s[i]^=rk[i];}
static inline void subshift(uint8_t s[16]){
  uint8_t t[16];
  // state indexed byte = r+4c; output[r+4c]=SBOX(input[r+4*((c+r)%4)])
  for(int r=0;r<4;r++)for(int c=0;c<4;c++)t[r+4*c]=SBOX[s[r+4*((c+r)&3)]];
  memcpy(s,t,16);
}
static inline void mix(uint8_t s[16]){
  for(int c=0;c<4;c++){uint8_t a=s[4*c],b=s[4*c+1],d=s[4*c+2],e=s[4*c+3];
    s[4*c]=gm(2,a)^gm(3,b)^d^e;
    s[4*c+1]=a^gm(2,b)^gm(3,d)^e;
    s[4*c+2]=a^b^gm(2,d)^gm(3,e);
    s[4*c+3]=gm(3,a)^b^d^gm(2,e);
  }
}
static void enc(const uint8_t in[16],uint8_t out[16],uint8_t rk[5][16]){
 memcpy(out,in,16); addrk(out,rk[0]);
 for(int r=1;r<4;r++){subshift(out);mix(out);addrk(out,rk[r]);}
 subshift(out);addrk(out,rk[4]);
}
static int hex2(const char *h,uint8_t*out,int n){for(int i=0;i<n;i++){unsigned x;if(sscanf(h+2*i,"%2x",&x)!=1)return 0;out[i]=x;}return 1;}
int main(int argc,char**argv){
 init();
 uint8_t prefix[12],pt[16],ct[16];
 hex2("192d1d8d1f651b31e9493571",prefix,12);
 hex2("b2b8f7559be8accbc31c3124c12c4d47",pt,16);
 hex2("425a7a3eaae29230cc807224e4535979",ct,16);
 unsigned long long end=0x100000000ULL;
 volatile int found=0; uint32_t ans=0;
 double st=omp_get_wtime();
 #pragma omp parallel
 {
   uint8_t key[16],rk[5][16],o[16];
   memcpy(key,prefix,12);
   #pragma omp for schedule(static)
   for(unsigned long long x=0;x<end;x++){
      if(found) continue;
      key[12]=(x>>24)&255;key[13]=(x>>16)&255;key[14]=(x>>8)&255;key[15]=x&255;
      expand(key,rk);enc(pt,o,rk);
      if(!memcmp(o,ct,16)){
        #pragma omp critical
        { if(!found){found=1;ans=(uint32_t)x;printf("FOUND %08x\n",ans);fflush(stdout);} }
      }
   }
 }
 fprintf(stderr,"done %.3f sec found=%d ans=%08x\n",omp_get_wtime()-st,found,ans);
 return found?0:1;
}
