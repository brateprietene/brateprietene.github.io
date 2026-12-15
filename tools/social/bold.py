import sys,unicodedata
def bold(s):
    out=[]
    for ch in s:
        d=unicodedata.normalize('NFD',ch); base,marks=d[0],d[1:]
        if base=='ı': base='i'
        if 'A'<=base<='Z': b=chr(0x1D5D4+ord(base)-65)
        elif 'a'<=base<='z': b=chr(0x1D5EE+ord(base)-97)
        else: b=base
        out.append(b+marks)
    return ''.join(out)
print(bold(sys.argv[1]))
