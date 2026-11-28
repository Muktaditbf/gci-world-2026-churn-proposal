from playwright.sync_api import sync_playwright
import pathlib, sys
src=pathlib.Path("deck/slides.html").resolve().as_uri()
out="out/Muktadi.pdf"
with sync_playwright() as p:
    b=p.chromium.launch()
    pg=b.new_page(viewport={"width":1280,"height":720})
    pg.goto(src, wait_until="networkidle")
    pg.emulate_media(media="print")
    pg.pdf(path=out, width="13.333in", height="7.5in", print_background=True, margin={"top":"0","bottom":"0","left":"0","right":"0"})
    for i in range(1,15):
        el=pg.query_selector_all("section.slide")[i-1]
        el.screenshot(path=f"/tmp/opencode/s{i:02d}.png")
    b.close()
import os; print("pdf", out, round(os.path.getsize(out)/1e6,2),"MB")
