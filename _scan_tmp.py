import re, zipfile

z = zipfile.ZipFile("/tmp/base.apk")
names = z.namelist()
print("ASSETS:")
for n in names:
    if n.startswith("assets/"):
        print(" ", n)
print("LIBS:")
for n in names:
    if n.startswith("lib/"):
        print(" ", n)

data = z.read("classes.dex")
low = data.lower()

for kw in (b"speak", b"voice", b"microphone", b"texttospeech", b"speechsynthesis"):
    i = 0; found = []
    while len(found) < 5:
        j = low.find(kw, i)
        if j < 0: break
        chunk = data[max(0, j-60):j+80]
        txt = "".join(chr(c) if 32 <= c < 127 else "." for c in chunk)
        found.append(txt)
        i = j + len(kw)
    print(f"\nKW {kw.decode()}: showing {len(found)} contexts")
    for t in found:
        print("  ...", t, "...")

str_re = re.compile(rb"[\x20-\x7e]{5,}")
seen = []
for m in str_re.finditer(data):
    s = m.group().decode("ascii", "ignore")
    sl = s.lower()
    if len(s) <= 140 and any(k in sl for k in ("speak", "voice", "microphone")) and "http" not in sl:
        if s not in seen:
            seen.append(s)
print("\nSTRINGS speak/voice/mic (unique, first 40):")
for s in seen[:40]:
    print(" ", s)
print("total such strings:", len(seen))

ru = "озвуч".encode("utf-16le")
print("\nRU 'озвуч' utf16 in dex:", ru in data, "| in arsc:", ru in z.read("resources.arsc"))
print("DONE")
