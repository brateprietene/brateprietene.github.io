P='/home/claude/brateprietene.github.io/tools/social/ilustratii.py'
src=open(P,encoding='utf-8').read()
new=r'''
# Episodul 3: balanta
s='<rect width="1080" height="1080" fill="#D9ECE9"/><circle cx="540" cy="690" r="350" fill="#EDF7F4"/>'
x,y,r=140,590,82;sk=SK[1]
s+=torso(x,710,240,330,'#3E8E86')+neck(x,y,r,sk)+f'<path d="M{x-42},712 L{x},782 L{x+42},712Z" fill="{sk}"/>'+head(x,y,r,sk)+f'<path d="M{x-82},{y-12} C{x-94},{y-126} {x+94},{y-126} {x+82},{y-12} Q{x},{y-50} {x-82},{y-12}Z" fill="#57ABA2"/>'+face(x,y+6,r,'smile',dx=14)+f'<path d="M{x-46},734 q46,34 92,0 l-8,40 q-38,22 -76,0z" fill="#CDEBE7"/>'
x,y=940,590;sk=SK[3]
s+=longback(x,y-4,r*.98,'#6B4A3A')+torso(x,710,240,330,'#D9775A')+neck(x,y,r,sk)+head(x,y,r,sk)+fringe(x,y,r,'#6B4A3A')+face(x,y,r,dx=-14)
s+='<rect x="0" y="910" width="1080" height="170" fill="#C99A6B"/><rect x="0" y="910" width="1080" height="15" fill="#DDB287"/>'
s+='<path d="M470,912 q70,-46 140,0z" fill="#A9793F"/><rect x="530" y="470" width="20" height="425" rx="8" fill="#C8964F"/><path d="M372,488 Q540,462 708,488" fill="none" stroke="#C8964F" stroke-width="18" stroke-linecap="round"/><circle cx="540" cy="466" r="22" fill="#E0B04A"/>'
for X in (372,708): s+=f'<path d="M{X},490 L{X-84},765 M{X},490 L{X+84},765" stroke="#A9793F" stroke-width="5"/><circle cx="{X}" cy="488" r="11" fill="#E0B04A"/>'
s+='<circle cx="372" cy="694" r="68" fill="#15456f"/><circle cx="708" cy="728" r="34" fill="#15456f"/>'
for X in (372,708): s+=f'<path d="M{X-98},762 h196 q-14,56 -98,56 q-84,0 -98,-56z" fill="#E0B04A"/>'
s+='<g font-family="SS" font-weight="600" font-size="31" text-anchor="middle" fill="#26333f"><text x="372" y="858">operație mare</text><text x="708" y="858">operație mică</text></g>'
s+=arm('M55,850 C45,930 105,960 180,948','#37807A',197,946,SK[1])+arm('M1025,850 C1037,930 977,960 902,948','#C5644A',884,946,SK[3])
S['ep3']=dict(svg=s,fr=1,e='Episodul 3 din 15',t='Cât trebuie să taie<br><em>chirurgul?</em>',p='Mai mult nu înseamnă automat <b>mai bine</b>.',c='l')

'''
i=src.index("F=''.join(f\"@font-face")
code=(src[:i]+new+src[i:]).replace("os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')","'/home/claude/brateprietene.github.io'")
exec(compile(code,'x','exec'))
