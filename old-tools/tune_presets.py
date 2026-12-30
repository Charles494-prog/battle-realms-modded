"""Rebuild the Steam presets with changed Buff Settings, starting from the Windows notes.
Each preset cell's buff category (from the Windows reports) is re-applied with the new percentages."""
import csv,glob,json,os,sys,collections,openpyxl,struct
REF=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__))
CH={
 "Health":("up",10,12),"Health regen":("up",10,12),"Stamina":("up",10,12),"Stamina recovery":("up",10,12),
 "Healing":("up",10,13),"Weapon damage":("up",10,12),"Fire damage":("up",10,11),"Poison damage":("up",10,11),
 "Stamina damage":("up",10,11),"Ability damage":("up",10,11),"Ability range":("up",10,12),
 "Ability cost":("down",10,11),"Ability effect strength":("bonus",10,11),"Ability yin/yang":("up",10,11),
 "Damage taken":("down",10,11),"Watchtower range":("up",20,23),"Watchtower vision (fog)":("up",20,int(os.environ.get("VISION","50"))),
 "Upgrade bonus":("bonus",10,int(os.environ.get("UPGRADE","50"))),
 "Kenji: health":("up",50,60),"Kenji: damage":("up",50,70),"Kenji: health regen":("up",25,30),"Kenji: stamina":("up",25,30),
}
def factor(kind,p): return 1+p/100 if kind=="up" else 1-p/100
cat={}; colcat=collections.defaultdict(collections.Counter); presets={}
for f in glob.glob(os.path.join(REF,"Report - *.csv")):
  rows=list(csv.DictReader(open(f,encoding="utf-8-sig"))); name=os.path.basename(f)[9:-4]
  presets[name]=[(r["Sheet"],int(r["ID"]),r["Column"],r["Old"],r["New"],r["Buff"]) for r in rows]
  for r in rows:
    cat[(r["Sheet"],int(r["ID"]),r["Column"])]=r["Buff"]
    if "Fast" not in r["Buff"] and "Kenji" not in r["Buff"]: colcat[(r["Sheet"],r["Column"])][r["Buff"]]+=1
sys.path.insert(0,os.path.expanduser("~/Games/battle-realms/Clan Buffs")); from brdat import Dat
_D=Dat(os.path.expanduser("~/Games/battle-realms/Clan Buffs/Original Battle Realms.dat"))
TMAP={"Data_Abilities":0,"Data_BattleGear":5,"Data_Buildings":9,"Data_Clans":12,"Data_Techniques":61,"Data_Units":69,"Data_Upgrades":75,"Data_Weapons":79,"Data_WorldVariables":81}
def isint(s,c):
  t=_D.tables[TMAP[s]]
  return c in t["cols"] and t["types"][t["cols"].index(c)]==4
wb0=openpyxl.load_workbook(os.path.join(HERE,"Original Battle Realms.xlsx"),read_only=True)
def origval(s,i,c,_cache={}):
  if s not in _cache:
    ws=wb0[s]; it=ws.iter_rows(values_only=True); hdr={h:k for k,h in enumerate(next(it))}
    _cache[s]=(hdr,{r[0]:r for r in it if r and r[0] is not None})
  hdr,rows=_cache[s]; return rows[i][hdr[c]]
for f in glob.glob(os.path.join(REF,"tools","_edits_*.json")):
  n=os.path.basename(f)[7:-5].replace("_"," ")
  if not n.startswith("Buffed"): n="Buffed "+n+" (normal pace)"
  out=[]
  for s,i,c,v in json.load(open(f)):
    b=cat.get((s,i,c))
    if b: b=" + ".join(p for p in b.split(" + ") if not p.startswith("Fast pace")) or None
    if not b and colcat.get((s,c)): b=colcat[(s,c)].most_common(1)[0][0]
    out.append((s,i,c,origval(s,i,c),v,b or "?"))
  presets[n]=out
for name,cells in sorted(presets.items()):
  wb=openpyxl.load_workbook(os.path.join(HERE,"Original Battle Realms.xlsx")); idx={}; changed=0
  for s,i,c,old,new,buff in cells:
    old=float(old); new=float(new); v=new
    for comp in buff.split(" + "):
      if comp in CH:
        k,a,b=CH[comp]
        if k=="bonus": v=old+(v-old)*b/a
        else: v=v*factor(k,b)/factor(k,a)
    if old==-1: v=-1
    if buff=="Watchtower limit" and ("Keep" in str(origval(s,i,"Name")) or "Peasant Hut" in str(origval(s,i,"Name"))): v=old
    if isint(s,c) and buff!="Watchtower limit" and abs(v-new)>1e-9: v=round(v)
    v=int(v) if float(v).is_integer() else round(v,6)
    if s not in idx:
      ws=wb[s]; idx[s]=({cl.value:cl.column for cl in ws[1]},{r[0].value:r[0].row for r in ws.iter_rows(min_row=2) if r[0].value is not None})
    hdr,rows=idx[s]; wb[s].cell(rows[i],hdr[c]).value=v; changed+=abs(v-new)>1e-9
  wb.save(os.path.join(HERE,name+".xlsx")); print(f"{name}: {len(cells)} cells, {changed} changed by the new settings")
p=os.path.join(HERE,"Buffed Battle_Realms_F.exe"); d=bytearray(open(p,"rb").read())
old=struct.pack("<f",0.3); i=d.find(old,0x647000-0x647000+len(d)-0x1000)
if i<0: print('Exe already patched (35%)')
else: d[i:i+4]=struct.pack('<f',0.35)

open(p,"wb").write(d); print("Exe: hut speed 35%")
CID={"Dragon":0,"Lotus":2,"Serpent":3,"Wolf":5}
for n,c in CID.items():
  f=os.path.join(HERE,f"Buffed {n} (normal pace).xlsx"); wb=openpyxl.load_workbook(f); ws=wb["Data_Clans"]
  hdr={x.value:x.column for x in ws[1]}
  for row in ws.iter_rows(min_row=2):
    if row[0].value==c:
      r=row[0].row; ws.cell(r,hdr["FastUnitPercent"]).value=0.007508
      ws.cell(r,hdr["MinTimeToCreatePeasant"]).value=7.04; ws.cell(r,hdr["MaxTimeToCreatePeasant"]).value=132
  wb.save(f)
print("Normal-pace peasant timers aligned with the ini (buffed clan only).")
