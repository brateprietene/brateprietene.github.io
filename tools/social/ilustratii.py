# Imaginile ilustrate ale postărilor (1080×1080). Folosire: python3 ilustratii.py [dosar_iesire] [cheie ...]
# Fiecare scenă e în S['cheie']: svg, t (titlu, <em> pe rândul 2), p (o singură idee), e (episod), c ('l' fundal deschis / 'd' închis), fr (logo în dreapta).
# Pentru o postare nouă: adaugă o scenă, folosind funcțiile de personaje de mai jos. Regulile sunt în README.md.
import math,random,asyncio,sys,os
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
OUT=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else 'ilustratii-out')
KEYS=sys.argv[2:]
SK=['#F2C9A5','#E3AE86','#C98F66','#F6D6B8']
def torso(x,y,w,h,c,extra=''):
    return f'<path d="M{x-w/2},{y+h} C{x-w/2},{y+h*.45} {x-w/2},{y+18} {x-w*.2},{y} L{x+w*.2},{y} C{x+w/2},{y+18} {x+w/2},{y+h*.45} {x+w/2},{y+h} Z" fill="{c}" {extra}/>'
def arm(d,c,hx,hy,sk,w=46):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/><circle cx="{hx}" cy="{hy}" r="{w*.46}" fill="{sk}"/>'
def face(x,y,r,mood='smile',dx=0,col='#4a3328'):
    e=r*.36; s=''
    if mood=='closed':
        for k in(-1,1): s+=f'<path d="M{x+dx+k*e-9},{y-2} q9,9 18,0" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round"/>'
    else:
        for k in(-1,1): s+=f'<circle cx="{x+dx+k*e}" cy="{y}" r="{r*.075}" fill="{col}"/>'
    for k in(-1,1): s+=f'<circle cx="{x+dx+k*r*.58}" cy="{y+r*.3}" r="{r*.17}" fill="#e8836b" opacity=".35"/>'
    if mood!='mask': s+=f'<path d="M{x+dx-r*.2},{y+r*.38} q{r*.2},{r*.2} {r*.4},0" fill="none" stroke="{col}" stroke-width="4.5" stroke-linecap="round"/>'
    return s
def neck(x,y,r,sk): return f'<rect x="{x-r*.32}" y="{y+r*.6}" width="{r*.64}" height="{r*.85}" rx="{r*.3}" fill="{sk}"/><path d="M{x-r*.32},{y+r*1.0} q{r*.32},{r*.25} {r*.64},0 v-{r*.2} h-{r*.64}z" fill="#000" opacity=".08"/>'
def head(x,y,r,sk): return f'<ellipse cx="{x}" cy="{y}" rx="{r*.9}" ry="{r}" fill="{sk}"/><circle cx="{x-r*.9}" cy="{y+r*.12}" r="{r*.17}" fill="{sk}"/><circle cx="{x+r*.9}" cy="{y+r*.12}" r="{r*.17}" fill="{sk}"/>'
def shorthair(x,y,r,c): return f'<path d="M{x-r*.98},{y-r*.02} C{x-r*1.1},{y-r*1.25} {x+r*1.1},{y-r*1.3} {x+r*.98},{y-r*.02} C{x+r*.75},{y-r*.5} {x+r*.3},{y-r*.62} {x-r*.1},{y-r*.55} C{x-r*.5},{y-r*.5} {x-r*.85},{y-r*.4} {x-r*.98},{y-r*.02}Z" fill="{c}"/>'
def longback(x,y,r,c): return f'<path d="M{x-r*1.05},{y+r*1.35} C{x-r*1.5},{y-r*.3} {x-r*.95},{y-r*1.2} {x},{y-r*1.18} C{x+r*.95},{y-r*1.2} {x+r*1.5},{y-r*.3} {x+r*1.05},{y+r*1.35} Q{x},{y+r*1.7} {x-r*1.05},{y+r*1.35}Z" fill="{c}"/>'
def fringe(x,y,r,c): return f'<path d="M{x-r*.96},{y+r*.1} C{x-r*1.05},{y-r*1.15} {x+r*1.05},{y-r*1.15} {x+r*.96},{y+r*.1} C{x+r*.8},{y-r*.45} {x+r*.35},{y-r*.6} {x+r*.15},{y-r*.72} C{x-r*.1},{y-r*.45} {x-r*.75},{y-r*.4} {x-r*.96},{y+r*.1}Z" fill="{c}"/>'
def heart(x,y,s,c,o=1): return f'<path transform="translate({x},{y}) scale({s})" d="M0,30 C-50,-5 -32,-42 0,-18 C32,-42 50,-5 0,30Z" fill="{c}" opacity="{o}"/>'
def cloud(x,y,s,c,o=1): return f'<g transform="translate({x},{y}) scale({s})" fill="{c}" opacity="{o}"><ellipse rx="70" ry="26"/><circle cx="-24" cy="-18" r="28"/><circle cx="18" cy="-26" r="36"/></g>'
def mug(x,y,c): return f'<path d="M{x-28},{y-50} h56 v34 q0,16 -16,16 h-24 q-16,0 -16,-16z" fill="{c}"/><path d="M{x+28},{y-42} q24,0 20,18 q-4,12 -20,10" fill="none" stroke="{c}" stroke-width="8"/><path d="M{x-8},{y-62} q-10,-14 0,-26 M{x+10},{y-62} q-10,-14 0,-26" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>'
def plant(x,y): return ''.join(f'<path d="M{x},{y-50} Q{x+a},{y-110} {x+a*1.7},{y-150+abs(a)*.6} Q{x+a*.4},{y-120} {x},{y-50}Z" fill="{c}"/>' for a,c in((-45,'#5E9168'),(45,'#5E9168'),(-18,'#3F7A4A'),(22,'#4B8656')))+f'<path d="M{x-36},{y-58} h72 l-9,58 h-54z" fill="#C97B52"/>'

