"""Builds the buff presets for the Steam Battle Realms from the Windows "Clan Buffs" notes.
Usage: python build_presets.py <windows Clan Buffs folder>   (needs openpyxl)"""
import csv,glob,json,os,sys,collections,openpyxl
REF=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__))
ORIG=os.path.join(HERE,"Original Battle Realms.xlsx")
presets={}; old={}
for f in glob.glob(os.path.join(REF,"Report - *.csv")):
  rows=list(csv.DictReader(open(f,encoding="utf-8-sig")))
  presets[os.path.basename(f)[9:-4]]=[(r["Sheet"],int(r["ID"]),r["Column"],r["New"]) for r in rows]
  for r in rows: old[(r["Sheet"],int(r["ID"]),r["Column"])]=r["Old"]
for f in glob.glob(os.path.join(REF,"tools","_edits_*.json")):
  n=os.path.basename(f)[7:-5].replace("_"," ")
  if not n.startswith("Buffed"): n="Buffed "+n+" (normal pace)"
  presets[n]=[(s,i,c,v) for s,i,c,v in json.load(open(f))]
def num(v):
  v=float(v); return int(v) if v.is_integer() else v
for name,edits in sorted(presets.items()):
  wb=openpyxl.load_workbook(ORIG); idx={}; miss=collections.Counter(); mism=0; n=0
  for s,i,c,v in edits:
    ws=wb[s]
    if s not in idx:
      hdr={cell.value:cell.column for cell in ws[1]}
      rows={r[0].value:r[0].row for r in ws.iter_rows(min_row=2) if r[0].value is not None}
      idx[s]=(hdr,rows)
    hdr,rows=idx[s]
    if c not in hdr or i not in rows: miss[f"{s}.{c}"]+=1; continue
    cell=ws.cell(rows[i],hdr[c])
    if (s,i,c) in old and abs(float(cell.value or 0)-float(old[(s,i,c)]))>1e-4: mism+=1
    cell.value=num(v); n+=1
  wb.save(os.path.join(HERE,name+".xlsx"))
  print(f"{name}: {n} changes" + (f", missing {dict(miss)}" if miss else "") + (f", {mism} base values differed from the notes" if mism else ""))
