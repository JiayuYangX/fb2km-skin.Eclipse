import glob
tests = ["Halo", "Overture", "music/"]
for f in glob.glob("light/*.txt") + glob.glob("dark/*.txt"):
    raw = open(f, "rb").read()
    text = raw[2:].decode("utf-16-le", "ignore") if raw[:2] in (b"\xff\xfe",) else raw.decode("utf-8", "ignore")
    for i, line in enumerate(text.replace("\r\n", "\n").split("\n")):
        if any(t in line for t in tests):
            print(f"  {f}:{i+1}  {line.strip()[:120]}")