S={}
# 1 Galleri
s='<rect width="1080" height="1080" fill="#E4EFE6"/><circle cx="540" cy="640" r="330" fill="#F4F8EF"/>'
s+='<rect x="70" y="440" width="150" height="200" rx="14" fill="#fff" opacity=".75"/>'+heart(145,540,1.2,'#D98B6B')
s+=plant(950,860)
x,y,r=310,560,78;sk=SK[1]
s+=torso(x,676,300,300,'#fff')+neck(x,y,r,sk)+f'<path d="M{x-46},678 L{x},760 L{x+46},678 Z" fill="#6FA7B5"/><path d="M{x-50},676 L{x-4},790 L{x-66},760Z M{x+50},676 L{x+4},790 L{x+66},760Z" fill="#EDF2F3"/>'+head(x,y,r,sk)+shorthair(x,y,r,'#5B5149')+face(x,y,r,dx=10)+f'<path d="M{x-40},690 C{x-60},790 {x+20},800 {x+34},770" fill="none" stroke="#35566f" stroke-width="7"/>'
s+=f'<g fill="none" stroke="#4a3328" stroke-width="4"><circle cx="{x-18}" cy="{y}" r="17"/><circle cx="{x+38}" cy="{y}" r="17"/><path d="M{x-1},{y} h22"/></g>'
x,y=760,575;sk=SK[0]
s+=longback(x,y,r,'#8A4B2D')+torso(x,690,280,300,'#D9775A')+neck(x,y,r,sk)+head(x,y,r,sk)+fringe(x,y,r,'#8A4B2D')+face(x,y,r,dx=-10)
s+='<rect x="0" y="890" width="1080" height="190" fill="#C99A6B"/><rect x="0" y="890" width="1080" height="16" fill="#DDB287"/>'
s+=arm('M200,770 C190,880 290,900 420,845','#F3F6F6',440,828,SK[1])+arm('M880,790 C900,900 800,925 690,905','#C96A4F',668,900,SK[0])
s+='<g transform="rotate(8 465 740)"><rect x="446" y="660" width="42" height="170" rx="21" fill="#fff" stroke="#9FB9C0" stroke-width="5"/><path d="M450,735 h34 v74 a17,17 0 0 1 -34,0z" fill="#C8453B"/><rect x="440" y="645" width="54" height="30" rx="8" fill="#7A5BA6"/></g><circle cx="446" cy="826" r="21" fill="#E3AE86"/>'
s+='<g><path d="M560,440 q0,-62 78,-62 q78,0 78,62 q0,60 -78,60 q-14,0 -26,-3 l-42,26 l8,-42 q-18,-16 -18,-41z" fill="#fff"/><text x="638" y="470" text-anchor="middle" font-family="Lora" font-weight="600" font-size="84" fill="#15456f">?</text></g>'
s+=mug(840,905,'#3F7A4A')
S['23']=dict(svg=s,t='Un test de sânge<br><em>poate salva vieți?</em>',p='Încă nu știm. A găsit cam <b>1 din 3</b> cancere.',c='l')

# 2 Ajun
random.seed(4)
s='<rect width="1080" height="1080" fill="#22395A"/><rect x="190" y="350" width="700" height="520" rx="22" fill="#F0DDBF"/><rect x="214" y="374" width="652" height="480" rx="8" fill="#122B49"/>'
s+='<circle cx="730" cy="470" r="44" fill="#FBEFCB"/><path d="M214,740 Q360,640 520,720 T866,690 V854 H214Z" fill="#3E5F85"/><path d="M214,790 Q420,710 620,780 T866,760 V854 H214Z" fill="#E9F0F6"/>'
for hx,hy in((300,700),(420,730),(640,725)):
    s+=f'<rect x="{hx}" y="{hy}" width="84" height="66" fill="#6A4636"/><path d="M{hx-14},{hy} l56,-52 l56,52z" fill="#F4F7FA"/><rect x="{hx+14}" y="{hy+18}" width="22" height="24" fill="#FFD27A"/><rect x="{hx+48}" y="{hy+18}" width="22" height="24" fill="#FFD27A"/>'
