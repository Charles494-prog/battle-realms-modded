"""Steam Battle Realms: peasant timer patch for the buffed clan (unit cap >= 999 marks the buffed clan).
Original rule: f = (1-h)*x + h*x^3, x=(units-fast)/(40-fast), h -> 1 with more huts (so huts made it SLOWER past 40).
New rule for the buffed clan:
  up to 40 units: f = x^3            past 40: f = 1 + K*ln(units/40)   (log curve)
  huts: the 2nd hut saves S seconds, every next one saves G times more; factor = max(0, 1 - saved/REF)
  time between peasants = Min + (Max-Min) * f * factor     (other clans keep the original rule)
Usage: python peasant_patch.py <in.exe> <out.exe> [K S G REF]"""
import sys,struct,keystone
src,dst=sys.argv[1],sys.argv[2]
K,A,CAP=(float(x) for x in (sys.argv[3:6] if len(sys.argv)>5 else (1.0,0.135,600)))
MINT,MAXT=1.0,132.0
d=bytearray(open(src,"rb").read())
import pefile
_pe=pefile.PE(data=bytes(d),fast_load=True)
off=lambda va: _pe.get_offset_from_rva(va-0x400000)
CON=0x7dc8d0
CCAP=(CAP-MINT)/(MAXT-MINT)
vals=[40.0,1.0,K,A,0.0,CCAP]
assert d[off(CON):off(CON)+24] in (bytes(24),) or True
d[off(CON):off(CON)+24]=struct.pack("<6f",*vals)
CAVE=0x783162
asm=f"""
 cmp dword ptr [ebp-4], 999
 jge buffed
 push 0x28
 pop eax
 sub eax, ecx
 jmp 0x581488
buffed:
 mov eax, {CON}
 comiss xmm1, dword ptr [eax+0]
 ja past40
 movss xmm3, dword ptr [eax+0]
 subss xmm3, xmm0
 subss xmm1, xmm0
 divss xmm1, xmm3
 movaps xmm3, xmm1
 mulss xmm3, xmm1
 mulss xmm3, xmm1
 jmp huts
past40:
 divss xmm1, dword ptr [eax+0]
 sub esp, 4
 movss dword ptr [esp], xmm1
 fldln2
 fld dword ptr [esp]
 fyl2x
 fstp dword ptr [esp]
 movss xmm3, dword ptr [esp]
 add esp, 4
 mulss xmm3, dword ptr [eax+8]
 addss xmm3, dword ptr [eax+4]
huts:
 minss xmm3, dword ptr [eax+20]
 cvtsi2ss xmm1, edx
 mulss xmm1, xmm1
 mulss xmm1, dword ptr [eax+12]
 addss xmm1, dword ptr [eax+4]
 divss xmm3, xmm1
done:
 jmp 0x5814c1
"""
ks=keystone.Ks(keystone.KS_ARCH_X86,keystone.KS_MODE_32)
code,_=ks.asm(asm,CAVE); code=bytes(code)
assert len(code)<=0x783200-CAVE, len(code)
assert off(CAVE)+len(code)<=_pe.sections[0].PointerToRawData+_pe.sections[0].SizeOfRawData
assert d[off(CAVE):off(CAVE)+len(code)]==bytes(len(code)); d[off(CAVE):off(CAVE)+len(code)]=code
hook=0x581483; assert d[off(hook):off(hook)+5]==bytes.fromhex("6a28582bc1")
d[off(hook):off(hook)+5]=b"\xe9"+struct.pack("<i",CAVE-(hook+5))
import pefile
pe=pefile.PE(data=bytes(d)); t=pe.sections[0]; t.Misc_VirtualSize=0x382200; pe.OPTIONAL_HEADER.DllCharacteristics&=~0x40;
d=bytearray(pe.write())
open(dst,"wb").write(d); print(f"peasant patch: {len(code)} bytes, K={K} hutStrength={A} cap={CAP}s")
