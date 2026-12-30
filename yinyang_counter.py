#!/usr/bin/env python3
"""Shows your real yin/yang count while Battle Realms runs (the HUD stops at 10 orbs).
Small always-on-top window in the top-left corner; falls back to printing in the terminal."""
import struct,subprocess,time,sys
def pid():
    out=subprocess.run(['pgrep','Battle_Realms_F'],capture_output=True,text=True).stdout.split()
    return int(out[-1]) if out else None
def read():
    p=pid()
    if not p: return None
    try:
        with open(f'/proc/{p}/mem','rb') as f:
            f.seek(0x849750); base,=struct.unpack('<I',f.read(4))
            f.seek(0x849780); me,=struct.unpack('<I',f.read(4))
            f.seek(base+me*0x5e8+0x2e8); yin,yang=struct.unpack('<2I',f.read(8))
        return yin,yang
    except Exception: return None
def text():
    v=read()
    if v is None: return 'Battle Realms not running'
    yin,yang=v
    return f'Yin {yin}' if yin>=yang else f'Yang {yang}'
try:
    import tkinter as tk
    r=tk.Tk(); r.overrideredirect(True); r.attributes('-topmost',True); r.geometry('+10+10')
    l=tk.Label(r,font=('Sans',16,'bold'),fg='white',bg='black',padx=8,pady=2); l.pack()
    l.bind('<Button-3>',lambda e:r.destroy())
    seen=[False,0]
    def tick():
        if pid(): seen[0]=True; seen[1]=0
        else:
            seen[1]+=1
            if (seen[0] and seen[1]>=6) or seen[1]>=240: r.destroy(); return
        l.config(text=text()); r.lift(); r.after(500,tick)
    tick(); r.mainloop()
except Exception:
    last=None
    while True:
        t=text()
        if t!=last: print(t,flush=True); last=t
        time.sleep(0.5)