for i in range(70): s+=f'<circle cx="{random.randint(224,856)}" cy="{random.randint(384,760)}" r="{random.choice([2,3,4,5])}" fill="#fff" opacity=".85"/>'
s+='<rect x="528" y="374" width="24" height="480" fill="#F0DDBF"/><rect x="214" y="590" width="652" height="18" fill="#F0DDBF"/><rect x="160" y="854" width="760" height="28" rx="8" fill="#FBEBD2"/>'
s+='<path d="M150,372 Q360,450 540,384 T930,372" fill="none" stroke="#0e2138" stroke-width="5"/>'
for k in range(13):
    t=k/12; X=170+740*t; Y=398+34*math.sin(t*2*math.pi)*(1 if t<.5 else .35)
    s+=f'<circle cx="{X}" cy="{Y}" r="22" fill="#FFD27A" opacity=".25"/><circle cx="{X}" cy="{Y}" r="10" fill="{["#FFD27A","#F2A65A","#FBE3A6"][k%3]}"/>'
s+='<circle cx="830" cy="800" r="80" fill="#FFD27A" opacity=".22"/><rect x="812" y="802" width="36" height="54" rx="5" fill="#FFF6E3"/><path d="M830,764 q16,22 0,36 q-16,-14 0,-36z" fill="#FFB84D"/>'
s+=torso(455,800,250,280,'#7FA08A')+torso(630,820,250,280,'#D9775A')
s+='<g transform="rotate(9 600 740)">'+longback(612,735,74,'#7A432B')+'</g>'
s+='<rect x="430" y="770" width="44" height="50" fill="#E3AE86"/><ellipse cx="452" cy="712" rx="68" ry="76" fill="#4B4039"/><circle cx="386" cy="722" r="13" fill="#E3AE86"/>'
s+='<path d="M330,960 C350,840 480,835 545,860 C640,830 760,850 770,970 V1010 H330Z" fill="#EBCB9C"/><path d="M345,930 h410 M335,975 h430" stroke="#D3A96F" stroke-width="7" stroke-dasharray="20 14"/>'
s+='<rect x="100" y="940" width="880" height="160" rx="50" fill="#A9573A"/><rect x="60" y="900" width="120" height="200" rx="46" fill="#964B31"/><rect x="900" y="900" width="120" height="200" rx="46" fill="#964B31"/>'
S['24']=dict(svg=s,t='Nu trebuie să zâmbești,<br><em>dacă nu poți.</em>',p='În seara asta, ne gândim la tine.',c='d')

# 3 Intro
s='<rect width="1080" height="1080" fill="#FBE6CF"/><circle cx="350" cy="720" r="300" fill="#FDF3E3"/>'
s+='<path d="M440,850 C560,700 520,560 690,560 C850,560 860,470 1080,400 V560 C920,620 900,680 740,690 C620,700 650,800 520,900Z" fill="#F3B98B" opacity=".55"/>'
s+='<g transform="translate(600,690)"><path d="M-60,50 L0,-46 L60,50Z" fill="#D9A35F"/><path d="M0,-46 L60,50 H14Z" fill="#B98243"/></g>'
s+='<g transform="translate(785,560) rotate(-6)"><rect x="-62" y="-46" width="124" height="92" fill="#F7E4BC"/><rect x="-76" y="-56" width="20" height="112" rx="10" fill="#C48F51"/><rect x="56" y="-56" width="20" height="112" rx="10" fill="#C48F51"/><path d="M-40,-20 h60 M-40,0 h78 M-40,20 h46" stroke="#8a5a2f" stroke-width="7" stroke-linecap="round"/></g>'
s+='<g transform="translate(950,470) scale(1.15)"><path d="M-46,56 h92 v-12 h-92z" fill="#15456f"/><path d="M-6,44 C60,34 56,-34 8,-38" fill="none" stroke="#15456f" stroke-width="13"/><g transform="rotate(-24)"><rect x="-26" y="-62" width="30" height="66" rx="7" fill="#3F7A4A"/><rect x="-21" y="-80" width="20" height="22" rx="5" fill="#15456f"/><rect x="-18" y="4" width="14" height="16" fill="#15456f"/></g><rect x="-36" y="22" width="52" height="8" fill="#15456f"/></g>'
for X,Y,z in((680,480,1),(870,650,.8),(1010,330,1),(560,585,.7)): s+=f'<path transform="translate({X},{Y}) scale({z})" d="M0,-20 L5,-5 L20,0 L5,5 L0,20 L-5,5 L-20,0 L-5,-5Z" fill="#E39A4F"/>'
s+='<rect x="110" y="600" width="400" height="400" rx="90" fill="#4F8A72"/><rect x="60" y="780" width="120" height="240" rx="55" fill="#417660"/><rect x="450" y="780" width="120" height="240" rx="55" fill="#417660"/>'
x,y,r=315,590,82;sk=SK[3]
s+=torso(x,712,270,300,'#E0B04A')+neck(x,y,r,sk)+head(x,y,r,sk)+shorthair(x,y,r,'#B9B3AA')+face(x,y,r,'closed',dx=4)
s+=f'<g fill="none" stroke="#7a5a3a" stroke-width="4"><circle cx="{x-26}" cy="{y}" r="20"/><circle cx="{x+34}" cy="{y}" r="20"/><path d="M{x-6},{y} h20"/></g>'
s+='<path d="M170,1080 C170,960 240,930 315,935 C400,930 470,960 470,1080Z" fill="#3D5A80"/>'
s+=arm('M205,780 C170,880 210,920 250,905','#CF9D38',256,900,sk)+arm('M425,780 C460,880 420,920 382,905','#CF9D38',378,900,sk)
s+='<path d="M317,870 C270,838 210,842 180,858 V950 C215,934 270,934 317,962 C364,934 420,934 454,950 V858 C424,842 364,838 317,870Z" fill="#A9573A"/><path d="M317,862 C275,832 222,836 192,850 V934 C225,920 275,922 317,948 C359,922 410,920 442,934 V850 C412,836 359,832 317,862Z" fill="#fff"/><path d="M317,862 V948" stroke="#ddd0bf" stroke-width="4"/>'
s+=plant(960,1000)+mug(690,1000,'#A9573A')+'<rect x="0" y="1000" width="1080" height="80" fill="#E9BE92"/>'
S['26']=dict(svg=s,t='De la „nu există tratament”<br><em>la medicina de azi</em>',p='O poveste în episoade, <b>din 28 decembrie</b>',c='l')

