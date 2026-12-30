import csv, sys, os, openpyxl

def table(path):
    book = openpyxl.load_workbook(path, read_only=True)
    out = {}
    for s in book:
        rows = [list(r) for r in s.iter_rows(values_only=True)]
        while rows and all(v is None for v in rows[-1]):
            rows.pop()
        out[s.title] = rows
    return out

def main(original, preset, out):
    a, b = table(original), table(preset)
    rows = []
    for sheet, new in b.items():
        old = a[sheet]
        if len(old) != len(new):
            sys.exit(f"{sheet}: different number of rows")
        for r, (x, y) in enumerate(zip(old, new), 1):
            for c in range(max(len(x), len(y))):
                p = x[c] if c < len(x) else None
                q = y[c] if c < len(y) else None
                if p != q:
                    rows.append([sheet, r, y[0], y[1] if len(y) > 1 else "", new[0][c], p, q])
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Sheet", "Row", "ID", "Name", "Column", "Old", "New"])
        w.writerows(rows)
    print(os.path.basename(out), len(rows))

if __name__ == "__main__":
    main(*sys.argv[1:4])
