import glob
for f in glob.glob("dark/*.txt"):
    raw = open(f, "rb").read()
    text = raw[2:].decode("utf-16-le", "ignore") if raw[:2] in (b"\xff\xfe",) else raw.decode("utf-8", "ignore")
    for i, line in enumerate(text.replace("\r\n", "\n").split("\n")):
        if "Location" in line or "location" in line.lower():
            print(f"  {f}:{i+1}  {line.strip()[:120]}")
            print(f"     下一行: {text.replace(chr(13)+chr(10), chr(10)).split(chr(10))[i+1].strip()[:120]}")
