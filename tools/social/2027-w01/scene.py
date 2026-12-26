import re,sys
P='tools/social/ilustratii.py'
src=open(P,encoding='utf-8').read()
new=r'''
def bub(x,y,w,h,inner,k=1,fill='#fff'): return f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="34" fill="{fill}"/><path d="M{x+w*(.3 if k>0 else .7)},{y+h-4} l{-26*k},40 l{62*k},-40z" fill="{fill}"/>{inner}</g>'
def coat(x,y,w,h): return torso(x,y,w,h,'#fff')+f'<path d="M{x-44},{y+2} L{x},{y+84} L{x+44},{y+2} Z" fill="#6FA7B5"/><path d="M{x-48},{y} L{x-4},{y+114} L{x-64},{y+84}Z M{x+48},{y} L{x+4},{y+114} L{x+64},{y+84}Z" fill="#E3EBED"/>'
# A doua opinie
s='<rect width="1080" height="1080" fill="#E4EFE6"/><circle cx="540" cy="690" r="350" fill="#F4F8EF"/>'
x,y,r=205,600,74;sk=SK[1]
s+=neck(x,y,r,sk)+coat(x,712,270,330)+head(x,y,r,sk)+shorthair(x,y,r,'#5B5149')+face(x,y,r,dx=12)
x,y=875,600;sk=SK[3]
s+=longback(x,y,r,'#3B3230')+neck(x,y,r,sk)+coat(x,712,260,330)+head(x,y,r,sk)+fringe(x,y,r,'#3B3230')+face(x,y,r,dx=-12)
s+=bub(150,350,210,130,'<path d="M190,392 h130 M190,418 h130 M190,444 h80" stroke="#6FA7B5" stroke-width="11" stroke-linecap="round"/>',1)
s+=bub(720,350,210,130,'<path d="M760,392 h130 M760,418 h90 M760,444 h120" stroke="#D9775A" stroke-width="11" stroke-linecap="round"/>',-1)
x,y,r=540,640,84;sk=SK[0]
s+=torso(x,764,300,330,'#D9775A')+neck(x,y,r,sk)+head(x,y,r,sk)+shorthair(x,y,r,'#8A4B2D')+face(x,y,r)
s+='<rect x="0" y="960" width="1080" height="120" fill="#C99A6B"/><rect x="0" y="960" width="1080" height="14" fill="#DDB287"/>'
s+='<g transform="rotate(-3 540 890)"><path d="M424,824 h84 l16,18 h132 v136 h-232z" fill="#E0B04A"/><rect x="438" y="812" width="196" height="120" rx="6" fill="#fff"/><path d="M462,838 h120 M462,860 h146" stroke="#b9c4c9" stroke-width="8" stroke-linecap="round"/><path d="M416,872 h248 l-12,108 h-224z" fill="#F0C869"/>'+heart(540,926,.75,'#A9573A')+'</g>'
s+=arm('M412,846 C376,910 396,940 428,934','#C5644A',436,932,sk,44)+arm('M668,846 C704,910 684,940 652,934','#C5644A',644,932,sk,44)
S['a30']=dict(svg=s,t='A doua opinie medicală:<br><em>un drept, nu o jignire</em>',p='Ia cu tine dosarul și <b>întrebările</b>.',c='l')

# Cel care are grija
s='<rect width="1080" height="1080" fill="#FBE6CF"/><circle cx="520" cy="690" r="340" fill="#FDF3E3"/>'
s+='<rect x="790" y="380" width="210" height="250" rx="12" fill="#F0DDBF"/><rect x="806" y="396" width="178" height="218" rx="6" fill="#BFDDE6"/><circle cx="930" cy="450" r="30" fill="#FFF1CF"/><path d="M806,560 Q880,500 984,556 V614 H806Z" fill="#8DB89A"/><rect x="890" y="396" width="10" height="218" fill="#F0DDBF"/>'
s+='<rect x="215" y="610" width="440" height="410" rx="95" fill="#4F8A72"/><rect x="160" y="790" width="125" height="240" rx="58" fill="#417660"/><rect x="588" y="790" width="125" height="240" rx="58" fill="#417660"/>'
x,y,r=435,600,84;sk=SK[0]
s+=longback(x,y,r,'#7A432B')+torso(x,722,280,300,'#6F93B8')+neck(x,y,r,sk)+head(x,y,r,sk)+fringe(x,y,r,'#7A432B')+face(x,y,r,'closed')
s+='<path d="M268,1080 C262,930 330,890 435,892 C540,890 606,930 602,1080Z" fill="#E7A86F"/><path d="M285,970 h300 M278,1020 h314" stroke="#D08B52" stroke-width="8" stroke-dasharray="22 16"/>'
s+=mug(435,872,'#A9573A')+arm('M322,790 C290,870 330,900 392,868','#5F84AB',404,858,sk,46)+arm('M548,790 C580,870 540,900 478,868','#5F84AB',466,858,sk,46)
x,y,r=800,640,76;sk=SK[2]
s+=torso(x,752,250,340,'#E0B04A')+neck(x,y,r,sk)+head(x,y,r,sk)+shorthair(x,y,r,'#2F2A29')+face(x,y,r,dx=-14)
s+='<g><ellipse cx="800" cy="905" rx="96" ry="20" fill="#8E3F2C"/><path d="M704,905 h192 v56 q0,36 -40,36 h-112 q-40,0 -40,-36z" fill="#B65A43"/><ellipse cx="800" cy="903" rx="80" ry="13" fill="#F2C36B"/><path d="M776,872 q-12,-16 0,-32 M806,872 q-12,-16 0,-32 M834,872 q-12,-16 0,-32" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
s+=arm('M692,846 C660,900 664,940 694,944','#CF9D38',702,944,sk,42)+arm('M908,846 C940,900 936,940 906,944','#CF9D38',898,944,sk,42)
s+=heart(620,520,.8,'#D9775A')+heart(668,468,.45,'#D9775A',.7)+'<rect x="0" y="1010" width="1080" height="70" fill="#E9BE92"/>'
S['a09']=dict(svg=s,t='Cine are grijă<br><em>de cel care are grijă?</em>',p='<b>15–30 de minute</b> pe zi, doar pentru tine',c='l')

# Cancer rar
s='<rect width="1080" height="1080" fill="#DCE9F0"/><circle cx="540" cy="680" r="350" fill="#EDF5F8"/>'
cx,cy=540,650
pts=[(150,500),(930,500),(110,760),(970,760)]
for X,Y in pts: s+=f'<path d="M{cx},{cy} L{X},{Y}" stroke="#7FA8BC" stroke-width="7" stroke-dasharray="2 18" stroke-linecap="round"/>'
def mini(X,Y,sk,h,c,lng=0):
    r=40; i=(longback(X,Y-4,r,h) if lng else '')+torso(X,Y+56,130,60,c)+neck(X,Y-4,r,sk)+head(X,Y-4,r,sk)+(fringe(X,Y-4,r,h) if lng else shorthair(X,Y-4,r,h))+face(X,Y-4,r)
    return f'<clipPath id="k{X}{Y}"><circle cx="{X}" cy="{Y}" r="86"/></clipPath><circle cx="{X}" cy="{Y}" r="94" fill="#15456f"/><circle cx="{X}" cy="{Y}" r="86" fill="#F7F3EA"/><g clip-path="url(#k{X}{Y})">{i}</g>'
s+=mini(150,500,SK[2],'#2F2A29','#3E8E86')+mini(930,500,SK[3],'#C28A4A','#fff',1)+mini(110,760,SK[0],'#8A4B2D','#fff',1)+mini(970,760,SK[1],'#A9A49C','#6FA7B5')
s+='<rect x="262" y="545" width="556" height="205" rx="44" fill="#15456f"/><text x="540" y="668" text-anchor="middle" font-family="Lora" font-weight="600" font-size="118" fill="#FFF6E6">4.500+</text><text x="540" y="722" text-anchor="middle" font-family="SS" font-weight="600" font-size="37" fill="#FFD08A">cazuri discutate</text>'
x,y,r=540,850,70;sk=SK[0]
s+=torso(x,944,300,200,'#fff')+f'<path d="M{x-40},946 L{x},1010 L{x+40},946Z" fill="#6FA7B5"/>'+neck(x,y,r,sk)+head(x,y,r,sk)+shorthair(x,y,r,'#5A3A28')+face(x,y,r,'smile')
S['a13']=dict(svg=s,t='Un cancer rar la cabinet?<br><em>Nu discuta cazul singur</em>',p='<b>Experți din Europa</b> discută împreună boli rare și complexe',c='l')

'''
i=src.index("F=''.join(f\"@font-face")
code=(src[:i]+new+src[i:]).replace("os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')","'/home/claude/brateprietene.github.io'")
exec(compile(code,'x','exec'))
