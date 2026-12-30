import csv, glob, hashlib, os, subprocess, sys, tempfile, openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "Original Battle Realms.xlsx")
EXE = os.path.join(HERE, "Original Battle_Realms_F.exe")
KNOWN = "aeda09a047795ae4a067eeeddef19b119f730be101ba9cba2c06464e600b0900"
CAP = [(0xE6974, "734a", "9090"), (0xEB514, "7350", "9090"), (0xF30DA, "72", "eb"), (0x1EEFF2, "72", "eb")]

def value(text):
    if text == "":
        return None
    try:
        n = float(text)
    except ValueError:
        return text
    return int(n) if n.is_integer() and "." not in text and "e" not in text.lower() else n

def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 1e-6
    return (a or None) == (b or None)

def preset(path):
    name = os.path.basename(path)[:-4]
    book = openpyxl.load_workbook(XLSX)
    heads = {}
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        sheet = book[r["Sheet"]]
        cols = heads.setdefault(r["Sheet"], {c.value: c.column for c in sheet[1]})
        cell = sheet.cell(int(r["Row"]), cols[r["Column"]])
        if not same(cell.value, value(r["Old"])):
            sys.exit(f"{name}: {r['Sheet']} row {r['Row']} {r['Column']} is {cell.value}, expected {r['Old']}. This is a different game version, so this preset was not saved.")
        cell.value = value(r["New"])
    book.save(os.path.join(HERE, name + ".xlsx"))
    print(f"{name}: {len(rows)} changes")

def exe():
    data = bytearray(open(EXE, "rb").read())
    if hashlib.sha256(data).hexdigest() != KNOWN:
        sys.exit("This game program is a different version, or it is already changed. Nothing was saved.")
    for at, old, new in CAP:
        data[at:at + len(new) // 2] = bytes.fromhex(new)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        plain, half, done = (os.path.join(tmp, n) for n in ("NoBuildingCap Battle_Realms_F.exe", "half.exe", "Buffed Linux Battle_Realms_F.exe"))
        with open(plain, "wb") as f:
            f.write(data)
        subprocess.run([sys.executable, os.path.join(HERE, "peasant_patch.py"), plain, half], check=True)
        subprocess.run([sys.executable, os.path.join(HERE, "yinyang_patch.py"), half, done], check=True)
        for f in (plain, done):
            os.replace(f, os.path.join(HERE, os.path.basename(f)))
    print("Patched game: ready")

if __name__ == "__main__":
    for need in (XLSX, EXE):
        if not os.path.exists(need):
            sys.exit(f"Missing: {os.path.basename(need)}. See the steps in README.md.")
    exe()
    for p in sorted(glob.glob(os.path.join(HERE, "presets", "*.csv"))):
        preset(p)
