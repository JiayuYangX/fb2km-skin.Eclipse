import glob
for f in glob.glob("light/*.txt"):
    raw = open(f, "rb").read()
    # 按 UTF-16LE 解，与 viewer 一致
    text = raw[2:].decode("utf-16-le", "ignore") if raw[:2] in (b"\xff\xfe",) else raw.decode("utf-16-le", "ignore")
    for i, line in enumerate(text.replace("\r\n", "\n").split("\n")):
        if "Halo" in line or "Overture" in line:
            print(f"  {f}:{i+1}  {line.strip()[:110]}")
