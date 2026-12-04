import sys, os
from playwright.sync_api import sync_playwright
w,n=int(sys.argv[1]),int(sys.argv[2]); FPS=30; DUR=33.0; N=int(DUR*FPS)
os.makedirs('/home/claude/dg-graphics/video/frames',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1600,'height':900},device_scale_factor=1.2)
    pg.goto('file:///home/claude/dg-graphics/video/boom.html')
    for i in range(w,N,n):
        pg.evaluate(f'render({i/FPS})'); pg.screenshot(path=f'/home/claude/dg-graphics/video/frames/f{i:04d}.png')
    b.close()
