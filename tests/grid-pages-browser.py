"""PENTO DOGS 1.0.1 — the breed lists are paged, not one long scroll.

Checks Play / Dog Book / Collection: one page of cards at a time (12 on a phone
width), a working ‹ / › pager with a page counter, and the book search finding a
breed that is not on page 1. Run with CHROMIUM_PATH set.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

D = Path(__file__).resolve().parent.parent
PORT = 8791

server = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                          cwd=str(D / "dist"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
errors = []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or shutil.which("chromium") or pw.chromium.executable_path,
                               args=["--no-sandbox", "--disable-dev-shm-usage"])
        p = b.new_page(viewport={"width": 390, "height": 844})
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.goto(f"http://127.0.0.1:{PORT}/", wait_until="load")
        p.wait_for_timeout(700)
        p.evaluate("()=>{localStorage.clear();localStorage.setItem('dog-puzzle-world-v1',JSON.stringify({clears:{},boards:{},settings:{lang:0,sound:false,music:false,vibration:false}}))}")
        p.reload(wait_until="load")
        p.wait_for_timeout(1200)

        def open_tile(label):
            # Walk back to home first: the pager leaves us deep inside a list.
            for _ in range(6):
                if p.evaluate("()=>!!document.querySelector('button.tile')"):
                    break
                p.evaluate("()=>{const b=document.querySelector('button.back');if(b)b.click()}")
                p.wait_for_timeout(250)
            p.evaluate("(label)=>{const t=[...document.querySelectorAll('button.tile')].find(b=>b.textContent.includes(label));if(t)t.click();else throw new Error('no tile '+label)}", label)
            p.wait_for_timeout(500)

        for label, name in [("あそぶ", "play"), ("犬図鑑", "book"), ("コレクション", "collection")]:
            open_tile(label)
            cards = p.locator(".card")
            n = cards.count()
            assert n == 12, (name, n)
            assert p.locator("[data-pager=label]").inner_text().startswith("1 / "), (name, p.locator("[data-pager=label]").inner_text())
            first = cards.first.inner_text()
            prev = p.locator("[data-pager=prev]")
            assert prev.is_disabled(), (name, "prev must be disabled on page 1")
            p.locator("[data-pager=next]").click()
            p.wait_for_timeout(250)
            assert p.locator("[data-pager=label]").inner_text().startswith("2 / "), (name, "next")
            assert p.locator(".card").first.inner_text() != first, (name, "page 2 must show different dogs")
            p.locator("[data-pager=prev]").click()
            p.wait_for_timeout(250)
            assert p.locator(".card").first.inner_text() == first, (name, "back to page 1")
            # Keep clicking to the last page: no page is empty.
            for _ in range(20):
                nxt = p.locator("[data-pager=next]")
                if nxt.is_disabled():
                    break
                nxt.click()
                p.wait_for_timeout(120)
            assert p.locator(".card").count() > 0, (name, "last page must not be empty")
            assert p.locator("[data-pager=next]").is_disabled(), (name, "next disabled on last page")

        # The book search reaches a breed that is not on page 1 (page size 12).
        open_tile("犬図鑑")
        p.locator("[data-filter=query]").fill("サモエド")
        p.wait_for_timeout(400)
        found = p.locator(".card").all_inner_texts()
        assert any("サモエド" in t for t in found), ("Samoyed is breed 15, page 2", found[:3])
        assert p.locator("[data-pager=label]").count() == 0, "a filtered result fits on one page"
        p.locator("[data-filter=query]").fill("")
        p.wait_for_timeout(400)
        assert p.locator("[data-pager=label]").count() == 1

        assert not errors, errors
        print("PASS grid pages: play / book / collection show 12 cards per phone page with a working pager, "
              "the last page is never empty, and the book search reaches breeds beyond page 1. No JS errors.")
        b.close()
finally:
    server.terminate()