# 4 Newsletter
s='<rect width="1080" height="1080" fill="#DCE9F0"/><circle cx="540" cy="690" r="330" fill="#EDF5F8"/><rect y="930" width="1080" height="150" fill="#C99A6B"/><rect y="930" width="1080" height="14" fill="#DDB287"/>'
def env(x,y,w,a,c,h=None): 
    h=h or w*.6
    return f'<g transform="translate({x},{y}) rotate({a})"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="10" fill="{c}" stroke="#c9bba6" stroke-width="3"/><path d="M{-w/2+4},{-h/2+6} L0,{h*.12} L{w/2-4},{-h/2+6}" fill="none" stroke="#c9bba6" stroke-width="4"/></g>'
for a in((330,880,210,-8,'#FFF9EE'),(520,890,220,5,'#FBEFD9'),(720,880,210,-4,'#FFF9EE'),(420,810,210,10,'#F8E8CB'),(630,812,220,-9,'#FFF9EE'),(260,905,170,14,'#FBEFD9'),(820,905,180,12,'#F8E8CB'),(520,765,220,2,'#FFFDF7')): s+=env(*a)
cf,cd='#E79A53','#C97A36'
s+=f'<path d="M690,690 C800,720 820,630 770,590" fill="none" stroke="{cf}" stroke-width="42" stroke-linecap="round"/><path d="M779,612 Q784,602 770,590" fill="none" stroke="#FFF3E0" stroke-width="42" stroke-linecap="round"/><path d="M330,735 C320,580 470,545 570,560 C690,570 745,650 725,735Z" fill="{cf}"/>'
s+=f'<path d="M560,562 q10,40 -4,70 M620,575 q14,40 0,74 M676,604 q12,34 0,62" stroke="{cd}" stroke-width="14" fill="none" stroke-linecap="round"/>'
s+=f'<path d="M318,600 L322,508 L386,556Z M478,600 L474,508 L410,556Z" fill="{cf}"/><path d="M333,570 L336,532 L366,556Z M463,570 L460,532 L430,556Z" fill="#F4B9A0"/><ellipse cx="398" cy="630" rx="94" ry="80" fill="{cf}"/><path d="M398,552 v34 M372,556 l4,26 M424,556 l-4,26" stroke="{cd}" stroke-width="11" stroke-linecap="round"/><ellipse cx="398" cy="664" rx="44" ry="32" fill="#FFF3E0"/><path d="M389,648 h18 l-9,11z" fill="#B65A4A"/><path d="M398,659 q-12,16 -24,6 M398,659 q12,16 24,6" fill="none" stroke="#6b4327" stroke-width="4" stroke-linecap="round"/><path d="M344,622 q14,14 28,0 M424,622 q14,14 28,0" fill="none" stroke="#6b4327" stroke-width="5" stroke-linecap="round"/><path d="M342,660 l-52,-8 M342,672 l-50,10 M454,660 l52,-8 M454,672 l50,10" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
s+=f'<ellipse cx="380" cy="735" rx="42" ry="22" fill="#FFF3E0"/><ellipse cx="470" cy="737" rx="42" ry="22" fill="#FFF3E0"/>'
s+='<text x="520" y="520" font-family="Lora" font-style="italic" font-weight="500" font-size="44" fill="#6f8da0">z</text><text x="556" y="478" font-family="Lora" font-style="italic" font-weight="500" font-size="60" fill="#6f8da0">z</text>'
s+='<g transform="translate(885,770) rotate(9)"><rect x="-105" y="-66" width="210" height="132" rx="12" fill="#fff" stroke="#3F7A4A" stroke-width="6"/><path d="M-100,-60 L0,20 L100,-60" fill="none" stroke="#3F7A4A" stroke-width="6"/>'+heart(0,8,1.0,'#D9775A')+'</g>'
s+=mug(150,935,'#A9573A')
S['27']=dict(svg=s,t='De regulă, un email pe lună.<br><em>Nu-ți trezim pisica.</em>',p='<b>brateprietene.ro/newsletter</b>',c='l')

