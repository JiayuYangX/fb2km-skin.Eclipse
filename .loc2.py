p = "dark/landscape-16-12-2000x1500.txt"
raw = open(p, "rb").read()
text = raw[2:].decode("utf-16-le", "ignore") if raw[:2] in (b"\xff\xfe",) else raw.decode("utf-8", "ignore")
lines = text.replace("\r\n", "\n").split("\n")
for n in range(394, 420):
    print(f"  {n+1:4}: {lines[n].strip()[:120]}")
