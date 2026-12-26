# peek.py <t1,t2,...|auto> [out folder]   env URL   full-size stills (look at these before any full render). auto = the busiest moment of every scene.
import asyncio, sys, os
from playwright.async_api import async_playwright
async def main():
    out = sys.argv[2] if len(sys.argv) > 2 else 'stills'; os.makedirs(out, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--force-color-profile=srgb']); pg = await b.new_page(viewport={'width': 1920, 'height': 1080}); errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type in ('error', 'warning') else None); pg.on('pageerror', lambda e: errs.append('PAGE ERROR: ' + str(e)))
        await pg.goto(os.environ['URL'])
        try: await pg.wait_for_function('window.READY===true', timeout=60000)
        except Exception: print('The page did not become ready.'); [print(' ', e) for e in errs]; sys.exit(1)
        tot = await pg.evaluate('window.TOTAL'); ts = await pg.evaluate('window.SHOTS') if sys.argv[1] == 'auto' else [float(t) for t in sys.argv[1].split(',')]
        for t in ts:
            await pg.evaluate(f'seekTo({t})'); await pg.screenshot(path=f"{out}/t{float(t):07.2f}.jpg", type='jpeg', quality=90)
        print('TOTAL %.1f s, %d stills in %s/' % (tot, len(ts), out)); [print('  note:', e) for e in errs]
        await b.close()
asyncio.run(main())