# 5 Antichitate
s='<defs><linearGradient id="g5" x2="0" y2="1"><stop offset="0" stop-color="#FBE3BE"/><stop offset="1" stop-color="#F3AE7B"/></linearGradient></defs><rect width="1080" height="1080" fill="url(#g5)"/><circle cx="760" cy="520" r="96" fill="#FFF1CF"/>'
s+='<path d="M430,720 L640,440 L850,720Z" fill="#D9945A"/><path d="M640,440 L850,720 H690Z" fill="#BD7843"/><path d="M790,720 L920,550 L1060,720Z" fill="#DFA066"/><path d="M920,550 L1060,720 H955Z" fill="#C5834C"/>'
s+='<rect y="715" width="1080" height="80" fill="#5E9CA8"/><path d="M60,745 h140 M620,765 h180 M890,742 h120 M420,740 h90" stroke="#A9D0D2" stroke-width="6" stroke-linecap="round"/><path d="M0,790 Q540,740 1080,795 V1080 H0Z" fill="#EDC58C"/><path d="M0,940 Q400,880 1080,960 V1080 H0Z" fill="#E2B373"/>'
def palm(x,y,z): 
    o=f'<g transform="translate({x},{y}) scale({z})"><path d="M0,0 C-14,-90 6,-160 22,-230" fill="none" stroke="#8A5A33" stroke-width="22" stroke-linecap="round"/>'
    for a in(-165,-130,-95,-55,-15): o+=f'<path transform="translate(22,-232) rotate({a})" d="M0,0 Q70,-44 140,14 Q66,-4 0,0Z" fill="#4B8656"/>'
    return o+'</g>'
s+=palm(985,800,.95)+palm(70,790,1.0)
x,y,r=340,560,84;sk=SK[2]
s+=f'<path d="M150,985 C170,880 270,860 340,870 C420,860 520,880 540,985 C450,1020 240,1020 150,985Z" fill="#FFFaf0"/>'
s+=torso(x,682,240,230,sk)+neck(x,y,r,sk)+f'<path d="M{x-92},712 Q{x},800 {x+92},712 L{x+58},684 Q{x},738 {x-58},684Z" fill="#2F7F8C"/><path d="M{x-80},724 Q{x},800 {x+80},724" fill="none" stroke="#E3B04B" stroke-width="8"/>'
s+=f'<path d="M{x-98},{y+92} C{x-116},{y-60} {x-90},{y-112} {x},{y-112} C{x+90},{y-112} {x+116},{y-60} {x+98},{y+92} H{x+58} V{y-10} H{x-58} V{y+92}Z" fill="#2B2A33"/>'+head(x,y,r,sk)+f'<path d="M{x-82},{y-22} C{x-80},{y-108} {x+80},{y-108} {x+82},{y-22} Z" fill="#2B2A33"/><rect x="{x-88}" y="{y-34}" width="176" height="15" rx="7" fill="#E3B04B"/>'+face(x,y+10,r,dx=8)
s+=f'<path d="M212,880 h260 v84 h-260z" fill="#F9E9C6"/><rect x="194" y="868" width="26" height="108" rx="13" fill="#C48F51"/><rect x="464" y="868" width="26" height="108" rx="13" fill="#C48F51"/><path d="M245,905 h80 M245,928 h120 M245,948 h60" stroke="#8a5a2f" stroke-width="7" stroke-linecap="round"/>'
s+=arm('M240,740 C190,830 215,870 250,885','#C98F66',256,884,sk,42)+arm('M440,740 C500,820 470,870 420,888','#C98F66',414,890,sk,42)+'<path d="M412,896 l-30,34" stroke="#4a3328" stroke-width="8" stroke-linecap="round"/>'
c='#D4583F'
s+=f'<g transform="translate(770,905)"><ellipse cx="0" cy="56" rx="130" ry="14" fill="#b98647" opacity=".45"/>'+''.join(f'<path d="M{k*70},{20+j*12} q{k*40},{-10+j*6} {k*58},{32-j*3}" fill="none" stroke="{c}" stroke-width="13" stroke-linecap="round"/>' for k in(-1,1) for j in(0,1,2))+''.join(f'<path d="M{k*78},-10 q{k*44},-20 {k*40},-62" fill="none" stroke="{c}" stroke-width="16" stroke-linecap="round"/><path transform="translate({k*118},-88) scale({k},1)" d="M0,34 C-40,14 -34,-34 0,-36 L2,-8 L22,-30 C44,-6 28,30 0,34Z" fill="{c}"/>' for k in(-1,1))+f'<ellipse rx="92" ry="54" fill="{c}"/><path d="M-60,-22 Q0,-52 60,-22" stroke="#EA8067" stroke-width="10" fill="none" stroke-linecap="round"/><path d="M-26,-46 v-26 M26,-46 v-26" stroke="{c}" stroke-width="9"/><circle cx="-26" cy="-78" r="15" fill="#fff"/><circle cx="26" cy="-78" r="15" fill="#fff"/><circle cx="-24" cy="-77" r="7" fill="#33211b"/><circle cx="28" cy="-77" r="7" fill="#33211b"/></g>'
S['28']=dict(svg=s,fr=1,e='Episodul 1 din 15',t='Boala veche de mii de ani,<br><em>cu nume de crab</em>',p='„Karkinos”, îi spuneau grecii: <b>crab</b>.',c='l')

