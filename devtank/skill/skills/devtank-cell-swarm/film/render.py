# render.py <part> <nparts>   env URL, CHUNKS=3,4 (redo only these)   one encoded file per 300 frames, 1920x1080, 30 fps
import asyncio, sys, subprocess, os, time
from playwright.async_api import async_playwright
FPS = 30; CH = 300; SC = 'sc'; E = os.environ
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-r', str(FPS), '-video_track_timescale', '15360']
async def main():
    par, npar = int(sys.argv[1]), int(sys.argv[2])
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--force-color-profile=srgb', '--font-render-hinting=none']); pg = await b.new_page(viewport={'width': 1920, 'height': 1080})
        await pg.goto(E['URL']); await pg.wait_for_function('window.READY===true', timeout=180000)
        tot = await pg.evaluate('window.TOTAL'); N = round(tot * FPS); os.makedirs(SC, exist_ok=True)
        for ci, a in enumerate(range(0, N, CH)):
            z = min(a + CH, N); only = E.get('CHUNKS')
            if (str(ci) not in only.split(',')) if only else (ci % npar != par): continue
            tmp, out = f'{SC}/tmp_c{ci:03d}.mp4', f'{SC}/c{ci:03d}.mp4'; t0 = time.time()
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-'] + ENC + [tmp], stdin=subprocess.PIPE)
            for f in range(a, z):
                await pg.evaluate(f'seekTo({f / FPS})'); ff.stdin.write(await pg.screenshot(type='jpeg', quality=93))
            ff.stdin.close(); rc = ff.wait()
            if rc == 0: os.replace(tmp, out)                      # a stopped render never leaves a short file under the final name
            print('chunk', ci, z - a, 'frames', round(time.time() - t0, 1), 's rc', rc, flush=True)
        await b.close()
asyncio.run(main())
