# Imaginea episodului 3 (4 ian 2027), ilustrație în locul celei foto. Rulare: python3 ep3.py
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../2026-w52/ilustrate/gen.py')).read()
exec(src[:src.index('async def main')])
d=S['30']; d['svg']=d['svg'].replace('<circle cx="860" cy="560" r="34"','<circle cx="860" cy="560" r="38"')
open('/tmp/ep3.html','w').write(html(d))
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport=dict(width=1080,height=1080));g.goto('file:///tmp/ep3.html');g.wait_for_timeout(400);g.screenshot(path='04-ep3.png')
