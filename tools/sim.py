"""Run the game's fixed-step campaign bot in Chromium, without editing index.html."""
import argparse
import json
from pathlib import Path
import shutil
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
ORIGIN = "http://127.0.0.1:8765/"
MATTER = Path("node_modules/matter-js/build/matter.min.js")


def test_page():
    # Only the in-memory page gets the bot and counters. Fail if an anchor moves.
    html = (ROOT / "index.html").read_text()
    hooks = {
        "function release(){": (TOOLS / "bot.js").read_text() + """
window.simReady=()=>!!(sprOk && AD && M && engine && BGn===3 && CIok());
window.simStart=()=>{intro=false;expertMode=true;newRun()};
window.simHasCards=()=>cardOpen;
window.simPrepare=()=>{botCards();if(!S.wave)update(.01);else botShop();setMenu(false)};
let metrics;
window.simWave=acc=>{
  if(!canPrep())throw Error('Expected preparation phase');
  metrics={shots:0,arrows:0,power:0,blast:0,splash:0};
  const result=botNight(acc);
  return {...result,...metrics,victory,blastLv:S.sk.blast};
};
function release(){""",
        "a.blasted=1;": "a.blasted=1;if(a.owner==='p')metrics.blast++;",
        "o.hp-=dd;o.flash=.08;o.burn=": "if(player)metrics.splash++;o.hp-=dd;o.flash=.08;o.burn=",
        "for(const k of r)skCd[k]=": """
  metrics.shots++;metrics.arrows+=n;
  for(let i=arrows.length-n;i<arrows.length;i++)metrics.power+=arrows[i].dmg;
  for(const k of r)skCd[k]=""",
    }
    for anchor, replacement in hooks.items():
        if html.count(anchor) != 1:
            raise RuntimeError(f"Check simulation hook {anchor!r}")
        html = html.replace(anchor, replacement)
    return html.replace("requestAnimationFrame(loop);", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("error", type=float, default=.04, nargs="?")
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--waves", type=int, choices=range(1, 31), default=30)
    parser.add_argument("--matter", type=Path, default=next(
        (p for p in (ROOT / MATTER, TOOLS / MATTER, ROOT.parent / "tower-runtime" / MATTER)
         if p.is_file()), ROOT / MATTER))
    args = parser.parse_args()
    if not args.matter.is_file():
        parser.error("Install matter-js@0.19.0 or provide --matter PATH")
    html = test_page()

    def serve(route):
        url = route.request.url
        if url == ORIGIN:
            return route.fulfill(body=html, content_type="text/html")
        if url.endswith("/matter.min.js"):
            return route.fulfill(path=args.matter, content_type="application/javascript")
        path = (ROOT / urlparse(url).path.lstrip("/")).resolve()
        if url.startswith(ORIGIN) and path.is_relative_to(ROOT) and path.suffix in (".jpg", ".png", ".svg"):
            return route.fulfill(path=path)
        return route.abort()

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"))
        page = browser.new_page(viewport={"width": 1000, "height": 460})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("**/*", serve)
        page.add_init_script(f"let seed={args.seed};Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)")
        page.goto(ORIGIN)
        page.wait_for_function("window.simReady && simReady()", timeout=90000)
        page.evaluate("simStart()")
        page.wait_for_function("simHasCards()")
        for wave in range(1, args.waves + 1):
            page.evaluate("simPrepare()")
            result = page.evaluate("acc=>simWave(acc)", args.error)
            print(json.dumps(result), flush=True)
            if errors or result["left"] or result["n"] != wave:
                raise RuntimeError(errors or result)
            if result["over"]:
                break
        browser.close()


if __name__ == "__main__":
    main()