# 6 Cosar
s='<defs><linearGradient id="g6" x2="0" y2="1"><stop offset="0" stop-color="#CFE0EA"/><stop offset=".6" stop-color="#F8DCC0"/><stop offset="1" stop-color="#F5BE94"/></linearGradient></defs><rect width="1080" height="1080" fill="url(#g6)"/>'
s+='<circle cx="820" cy="640" r="80" fill="#FFF0CC"/>'+cloud(170,470,1.1,'#fff',.7)+cloud(900,430,.9,'#fff',.7)
s+='<g fill="#B9A3A8" opacity=".75"><path d="M0,740 l70,-70 l70,70 l60,-50 l70,60 h60 v-60 h40 v60 l80,-80 l90,90 h60 l70,-70 l70,70 l60,-60 l80,80 h60 v-90 h40 v90 l60,-50 l100,80 V1080 H0Z"/><path d="M590,720 v-120 a50,50 0 0 1 100,0 v120z"/><rect x="634" y="510" width="12" height="50"/></g>'
s+='<path d="M-40,1080 L330,800 L760,1080Z" fill="#9C5542"/><path d="M520,1080 L880,830 L1200,1080Z" fill="#7F4638"/>'
for i in range(5): s+=f'<path d="M{250-i*66},{872+i*50} H{430+i*76}" stroke="#7F4234" stroke-width="7" opacity=".55"/>'
s+='<rect x="565" y="700" width="170" height="300" fill="#B4664E"/><rect x="545" y="680" width="210" height="36" rx="6" fill="#8E4A39"/><rect x="590" y="630" width="50" height="54" fill="#C98A5E"/><rect x="664" y="630" width="50" height="54" fill="#C98A5E"/>'
for yy in range(740,1000,44): s+=f'<path d="M565,{yy} h170" stroke="#93503d" stroke-width="5"/>'
s+='<path d="M690,620 q-24,-40 6,-74 q30,-40 -4,-84" fill="none" stroke="#8b8690" stroke-width="22" stroke-linecap="round" opacity=".35"/>'
x,y,r=350,570,80;sk=SK[0]
s+='<path d="M290,880 L276,1000 M400,880 L424,1000" stroke="#2F3440" stroke-width="56" stroke-linecap="round"/><path d="M246,1010 h62 M396,1010 h66" stroke="#1f232b" stroke-width="34" stroke-linecap="round"/>'
s+=torso(x,684,250,230,'#3F4654')+neck(x,y,r,sk)+f'<path d="M{x-62},682 Q{x},742 {x+62},682 L{x+56},716 Q{x},776 {x-56},716Z" fill="#D9775A"/><path d="M{x+22},730 l40,86 l-42,6z" fill="#C5644A"/><path d="M{x},770 v120" stroke="#2b303b" stroke-width="5"/>'
s+=head(x,y,r,sk)+shorthair(x,y,r,'#5A3A28')+face(x,y,r,dx=6)+f'<path d="M{x-90},{y-44} q90,-34 180,0 l10,20 q-100,-34 -200,0z" fill="#23272F"/><path d="M{x-68},{y-50} q-6,-86 68,-90 q74,4 68,90 q-68,-26 -136,0z" fill="#2F3440"/><g fill="#3b3b42" opacity=".45"><ellipse cx="{x-34}" cy="{y+40}" rx="17" ry="9" transform="rotate(-18 {x-34} {y+40})"/><ellipse cx="{x+52}" cy="{y+18}" rx="12" ry="7"/></g>'
s+='<path d="M170,1000 L190,440" stroke="#8A5A33" stroke-width="14" stroke-linecap="round"/><g transform="translate(191,430)" stroke="#23272F" stroke-width="7" stroke-linecap="round">'+''.join(f'<path d="M0,0 L{70*math.cos(a*math.pi/12):.0f},{70*math.sin(a*math.pi/12):.0f}"/>' for a in range(24))+'<circle r="18" fill="#23272F"/></g>'
s+=arm('M250,740 C190,760 180,740 178,730','#333947',178,722,sk)+arm('M455,745 C520,800 520,820 560,790','#333947',572,782,sk)
x,y,r=905,650,68;sk=SK[3]
s+=torso(x,752,230,340,'#4F7A8C')+neck(x,y,r,sk)+f'<path d="M{x-30},752 L{x},840 L{x+30},752Z" fill="#fff"/><path d="M{x-84},{y+36} C{x-104},{y-70} {x-60},{y-92} {x},{y-90} C{x+60},{y-92} {x+104},{y-70} {x+84},{y+36}Z" fill="#E8E4DC"/>'+head(x,y,r,sk)+shorthair(x,y,r,'#F4F1EA')+face(x,y,r,dx=-9)
for k in(-1,1): s+=f'<circle cx="{x+k*72}" cy="{y+14}" r="20" fill="#F4F1EA"/><circle cx="{x+k*74}" cy="{y+42}" r="16" fill="#F4F1EA"/>'
s+='<g transform="translate(865,905) rotate(-8)"><rect x="-70" y="-48" width="140" height="96" rx="6" fill="#FFF8E8" stroke="#A9573A" stroke-width="8"/><path d="M-44,-18 h70 M-44,4 h88 M-44,24 h44" stroke="#9b8a76" stroke-width="6" stroke-linecap="round"/></g>'+arm('M1005,820 C1035,900 990,940 935,925','#44697A',928,922,sk,42)+arm('M812,820 C770,880 780,920 800,925','#44697A',804,926,sk,42)
S['29']=dict(svg=s,fr=1,e='Episodul 2 din 15',t='De la „bila neagră”<br><em>la un coșar plin de funingine</em>',p='Cum au început medicii să caute <b>cauze reale</b>',c='l')

