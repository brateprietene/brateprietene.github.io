# Render post HTML cards to 1080x1080 PNG. Usage: python3 shoot.py card1.html [card2.html ...]
# Prints [band bottom, footer top] per card: band bottom must stay below footer top (no overlap).
import asyncio, sys, os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1080,'height':1080})
        for h in sys.argv[1:]:
            h = os.path.abspath(h)
            await pg.goto('file://' + h); await pg.wait_for_timeout(700)
            print(h, await pg.evaluate("[Math.round(document.querySelector('.band').getBoundingClientRect().bottom),Math.round(document.querySelector('.foot').getBoundingClientRect().top)]"))
            await pg.screenshot(path=h[:-5] + '.png')
        await b.close()
asyncio.run(main())
