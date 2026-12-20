===== _DT_INIT @ 00101000 ===== (GhidraScript)  

void _DT_INIT(void)

{
  __gmon_start__();
  return;
}


===== FUN_00101020 @ 00101020 ===== (GhidraScript)  

void FUN_00101020(void)

{
  (*(code *)(undefined *)0x0)();
  return;
}


===== setvbuf @ 00101030 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

int setvbuf(FILE *__stream,char *__buf,int __modes,size_t __n)

{
  int iVar1;
  
  iVar1 = setvbuf(__stream,__buf,__modes,__n);
  return iVar1;
}


===== printf @ 00101040 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

int printf(char *__format,...)

{
  int iVar1;
  
  iVar1 = printf(__format);
  return iVar1;
}


===== write @ 00101050 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

ssize_t write(int __fd,void *__buf,size_t __n)

{
  ssize_t sVar1;
  
  sVar1 = write(__fd,__buf,__n);
  return sVar1;
}


===== strchr @ 00101060 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

char * strchr(char *__s,int __c)

{
  char *pcVar1;
  
  pcVar1 = strchr(__s,__c);
  return pcVar1;
}


===== strncpy @ 00101070 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

char * strncpy(char *__dest,char *__src,size_t __n)

{
  char *pcVar1;
  
  pcVar1 = strncpy(__dest,__src,__n);
  return pcVar1;
}


===== memset @ 00101080 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void * memset(void *__s,int __c,size_t __n)

{
  void *pvVar1;
  
  pvVar1 = memset(__s,__c,__n);
  return pvVar1;
}


===== memcpy @ 00101090 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void * memcpy(void *__dest,void *__src,size_t __n)

{
  void *pvVar1;
  
  pvVar1 = memcpy(__dest,__src,__n);
  return pvVar1;
}


===== operator.delete @ 001010a0 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void operator_delete(void *param_1)

{
  operator_delete(param_1);
  return;
}


===== operator.new @ 001010b0 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void * operator_new(ulong param_1)

{
  void *pvVar1;
  
  pvVar1 = operator_new(param_1);
  return pvVar1;
}


===== operator.delete @ 001010c0 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void operator_delete(void *param_1,ulong param_2)

{
  operator_delete(param_1,param_2);
  return;
}


===== __stack_chk_fail @ 001010d0 ===== (GhidraScript)  

void __stack_chk_fail(void)

{
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}


===== exit @ 001010e0 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void exit(int __status)

{
                    /* WARNING: Subroutine does not return */
  exit(__status);
}


===== read @ 001010f0 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

ssize_t read(int __fd,void *__buf,size_t __nbytes)

{
  ssize_t sVar1;
  
  sVar1 = read(__fd,__buf,__nbytes);
  return sVar1;
}


===== puts @ 00101100 ===== (GhidraScript)  

/* WARNING: Unknown calling convention -- yet parameter storage is locked */

int puts(char *__s)

{
  int iVar1;
  
  iVar1 = puts(__s);
  return iVar1;
}


===== __isoc23_strtol @ 00101110 ===== (GhidraScript)  

void __isoc23_strtol(void)

{
  __isoc23_strtol();
  return;
}


===== __cxa_finalize @ 00101120 ===== (GhidraScript)  

void __cxa_finalize(void)

{
  __cxa_finalize();
  return;
}


===== FUN_00101130 @ 00101130 ===== (GhidraScript)  

void FUN_00101130(undefined8 param_1,undefined8 param_2,undefined8 param_3)

{
  undefined8 unaff_retaddr;
  undefined1 auStack_8 [8];
  
  __libc_start_main(FUN_00102004,unaff_retaddr,&stack0x00000008,0,0,param_3,auStack_8);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}


===== FUN_00101160 @ 00101160 ===== (GhidraScript)  

/* WARNING: Removing unreachable block (ram,0x00101173) */
/* WARNING: Removing unreachable block (ram,0x0010117f) */