# 7 Chirurgie
s='<rect width="1080" height="1080" fill="#D9ECE9"/><circle cx="500" cy="680" r="340" fill="#EDF7F4"/>'
s+='<path d="M1000,340 V1080" stroke="#C6D4DA" stroke-width="74"/><path d="M1000,430 C900,400 850,450 860,560" fill="none" stroke="#fff" stroke-width="58" stroke-linecap="round"/><circle cx="1000" cy="430" r="46" fill="#15456f"/><circle cx="860" cy="560" r="38" fill="#15456f"/><path d="M860,560 C855,630 820,650 780,670" fill="none" stroke="#fff" stroke-width="42" stroke-linecap="round"/><circle cx="780" cy="672" r="26" fill="#3F7A4A"/>'
s+='<path d="M752,745 v95" stroke="#4B8656" stroke-width="8" stroke-linecap="round"/><path d="M752,815 q26,-26 40,-8 q-14,20 -40,8z" fill="#4B8656"/>'+''.join(f'<circle cx="{752+24*math.cos(a*math.pi/3):.0f}" cy="{732+24*math.sin(a*math.pi/3):.0f}" r="16" fill="#F3C64F"/>' for a in range(6))+'<circle cx="752" cy="732" r="14" fill="#B5672F"/><circle cx="860" cy="560" r="34" fill="#15456f"/><circle cx="860" cy="560" r="12" fill="#fff"/><path d="M768,690 q-38,14 -26,64 M786,694 q12,34 -26,58" fill="none" stroke="#7d8f99" stroke-width="11" stroke-linecap="round"/>'
x,y,r=520,520,84;sk=SK[1]
s+=torso(x,640,300,400,'#3E8E86')+neck(x,y,r,sk)+f'<path d="M{x-44},642 L{x},716 L{x+44},642Z" fill="{sk}"/>'+head(x,y,r,sk)+f'<path d="M{x-84},{y-12} C{x-96},{y-128} {x+96},{y-128} {x+84},{y-12} Q{x},{y-50} {x-84},{y-12}Z" fill="#57ABA2"/>'+face(x,y+6,r,'smile',dx=-10)+f'<path d="M{x-40},646 q-6,52 40,54 q46,-2 40,-54" fill="none" stroke="#BFE3DE" stroke-width="7"/><path d="M{x-46},664 q46,34 92,0 l-8,40 q-38,22 -76,0z" fill="#CDEBE7"/>'
s+='<rect x="40" y="900" width="1000" height="60" rx="18" fill="#9FB6BF"/><rect x="60" y="830" width="960" height="90" rx="40" fill="#fff"/>'
s+='<path d="M80,850 C70,770 130,740 220,750 C310,744 340,790 330,860 Z" fill="#F7F3EA" stroke="#e1d8c8" stroke-width="4"/>'
x,y,r=215,740,78;sk=SK[3]
s+='<g transform="rotate(-12 215 740)">'+longback(x,y-6,r*.98,'#6B4A3A')+head(x,y,r,sk)+fringe(x,y,r,'#6B4A3A')+face(x,y,r,dx=10)+'</g>'
s+='<path d="M290,880 C290,800 380,790 480,800 C700,790 1000,810 1010,880 V950 H290Z" fill="#F2B98C"/><path d="M290,880 C290,800 380,790 440,798 L420,860 Q340,850 290,900Z" fill="#fff"/>'
for X,Y in((560,860),(680,890),(800,850),(920,890)): s+=heart(X,Y,.55,'#fff',.7)
s+=arm('M400,745 C330,800 350,875 420,882','#37807A',446,880,SK[1])+arm('M296,838 C340,832 380,836 410,842','#8FBBD0',438,846,sk,42)+arm('M642,745 C690,810 600,835 500,836','#37807A',478,836,SK[1])
s+='<rect x="0" y="960" width="1080" height="120" fill="#B9D6D1"/>'
S['30']=dict(svg=s,e='Episodul 3 din 15',t='De la operații fără anestezie<br><em>la roboți</em>',p='La comenzi e tot un om: <b>chirurgul</b>.',c='l')

