# Imaginea de Anul Nou (31 dec 2026). Rulare: python3 gen.py
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../2026-w52/ilustrate/gen.py')).read()
exec(src[:src.index('S={}')]); exec(src[src.index("F=''.join"):src.index('async def main')])
s='<defs><linearGradient id="c" x2="0" y2="1"><stop offset="0" stop-color="#8FB4D2"/><stop offset=".6" stop-color="#F6D3A6"/><stop offset="1" stop-color="#F9E2B8"/></linearGradient></defs>'
s+='<rect width="1080" height="1080" fill="#FBEFDC"/>'
s+='<rect x="190" y="330" width="700" height="500" rx="22" fill="#fff"/><rect x="214" y="354" width="652" height="460" fill="url(#c)"/>'
s+='<circle cx="640" cy="600" r="150" fill="#FFF1C9" opacity=".45"/><circle cx="640" cy="600" r="72" fill="#FFE39A"/>'
s+='<path d="M214,640 L330,540 L440,625 L560,560 L700,650 L790,580 L866,630 V814 H214Z" fill="#A9BFD3"/><path d="M330,540 l-44,38 l26,-4 l20,14 l22,-16 l22,4z" fill="#fff"/><path d="M790,580 l-34,28 l22,-3 l16,12 l22,-14 l14,3z" fill="#fff"/>'
s+='<path d="M214,690 Q400,610 560,680 T866,660 V814 H214Z" fill="#EEF4F8"/>'
for x,y in((466,668),(520,684),(576,676)): s+=f'<path d="M{x-24},{y+40} L{x},{y-40} L{x+24},{y+40}Z" fill="#5E9168"/><path d="M{x-10},{y-8} L{x},{y-40} L{x+10},{y-8} q-10,8 -20,0z" fill="#fff"/>'
s+='<rect x="528" y="354" width="24" height="460" fill="#fff"/>'
s+='<path d="M150,316 H300 C300,470 270,600 176,700 Q160,500 150,316Z" fill="#E9B58E"/><path d="M930,316 H780 C780,470 810,600 904,700 Q920,500 930,316Z" fill="#E9B58E"/><rect x="130" y="304" width="820" height="16" rx="8" fill="#B5784A"/>'
r=80
x,y=300,610;sk=SK[1]
s+=torso(x,728,290,300,'#3E8E86')+neck(x,y,r,sk)+head(x,y,r,sk)+shorthair(x,y,r,'#4A3B33')+face(x,y,r,dx=12)
x,y=780,610;sk=SK[0]
s+=longback(x,y,r,'#8A4B2D')+torso(x,726,280,300,'#D9775A')+neck(x,y,r,sk)+head(x,y,r,sk)+fringe(x,y,r,'#8A4B2D')+face(x,y,r,'closed',dx=-10)
s+='<rect y="900" width="1080" height="180" fill="#C99A6B"/><rect y="900" width="1080" height="16" fill="#DDB287"/>'
# cozonac pe farfurie
s+='<ellipse cx="540" cy="930" rx="128" ry="20" fill="#fff"/><path d="M440,922 q-8,-74 36,-84 q30,-22 64,-6 q34,-16 64,6 q44,10 36,84z" fill="#B5672F"/><path d="M476,838 q24,34 8,84 M540,832 q18,40 0,90 M604,838 q-20,34 -6,84" stroke="#8F4C20" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M462,858 q14,-14 30,-12 M556,846 q14,-8 28,-2" stroke="#E0A26A" stroke-width="7" fill="none" stroke-linecap="round"/>'
s+=mug(372,926,'#15456f')+mug(712,926,'#9A4F28')
s+=arm('M196,830 C190,930 270,940 334,906','#37807A',344,900,SK[1])+arm('M884,828 C892,930 820,944 756,906','#C96A4F',746,900,SK[0])
d=dict(svg=s,t='Vă dorim zile obișnuite,<br><em>cu oameni dragi aproape</em>',p='La mulți ani și un 2027 cât mai bun!',c='l')
open('/tmp/an.html','w').write(html(d))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1080));g.goto('file:///tmp/an.html');g.wait_for_timeout(400);g.screenshot(path='31-anul-nou.png')