void FUN_00101160(void)

{
  return;
}


===== FUN_00101190 @ 00101190 ===== (GhidraScript)  

/* WARNING: Removing unreachable block (ram,0x001011b4) */
/* WARNING: Removing unreachable block (ram,0x001011c0) */

void FUN_00101190(void)

{
  return;
}


===== _FINI_0 @ 001011d0 ===== (GhidraScript)  

void _FINI_0(void)

{
  if (DAT_00105048 != '\0') {
    return;
  }
  __cxa_finalize(PTR_LOOP_00105008);
  FUN_00101160();
  DAT_00105048 = 1;
  return;
}


===== _INIT_0 @ 00101210 ===== (GhidraScript)  

void _INIT_0(void)

{
  FUN_00101190();
  return;
}


===== FUN_00101219 @ 00101219 ===== (GhidraScript)  

int FUN_00101219(ulong param_1)

{
  long in_FS_OFFSET;
  int local_14;
  
  for (local_14 = 0; local_14 < 3; local_14 = local_14 + 1) {
    if (param_1 <= *(ulong *)(&DAT_00103010 + (long)local_14 * 8)) goto LAB_0010126f;
  }
  local_14 = -1;
LAB_0010126f:
  if (*(long *)(in_FS_OFFSET + 0x28) == *(long *)(in_FS_OFFSET + 0x28)) {
    return local_14;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}


===== FUN_00101285 @ 00101285 ===== (GhidraScript)  

ulong FUN_00101285(ulong param_1,ulong param_2)

{
  long in_FS_OFFSET;
  
  if (*(long *)(in_FS_OFFSET + 0x28) != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return param_1 ^ (param_2 << 7 | param_2 >> 0x39);
}


===== FUN_001012ce @ 001012ce ===== (GhidraScript)  

undefined8 * FUN_001012ce(ulong param_1)

{
  long lVar1;
  int iVar2;
  undefined8 *puVar3;
  undefined8 uVar4;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  iVar2 = FUN_00101219(param_1);
  if (iVar2 < 0) {
    puVar3 = operator_new(param_1);
  }
  else if (*(long *)(&DAT_00105070 + (long)iVar2 * 8) == 0) {
    if (DAT_00105060 + 0x4000U <
        (ulong)(*(long *)(&DAT_00103010 + (long)iVar2 * 8) + (long)DAT_00105068)) {
      puVar3 = operator_new(param_1);
    }
    else {
      puVar3 = DAT_00105068;
      DAT_00105068 = (undefined8 *)(*(long *)(&DAT_00103010 + (long)iVar2 * 8) + (long)DAT_00105068)
      ;
    }
  }
  else {
    puVar3 = *(undefined8 **)(&DAT_00105070 + (long)iVar2 * 8);
    uVar4 = FUN_00101285(*puVar3,puVar3);
    *(undefined8 *)(&DAT_00105070 + (long)iVar2 * 8) = uVar4;
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return puVar3;
}


===== FUN_00101418 @ 00101418 ===== (GhidraScript)  

void FUN_00101418(undefined8 *param_1,undefined8 param_2)

{
  long lVar1;
  int iVar2;
  undefined8 uVar3;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  iVar2 = FUN_00101219(param_2);
  if (iVar2 < 0) {
    operator_delete(param_1);
  }
  else {
    uVar3 = FUN_00101285(*(undefined8 *)(&DAT_00105070 + (long)iVar2 * 8),param_1);
    *param_1 = uVar3;
    *(undefined8 **)(&DAT_00105070 + (long)iVar2 * 8) = param_1;
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001014bb @ 001014bb ===== (GhidraScript)  

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_001014bb(void)

{
  long in_FS_OFFSET;
  undefined8 local_78 [4];
  undefined8 local_58 [4];
  undefined8 local_38 [5];
  long local_10;
  
  local_10 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_0010229a(local_78,&DAT_00103050);
  FUN_00102344(local_58,&DAT_00103050);
  FUN_001023ee(local_38);
  DAT_00105220 = local_78[0];
  _DAT_00105228 = local_58[0];
  _DAT_00105230 = local_38[0];
  FUN_001025e4(local_38);
  FUN_0010254a(local_58);
  FUN_001024b0(local_78);
  if (local_10 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010156e @ 0010156e ===== (GhidraScript)  

undefined8 FUN_0010156e(long *param_1)

{
  undefined8 uVar1;
  long in_FS_OFFSET;
  long *local_38;
  
  local_38 = &DAT_00105220;
  do {
    if (local_38 == (long *)0x105238) {
      uVar1 = 0;
LAB_001015e7:
      if (*(long *)(in_FS_OFFSET + 0x28) != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return uVar1;
    }
    if (*local_38 == *param_1) {
      uVar1 = 1;
      goto LAB_001015e7;
    }
    local_38 = local_38 + 1;
  } while( true );
}


===== FUN_001015fd @ 001015fd ===== (GhidraScript)  

void FUN_001015fd(void)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  setvbuf(stdin,(char *)0x0,2,0);
  setvbuf(stdout,(char *)0x0,2,0);
  setvbuf(stderr,(char *)0x0,2,0);
  DAT_00105060 = operator_new(0x4000);
  DAT_00105068 = DAT_00105060;
  FUN_001014bb();
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001016a9 @ 001016a9 ===== (GhidraScript)  

void FUN_001016a9(undefined8 param_1)

{
  ssize_t sVar1;
  long in_FS_OFFSET;
  undefined1 local_38 [40];
  long local_10;
  
  local_10 = *(long *)(in_FS_OFFSET + 0x28);
  printf("%s",param_1);
  sVar1 = read(0,local_38,0x1f);
  if (sVar1 < 1) {
                    /* WARNING: Subroutine does not return */
    exit(0);
  }
  local_38[sVar1] = 0;
  __isoc23_strtol(local_38,0,10);
  if (local_10 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101744 @ 00101744 ===== (GhidraScript)  

/* WARNING: Removing unreachable block (ram,0x001018d7) */
/* WARNING: Removing unreachable block (ram,0x001018f2) */

void FUN_00101744(void)

{
  long lVar1;
  long lVar2;
  char *pcVar3;
  undefined8 uVar4;
  long in_FS_OFFSET;
  long local_88;
  char local_58 [24];
  long local_40;
  
  local_40 = *(long *)(in_FS_OFFSET + 0x28);
  lVar1 = FUN_001016a9("Index (0-15): ");
  if (((lVar1 < 0) || (0xf < lVar1)) || (*(long *)(&DAT_001050a0 + lVar1 * 8) != 0)) {
    puts("Invalid.");
  }
  else {
    lVar2 = FUN_001016a9("Kind (0=cat, 1=dog): ");
    printf("Name: ");
    local_88 = read(0,local_58,0x17);
    if (local_88 < 0) {
      local_88 = 0;
    }
    local_58[local_88] = '\0';
    pcVar3 = strchr(local_58,10);
    if (pcVar3 != (char *)0x0) {
      *pcVar3 = '\0';
    }
    uVar4 = FUN_001012ce(0x20);
    if (lVar2 == 1) {
      uVar4 = FUN_001020db(0x20,uVar4);
      FUN_00102344(uVar4,local_58);
    }
    else {
      uVar4 = FUN_001020db(0x20,uVar4);
      FUN_0010229a(uVar4,local_58);
    }
    *(undefined8 *)(&DAT_001050a0 + lVar1 * 8) = uVar4;
    puts("Added.");
  }
  if (local_40 == *(long *)(in_FS_OFFSET + 0x28)) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}


===== FUN_0010194b @ 0010194b ===== (GhidraScript)  

void FUN_0010194b(void)

{
  long lVar1;
  long lVar2;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  lVar2 = FUN_001016a9("Index: ");
  if (((lVar2 < 0) || (0xf < lVar2)) || (*(long *)(&DAT_001050a0 + lVar2 * 8) == 0)) {
    puts("Invalid.");
  }
  else {
    (**(code **)(**(long **)(&DAT_001050a0 + lVar2 * 8) + 8))
              (*(undefined8 *)(&DAT_001050a0 + lVar2 * 8));
    FUN_00101418(*(undefined8 *)(&DAT_001050a0 + lVar2 * 8),0x20);
    puts("Removed.");
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101a36 @ 00101a36 ===== (GhidraScript)  

void FUN_00101a36(void)

{
  long lVar1;
  long in_FS_OFFSET;
  size_t local_48;
  undefined1 local_38 [40];
  long local_10;
  
  local_10 = *(long *)(in_FS_OFFSET + 0x28);
  lVar1 = FUN_001016a9("Index: ");
  if (((lVar1 < 0) || (0xf < lVar1)) || (*(long *)(&DAT_001050a0 + lVar1 * 8) == 0)) {
    puts("Invalid.");
  }
  else {
    printf("Bytes (up to 32): ");
    local_48 = read(0,local_38,0x20);
    if ((long)local_48 < 0) {
      local_48 = 0;
    }
    memcpy(*(void **)(&DAT_001050a0 + lVar1 * 8),local_38,local_48);
    puts("Poked.");
  }
  if (local_10 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101b27 @ 00101b27 ===== (GhidraScript)  

void FUN_00101b27(void)

{
  long lVar1;
  char cVar2;
  long lVar3;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  lVar3 = FUN_001016a9("Index: ");
  if (((lVar3 < 0) || (0xf < lVar3)) || (*(long *)(&DAT_001050a0 + lVar3 * 8) == 0)) {
    puts("Invalid.");
  }
  else {
    cVar2 = FUN_0010156e(*(undefined8 *)(&DAT_001050a0 + lVar3 * 8));
    if (cVar2 == '\x01') {
      (**(code **)**(undefined8 **)(&DAT_001050a0 + lVar3 * 8))
                (*(undefined8 *)(&DAT_001050a0 + lVar3 * 8));
    }
    else {
      puts("[protection] rejected: vtable pointer not in whitelist.");
    }
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101c12 @ 00101c12 ===== (GhidraScript)  

void FUN_00101c12(void)

{
  long lVar1;
  long lVar2;
  size_t __nbytes;
  undefined8 uVar3;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  lVar2 = FUN_001016a9("Index (0-15): ");
  if (((lVar2 < 0) || (0xf < lVar2)) || (*(long *)(&DAT_00105120 + lVar2 * 8) != 0)) {
    puts("Invalid.");
  }
  else {
    __nbytes = FUN_001016a9("Size: ");
    if (((long)__nbytes < 1) || (0x500 < (long)__nbytes)) {
      puts("Invalid size.");
    }
    else {
      uVar3 = FUN_001012ce(__nbytes);
      *(undefined8 *)(&DAT_00105120 + lVar2 * 8) = uVar3;
      *(size_t *)(&DAT_001051a0 + lVar2 * 8) = __nbytes;
      printf("Content: ");
      read(0,*(void **)(&DAT_00105120 + lVar2 * 8),__nbytes);
      puts("Added.");
    }
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101d55 @ 00101d55 ===== (GhidraScript)  

void FUN_00101d55(void)

{
  long lVar1;
  long lVar2;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  lVar2 = FUN_001016a9("Index: ");
  if (((lVar2 < 0) || (0xf < lVar2)) || (*(long *)(&DAT_00105120 + lVar2 * 8) == 0)) {
    puts("Invalid.");
  }
  else {
    FUN_00101418(*(undefined8 *)(&DAT_00105120 + lVar2 * 8),
                 *(undefined8 *)(&DAT_001051a0 + lVar2 * 8));
    puts("Removed.");
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101e18 @ 00101e18 ===== (GhidraScript)  

void FUN_00101e18(void)

{
  long lVar1;
  long lVar2;
  size_t __n;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  lVar2 = FUN_001016a9("Index: ");
  if (((lVar2 < 0) || (0xf < lVar2)) || (*(long *)(&DAT_00105120 + lVar2 * 8) == 0)) {
    puts("Invalid.");
  }
  else {
    write(1,"Note: ",6);
    __n = 0x20;
    if (*(ulong *)(&DAT_001051a0 + lVar2 * 8) < 0x21) {
      __n = *(ulong *)(&DAT_001051a0 + lVar2 * 8);
    }
    write(1,*(void **)(&DAT_00105120 + lVar2 * 8),__n);
    write(1,&DAT_0010311e,1);
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101f0c @ 00101f0c ===== (GhidraScript)  

void FUN_00101f0c(void)

{
  long lVar1;
  long lVar2;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  lVar2 = FUN_001016a9("Index: ");
  if (((lVar2 < 0) || (0xf < lVar2)) || (*(long *)(&DAT_001050a0 + lVar2 * 8) == 0)) {
    puts("Invalid.");
  }
  else {
    printf("%p\n",**(undefined8 **)(&DAT_001050a0 + lVar2 * 8));
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00101fb8 @ 00101fb8 ===== (GhidraScript)  

void FUN_00101fb8(void)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  puts("1) Add pet  2) Remove pet  3) Poke pet  4) Speak pet");
  puts("5) Add note 6) Remove note 7) Peek note 8) Exit");
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00102004 @ 00102004 ===== (GhidraScript)  

undefined8 FUN_00102004(void)

{
  long lVar1;
  undefined8 uVar2;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_001015fd();
  puts("=== Pet Shelter ===");
  do {
    FUN_00101fb8();
    uVar2 = FUN_001016a9(&DAT_001031a4);
    switch(uVar2) {
    default:
      puts("Invalid.");
      break;
    case 1:
      FUN_00101744();
      break;
    case 2:
      FUN_0010194b();
      break;
    case 3:
      FUN_00101a36();
      break;
    case 4:
      FUN_00101b27();
      break;
    case 5:
      FUN_00101c12();
      break;
    case 6:
      FUN_00101d55();
      break;
    case 7:
      FUN_00101e18();
      break;
    case 8:
      if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return 0;
    case 9:
      FUN_00101f0c();
    }
  } while( true );
}


===== FUN_001020db @ 001020db ===== (GhidraScript)  

undefined8 FUN_001020db(undefined8 param_1,undefined8 param_2)

{
  long in_FS_OFFSET;
  
  if (*(long *)(in_FS_OFFSET + 0x28) != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return param_2;
}


===== FUN_00102114 @ 00102114 ===== (GhidraScript)  

void FUN_00102114(void)

{
  long in_FS_OFFSET;
  
  if (*(long *)(in_FS_OFFSET + 0x28) != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010214a @ 0010214a ===== (GhidraScript)  

void FUN_0010214a(undefined8 *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  *param_1 = &PTR___cxa_pure_virtual_00104cd8;
  memset(param_1 + 1,0,0x18);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001021a4 @ 001021a4 ===== (GhidraScript)  

void FUN_001021a4(undefined8 *param_1,char *param_2)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  *param_1 = &PTR___cxa_pure_virtual_00104cd8;
  strncpy((char *)(param_1 + 1),param_2,0x17);
  *(undefined1 *)((long)param_1 + 0x1f) = 0;
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010220c @ 0010220c ===== (GhidraScript)  

void FUN_0010220c(undefined8 *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  *param_1 = &PTR___cxa_pure_virtual_00104cd8;
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010224c @ 0010224c ===== (GhidraScript)  

void FUN_0010224c(void *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_0010220c(param_1);
  operator_delete(param_1,0x20);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010229a @ 0010229a ===== (GhidraScript)  

void FUN_0010229a(undefined8 *param_1,undefined8 param_2)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_001021a4(param_1,param_2);
  *param_1 = &PTR_FUN_00104cb0;
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001022f2 @ 001022f2 ===== (GhidraScript)  

void FUN_001022f2(long param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  printf("%s says meow\n",param_1 + 8);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00102344 @ 00102344 ===== (GhidraScript)  

void FUN_00102344(undefined8 *param_1,undefined8 param_2)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_001021a4(param_1,param_2);
  *param_1 = &PTR_FUN_00104c88;
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010239c @ 0010239c ===== (GhidraScript)  

void FUN_0010239c(long param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  printf("%s says woof\n",param_1 + 8);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001023ee @ 001023ee ===== (GhidraScript)  

void FUN_001023ee(undefined8 *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_0010214a(param_1);
  *param_1 = &PTR_FUN_00104c60;
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010243a @ 0010243a ===== (GhidraScript)  

void FUN_0010243a(long param_1)

{
  long lVar1;
  code *pcVar2;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  pcVar2 = (code *)(*(ulong *)(param_1 + 8) ^ 0x5f3759df2f2f2f2f);
  if (pcVar2 != (code *)0x0) {
    (*pcVar2)(param_1 + 0x10);
  }
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001024b0 @ 001024b0 ===== (GhidraScript)  

void FUN_001024b0(undefined8 *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  *param_1 = &PTR_FUN_00104cb0;
  FUN_0010220c(param_1);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001024fc @ 001024fc ===== (GhidraScript)  

void FUN_001024fc(void *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_001024b0(param_1);
  operator_delete(param_1,0x20);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_0010254a @ 0010254a ===== (GhidraScript)  

void FUN_0010254a(undefined8 *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  *param_1 = &PTR_FUN_00104c88;
  FUN_0010220c(param_1);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00102596 @ 00102596 ===== (GhidraScript)  

void FUN_00102596(void *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_0010254a(param_1);
  operator_delete(param_1,0x20);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_001025e4 @ 001025e4 ===== (GhidraScript)  

void FUN_001025e4(undefined8 *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  *param_1 = &PTR_FUN_00104c60;
  FUN_0010220c(param_1);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== FUN_00102630 @ 00102630 ===== (GhidraScript)  

void FUN_00102630(void *param_1)

{
  long lVar1;
  long in_FS_OFFSET;
  
  lVar1 = *(long *)(in_FS_OFFSET + 0x28);
  FUN_001025e4(param_1);
  operator_delete(param_1,0x20);
  if (lVar1 != *(long *)(in_FS_OFFSET + 0x28)) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}


===== entry @ 0010269e ===== (GhidraScript)  

void processEntry entry(void)

{
                    /* WARNING: Could not recover jumptable at 0x001026bc. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)((DAT_00105010 ^ 0x426f67757341726d) + 0x1026a5))();
  return;
}


===== _DT_FINI @ 001026e0 ===== (GhidraScript)  

void _DT_FINI(void)

{
  return;
}


WARN  Decompiling 00106000, pcode error at 00106000: Unable to disassemble EXTERNAL block location: 00106000 (DecompileCallback)  
===== setvbuf @ 00106000 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

int setvbuf(FILE *__stream,char *__buf,int __modes,size_t __n)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106008, pcode error at 00106008: Unable to disassemble EXTERNAL block location: 00106008 (DecompileCallback)  
===== printf @ 00106008 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

int printf(char *__format,...)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106010, pcode error at 00106010: Unable to disassemble EXTERNAL block location: 00106010 (DecompileCallback)  
===== write @ 00106010 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

ssize_t write(int __fd,void *__buf,size_t __n)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106018, pcode error at 00106018: Unable to disassemble EXTERNAL block location: 00106018 (DecompileCallback)  
===== strchr @ 00106018 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

char * strchr(char *__s,int __c)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106020, pcode error at 00106020: Unable to disassemble EXTERNAL block location: 00106020 (DecompileCallback)  
===== strncpy @ 00106020 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

char * strncpy(char *__dest,char *__src,size_t __n)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106028, pcode error at 00106028: Unable to disassemble EXTERNAL block location: 00106028 (DecompileCallback)  
===== memset @ 00106028 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void * memset(void *__s,int __c,size_t __n)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106038, pcode error at 00106038: Unable to disassemble EXTERNAL block location: 00106038 (DecompileCallback)  
===== __libc_start_main @ 00106038 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void __libc_start_main(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106040, pcode error at 00106040: Unable to disassemble EXTERNAL block location: 00106040 (DecompileCallback)  
===== memcpy @ 00106040 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void * memcpy(void *__dest,void *__src,size_t __n)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106048, pcode error at 00106048: Unable to disassemble EXTERNAL block location: 00106048 (DecompileCallback)  
===== operator.delete @ 00106048 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void operator_delete(void *param_1)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106050, pcode error at 00106050: Unable to disassemble EXTERNAL block location: 00106050 (DecompileCallback)  
===== operator.new @ 00106050 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void * operator_new(ulong param_1)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106058, pcode error at 00106058: Unable to disassemble EXTERNAL block location: 00106058 (DecompileCallback)  
===== operator.delete @ 00106058 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void operator_delete(void *param_1,ulong param_2)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106060, pcode error at 00106060: Unable to disassemble EXTERNAL block location: 00106060 (DecompileCallback)  
===== __stack_chk_fail @ 00106060 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void __stack_chk_fail(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106068, pcode error at 00106068: Unable to disassemble EXTERNAL block location: 00106068 (DecompileCallback)  
===== exit @ 00106068 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

void exit(int __status)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106078, pcode error at 00106078: Unable to disassemble EXTERNAL block location: 00106078 (DecompileCallback)  
===== read @ 00106078 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

ssize_t read(int __fd,void *__buf,size_t __nbytes)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106080, pcode error at 00106080: Unable to disassemble EXTERNAL block location: 00106080 (DecompileCallback)  
===== puts @ 00106080 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Unknown calling convention -- yet parameter storage is locked */

int puts(char *__s)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106088, pcode error at 00106088: Unable to disassemble EXTERNAL block location: 00106088 (DecompileCallback)  
===== _ITM_deregisterTMCloneTable @ 00106088 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void _ITM_deregisterTMCloneTable(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106090, pcode error at 00106090: Unable to disassemble EXTERNAL block location: 00106090 (DecompileCallback)  
===== __gmon_start__ @ 00106090 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void __gmon_start__(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 00106098, pcode error at 00106098: Unable to disassemble EXTERNAL block location: 00106098 (DecompileCallback)  
===== __cxa_pure_virtual @ 00106098 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void __cxa_pure_virtual(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 001060a0, pcode error at 001060a0: Unable to disassemble EXTERNAL block location: 001060a0 (DecompileCallback)  
===== _ITM_registerTMCloneTable @ 001060a0 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void _ITM_registerTMCloneTable(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 001060a8, pcode error at 001060a8: Unable to disassemble EXTERNAL block location: 001060a8 (DecompileCallback)  
===== __isoc23_strtol @ 001060a8 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void __isoc23_strtol(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}


WARN  Decompiling 001060b0, pcode error at 001060b0: Unable to disassemble EXTERNAL block location: 001060b0 (DecompileCallback)  
===== __cxa_finalize @ 001060b0 ===== (GhidraScript)  

/* WARNING: Control flow encountered bad instruction data */

void __cxa_finalize(void)

{
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