F=''.join(f"@font-face{{font-family:{n};font-weight:{w};font-style:{st};src:url({R}/assets/fonts/{f}-{sub}-{w}-{st}.woff2);unicode-range:{u}}}" .replace('-600-normal','-600-normal') for n,f,w,st in(('Lora','lora',600,'normal'),('Lora','lora',500,'italic'),('SS','source-sans-3',400,'normal'),('SS','source-sans-3',600,'normal')) for sub,u in(('latin','U+0000-00FF,U+2000-206F'),('latin-ext','U+0100-02AF,U+1E00-1EFF')))
F=F.replace('-500-italic.woff2','-500-italic.woff2')
def html(d):
    dark=d['c']=='d'
    return f'''<!doctype html><meta charset=utf-8><style>{F}*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1080px;position:relative;overflow:hidden}}svg.b{{position:absolute;inset:0}}
.h{{position:absolute;top:{44 if d.get('e') else 62}px;left:50px;right:50px;text-align:center;color:{'#FFF6E6' if dark else '#15456f'}}}
.e{{display:inline-block;font:600 25px SS;color:#8A4B24;background:rgba(255,255,255,.72);border-radius:30px;padding:7px 24px;margin-bottom:12px}}
h1{{font:600 67px/1.12 Lora;letter-spacing:-.5px}}h1 em{{font-weight:500;color:{'#FFD08A' if dark else '#9A4F28'}}}
p{{font:400 35px/1.25 SS;margin-top:16px;color:{'#E8EEF5' if dark else '#26333f'}}}p b{{font-weight:600}}
.f{{position:absolute;{'right' if d.get('fr') else 'left'}:40px;bottom:26px;display:flex;align-items:center;gap:12px;font:600 27px Lora;color:#15456f;background:rgba(255,253,248,.93);border-radius:40px;padding:8px 24px 8px 14px}}.f img{{width:42px}}</style>
<svg class=b viewBox="0 0 1080 1080" width=1080 height=1080>{d['svg']}</svg><div class=h>{f'<div><span class=e>{d["e"]}</span></div>' if d.get('e') else ''}<h1>{d['t']}</h1><p>{d['p']}</p></div><div class=f><img src="{R}/logo.png">brateprietene.ro</div>'''
async def main():
    os.makedirs(OUT,exist_ok=True)
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b=await p.chromium.launch();g=await b.new_page(viewport=dict(width=1080,height=1080))
        for k,d in S.items():
            if KEYS and k not in KEYS: continue
            open(f'{OUT}/{k}.html','w',encoding='utf-8').write(html(d));await g.goto(f'file://{OUT}/{k}.html');await g.wait_for_timeout(350)
            print(k,await g.evaluate("[Math.round(document.querySelector('.h').getBoundingClientRect().bottom),Math.max(...[...document.querySelectorAll('h1,p')].map(e=>e.scrollWidth-e.clientWidth)),Math.round(document.querySelector('h1').getBoundingClientRect().height),document.fonts.check('600 60px Lora')]"))
            await g.screenshot(path=f'{OUT}/{k}.png')
        await b.close()
asyncio.run(main())
