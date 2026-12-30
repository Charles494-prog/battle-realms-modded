"""Steam Battle Realms: yin/yang patch for the buffed clan (ported from the Windows 'Buffed Battle_Realms_F.exe').
For the buffed clan's player (unit cap >= 999 marker): the yin and yang cap goes from 10 to 999 at all four
clamp sites (the HUD still draws 10, the hover tooltip shows the real count, and damage uses the real count),
and the points needed per yin/yang are multiplied by COST (default 0.5, same as Windows).
Code lives in the .rdata slack after the peasant constants; .rdata is marked executable.
Usage: python yinyang_patch.py <in.exe> <out.exe> [COST]"""
import sys,struct,keystone,pefile
src,dst=sys.argv[1],sys.argv[2]; COST=float(sys.argv[3]) if len(sys.argv)>3 else 0.5
pe=pefile.PE(src); rd=[s for s in pe.sections if s.Name.startswith(b'.rdata')][0]
rd.Misc_VirtualSize=rd.SizeOfRawData; rd.Characteristics|=0x20000000|0x20
d=bytearray(pe.write()); pe=pefile.PE(data=bytes(d),fast_load=True)
off=lambda va: pe.get_offset_from_rva(va-0x400000)
BASE=0x7dc900; HALF=BASE
asm=f"""
 capfn:
 push ecx
 push edx
 push dword ptr [esp+0xc]
 call 0x585919
 test eax,eax
 je no
 mov eax,[eax+0xa4]
 cmp eax,5
 ja no
 mov edx,[0x848000]
 mov eax,[edx+eax*4]
 cmp eax,[0x847df0]
 jae no
 imul eax,eax,0x120
 add eax,[0x847ef8]
 cmp dword ptr [eax+0x7c],999
 jb no
 mov eax,999
 jmp out
 no:
 mov eax,10
 out:
 pop edx
 pop ecx
 ret 4
 c1:
 push eax
 push dword ptr [esi+0x6c]
 call capfn
 mov ecx,eax
 pop eax
 cmp eax,ecx
 jmp 0x584644
 c2:
 push eax
 push dword ptr [esi+0x6c]
 call capfn
 mov ecx,eax
 pop eax
 cmp eax,ecx
 jmp 0x58474b
 c3:
 push dword ptr [ecx+0x6c]
 call capfn
 cmp edx,eax
 jmp 0x584770
 c4:
 push dword ptr [ecx+0x6c]
 call capfn
 cmp edx,eax
 jmp 0x58479c
 c5:
 push dword ptr [edi+0x6c]
 call capfn
 cmp eax,999
 jne s5
 mulss xmm1,dword ptr [{HALF}]
 s5:
 movss dword ptr [edi+0x2f8],xmm1
 jmp 0x5850c2
"""
CODE=BASE+4
ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
code,_=ks.asm(asm,CODE); code=bytes(code)
lab={}
for name in ['c1','c2','c3','c4','c5']:
    pre=asm.split(f' {name}:')[0]+f' {name}:\n nop'
    c,_=ks.asm(pre,CODE); lab[name]=CODE+len(c)-1
end=CODE+len(code); assert end<=0x7dca00, hex(end)
assert d[off(BASE):off(end)]==bytes(end-BASE), 'slack not empty'
d[off(BASE):off(BASE)+4]=struct.pack('<f',COST); d[off(CODE):off(end)]=code
sites={0x58463f:('c1',bytes.fromhex('6a0a593bc1'),5),0x584746:('c2',bytes.fromhex('6a0a593bc1'),5),
       0x58476b:('c3',bytes.fromhex('6a0a583bd0'),5),0x584797:('c4',bytes.fromhex('6a0a583bd0'),5),
       0x5850ba:('c5',bytes.fromhex('f30f118ff8020000'),8)}
for va,(n,orig,ln) in sites.items():
    assert d[off(va):off(va)+ln]==orig,(hex(va),d[off(va):off(va)+ln].hex())
    d[off(va):off(va)+ln]=b'\xe9'+struct.pack('<i',lab[n]-(va+5))+b'\x90'*(ln-5)
open(dst,'wb').write(d); print(f'yin/yang patch: {len(code)} bytes at {CODE:#x}, cap 999, cost x{COST}')

d=bytearray(open(dst,'rb').read())
CAPFN=CODE
def put(va,src):
    c=bytes(ks.asm(src,va)[0]); assert d[off(va):off(va)+len(c)]==bytes(len(c)) or va<0x700000, hex(va); d[off(va):off(va)+len(c)]=c; return va+len(c)
LOAD=end
e2=put(LOAD,f"call 0x6943d6\n test eax,eax\n je o\n push esi\n call {CAPFN:#x}\n cmp ah,3\n jne o\n mov dword ptr [edi],999\n o: jmp 0x5826ce")
assert e2<=0x7dca00, hex(e2)
assert d[off(0x5826c9):off(0x5826c9)+5]==bytes.fromhex('e8')+struct.pack('<i',0x6943d6-0x5826ce)
d[off(0x5826c9):off(0x5826c9)+5]=b'\xe9'+struct.pack('<i',LOAD-0x5826ce)
SLACK=0x7831e6
assert d[off(SLACK):off(SLACK)+0x1a]==bytes(0x1a)
assert d[off(0x4cc4f4):off(0x4cc508)]==bytes.fromhex('558bec8b45088b4d0c890c8580fc86005dc20800')
e3=put(SLACK,"mov ecx,[esp+8]\n cmp ah,3\n cmove ecx,eax\n mov eax,[esp+4]\n mov [eax*4+0x86fc80],ecx\n ret 8")
assert e3<=0x783200, hex(e3)
c=bytes(ks.asm(f"push dword ptr [esp+4]\n call {CAPFN:#x}\n jmp {SLACK:#x}",0x4cc4f4)[0]); assert len(c)<=20
d[off(0x4cc4f4):off(0x4cc4f4)+len(c)]=c
open(dst,'wb').write(d); print('unit cap 999 for the buffed player (setter + save load)')
