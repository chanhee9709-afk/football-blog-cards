"""Post a finalized draft to Naver Blog through the SmartEditor ONE web editor (Playwright).

Naver has no posting API, so this drives the real editor like koni's publisher does.
Run it on james's own computer: the Naver login lives in a browser profile there and never leaves it.

  pip install playwright pyyaml && python -m playwright install chromium
  python naver_publish.py --login                 # once: a window opens, james logs in himself
                                                  #   (check "로그인 상태 유지"), then closes the window
  python naver_publish.py <draft dir>             # fill the editor and press 임시저장 only (default)
  python naver_publish.py <draft dir> --publish   # press 발행; 예약 발행 when publish_at / --at is set (12/3)
                                                  #   publish.json "visibility": 전체공개(기본)/이웃공개/서로이웃공개/비공개
  python naver_publish.py --inspect               # dump the 발행/예약 layer to _inspect/ (no typing, no save)

<draft dir> must hold publish.json from finalize.py plus the image files.
What it does (koni's list): first ## -> 인용구 '프레임', other ## -> '따옴표', > -> '버티컬 라인',
optional body font (--font 마루부리), cover image on top, [IMAGE] slots filled, tables drawn as
images, footer source line + #tag line, tag box + category filled.

Login (11/16, james kept getting Naver '비정상 로그인/비밀번호 변경' prompts): the script never types
the password. It used to start Chrome through Playwright each run (automation flags, navigator.webdriver,
a fresh browser process ~15x a day), which Naver's security can read as an abnormal session.
Now Chrome is started as a normal browser on the same profile with a local debug port and LEFT OPEN;
each run only attaches, opens one tab, and closes that tab. Same cookies, same process, no automation flags.
If the window is closed, the next run simply reopens it (still logged in via '로그인 상태 유지').
If Naver ever asks to log in again, the run stops with exit code 3 (auto_save retries later); james runs --login.
SmartEditor class names change now and then; all selectors sit in SEL so a fix is one line.
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

BLOG_ID = "chanheejk"
PROFILE = Path.home() / ".naver-publish-profile"
WRITE_URL = f"https://blog.naver.com/PostWriteForm.naver?blogId={BLOG_ID}"
FONT_DIR = Path(__file__).resolve().parent.parent / "assets" / "fonts"
CHANNEL = "chrome"  # the installed Google Chrome; Windows blocks Playwright's own unsigned Chromium build
DEBUG_PORT = 9333  # local only (127.0.0.1); the script attaches to the already-open Chrome through it
BLOCK = Path(__file__).resolve().with_name("NAVER_LOGIN_NEEDED.txt")  # 12/1: written on a login/보호조치 page; --login removes it
PUBLISH_FAILED = 4  # 12/3: 예약/발행 step failed; the post was kept as 임시저장 instead
LOGIN_EXPIRED = 3  # exit code auto_save.py understands: retry later, after james logs in again
TYPE_PAUSE = 150  # ms; SmartEditor handles inserted text async, an Enter sent too soon splits or misplaces the line

SEL = {
    "frame": "#mainFrame",
    "draft_popup_cancel": ".se-popup-button-cancel",
    "help_close": ".se-help-panel-close-button",
    "title": ".se-documentTitle .se-text-paragraph",
    "body_first": ".se-component.se-text .se-text-paragraph",
    "quote_menu": "button.se-document-toolbar-select-option-button[data-name='quotation']",  # the ▾ next to 인용구
    "quote_style": {  # SmartEditor quotation layouts (인용구 1 / 2 / 6 in the ▾ menu)
        "quote": "button.se-toolbar-option-insert-quotation-default-button",
        "line": "button.se-toolbar-option-insert-quotation-quotation_line-button",
        "frame": "button.se-toolbar-option-insert-quotation-quotation_corner-button",
    },
    "last_paragraph": ".se-components-wrap > .se-component.se-text:last-child .se-text-paragraph >> nth=-1",
    "image_component": ".se-components-wrap > .se-component.se-image",
    "image_button": "button.se-image-toolbar-button",
    "font_button": "button.se-font-family-toolbar-button",
    "font_option": "button.se-toolbar-option-font-family-{name}-button",
    "save": "button[class*='save_btn']",
    "save_count": "button[class*='save_count_btn']",
    "publish": "button[class*='publish_btn']",
    "category_open": "button[class*='selectbox_button']",
    "category_item": "label[for$='_{name}']",  # radios are id'd '<번호>_<카테고리 이름>'
    "tag_input": "#tag-input",
    "reserve_radio": "label[for='radio_time2']",
    "reserve_hour": "select[class*='hour_option']",
    "reserve_minute": "select[class*='minute_option']",
    "reserve_date": "input[class*='input_date']",
    "confirm": "button[class*='confirm_btn']",
}
FONT_NAMES = {"마루부리": "maruburi", "나눔고딕": "nanumgothic", "나눔명조": "nanummyeongjo"}


def chrome_exe():
    for base in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
        if base and (Path(base) / "Google/Chrome/Application/chrome.exe").exists():
            return str(Path(base) / "Google/Chrome/Application/chrome.exe")
    for path in ("/usr/bin/google-chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if Path(path).exists():
            return path
    sys.exit("Chrome을 찾지 못했어요")


def chrome_running():
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{DEBUG_PORT}/json/version", timeout=2).read()
        return True
    except Exception:
        return False


def open_chrome(p):
    """Attach to the profile's Chrome if it is open, else start it as a normal browser (no automation flags)."""
    if not chrome_running():
        subprocess.Popen([chrome_exe(), f"--remote-debugging-port={DEBUG_PORT}", "--remote-debugging-address=127.0.0.1",
                          f"--user-data-dir={PROFILE}", "--no-first-run", "--no-default-browser-check",
                          "--lang=ko-KR", "--window-size=1280,900", "about:blank"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))  # survives this script ending
        for _ in range(60):
            if chrome_running():
                break
            time.sleep(0.5)
        else:
            sys.exit("Chrome이 열리지 않았어요: 같은 프로필 창이 이미 다른 방식으로 열려 있으면 닫고 다시 해 주세요")
    browser = p.chromium.connect_over_cdp(f"http://127.0.0.1:{DEBUG_PORT}")
    return browser, browser.contexts[0]


def wait_closed(page):
    try:
        page.wait_for_event("close", timeout=0)
    except Exception:  # whole window closed -> connection drops; that also means done
        pass


def table_png(browser, rows, out):
    """SmartEditor tables are fiddly to drive, so draw the table as an image in the blog's style."""
    face = ""
    if (FONT_DIR / "Pretendard-Regular.otf").exists():  # else fall back to a system Korean font
        font = (FONT_DIR / "Pretendard-Regular.otf").as_uri()
        bold = (FONT_DIR / "Pretendard-Bold.otf").as_uri()
        face = f"@font-face{{font-family:P;src:url({font})}} @font-face{{font-family:P;font-weight:700;src:url({bold})}}"
    head = "".join(f"<th>{c}</th>" for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows[1:])
    html = f"""<html><head><meta charset="utf-8"><style>
{face}
body{{margin:0;padding:0;background:#fff;font-family:P,'Malgun Gothic','Apple SD Gothic Neo',sans-serif;width:693px}}
table{{border-collapse:collapse;width:100%;font-size:15px}}
th,td{{border:1px solid #e3e3e3;padding:10px 12px;color:#333;text-align:left}} th{{background:#f7f7f7;font-weight:700}}
</style></head><body><table><tr>{head}</tr>{body}</table></body></html>"""
    page = browser.new_page(viewport={"width": 693, "height": 300}, device_scale_factor=2)
    page.set_content(html)
    page.locator("body").screenshot(path=str(out))
    page.close()


CHUNK = 40  # 11/23: long lines inserted in one go were cut off (~110 chars) when Enter arrived before SmartEditor finished


def caret_text(page):
    return page.evaluate("""() => { const s = document.getSelection(); let n = s && s.anchorNode;
        while (n && !(n.classList && n.classList.contains('se-text-paragraph'))) n = n.parentNode;
        return n ? n.textContent : null; }""")


def insert_safely(page, text):
    """Insert text in small chunks and wait until the caret paragraph really ends with it before going on."""
    for i in range(0, len(text), CHUNK):
        page.keyboard.insert_text(text[i:i + CHUNK])
        page.wait_for_timeout(30)
    # compare without any whitespace: SmartEditor stores spaces as nbsp, which made the check miss and wait the full timeout on every line (slow)
    squash = lambda x: "".join(x.replace("\u200b", "").split())
    tail = squash(text)[-10:]
    for _ in range(20):  # up to ~2 s
        t = caret_text(page)
        if t is None or squash(t).endswith(tail):
            break
        page.wait_for_timeout(100)
    page.wait_for_timeout(TYPE_PAUSE)


def type_lines(page, text, bold=False):
    if bold:
        page.keyboard.press("Control+b")
    insert_safely(page, text)
    if bold:
        page.keyboard.press("Control+b")
    page.keyboard.press("Enter")
    page.wait_for_timeout(TYPE_PAUSE)


def keep_paragraph_after(page):
    """Leave an empty paragraph below the caret so the quote/image lands above it and typing can go on there.
    Arrow keys out of a quote land in its '출처 입력' line, and '본문 추가' has no box to click."""
    page.keyboard.press("Enter")
    page.wait_for_timeout(TYPE_PAUSE)
    page.keyboard.press("ArrowUp")
    page.wait_for_timeout(TYPE_PAUSE)


def to_end(page, ed):
    ed.locator(SEL["last_paragraph"]).click()
    page.keyboard.press("End")


def add_quote(page, ed, style, text):
    keep_paragraph_after(page)
    ed.locator(SEL["quote_menu"]).first.click()
    ed.locator(SEL["quote_style"][style]).first.click()
    time.sleep(0.4)
    insert_safely(page, text)
    to_end(page, ed)


def add_image(page, ed, path):
    before = ed.locator(SEL["image_component"]).count()
    keep_paragraph_after(page)
    for attempt in range(3):  # the 사진 button sometimes doesn't open the chooser (popup/caret in a quote)
        try:
            with page.expect_file_chooser(timeout=8000) as fc:
                ed.locator(SEL["image_button"]).first.click()
            fc.value.set_files(str(path))
            break
        except Exception:
            page.keyboard.press("Escape")
            page.wait_for_timeout(600)
            to_end(page, ed)
            if attempt == 2:
                page.screenshot(path=str(Path(path).with_name("_image_fail.png")))
                raise RuntimeError(f"사진 버튼이 열리지 않았어요: {Path(path).name} (화면: _image_fail.png)")
    for _ in range(60):  # upload: wait until the image component shows up
        if ed.locator(SEL["image_component"]).count() > before:
            break
        page.wait_for_timeout(250)
    page.wait_for_timeout(800)
    to_end(page, ed)


def fill(page, ed, pub, draft, browser, font):
    ed.locator(SEL["title"]).first.click()
    insert_safely(page, pub["title"])
    ed.locator(SEL["body_first"]).first.click()
    tmp = draft / "_tables"
    tmp.mkdir(exist_ok=True)
    for i, b in enumerate(pub["blocks"]):
        if b["type"] == "text":
            type_lines(page, b["text"], b.get("bold"))
            if not b.get("small") and not b.get("tight"):
                page.keyboard.press("Enter")  # blank line between sentences (one sentence = one paragraph)
                page.wait_for_timeout(TYPE_PAUSE)
        elif b["type"] == "quote":
            add_quote(page, ed, b["style"], b["text"])
        elif b["type"] == "image":
            add_image(page, ed, draft / b["file"])
        elif b["type"] == "table":
            out = tmp / f"table-{i}.png"
            table_png(browser, b["rows"], out)
            add_image(page, ed, out)
    if font:
        page.keyboard.press("Control+a")
        ed.locator(SEL["font_button"]).first.click()
        ed.locator(SEL["font_option"].format(name=FONT_NAMES[font])).first.click()


def save_draft(page, ed):
    count = ed.locator(SEL["save_count"]).first
    before = count.inner_text().strip()
    ed.locator(SEL["save"]).first.click()
    for _ in range(40):  # the save is async: wait until the 임시저장 counter moves
        page.wait_for_timeout(250)
        if count.inner_text().strip() != before:
            break
    if count.inner_text().strip() != before:
        print("임시저장했어요. 네이버 글쓰기 > 임시저장 글에서 확인해 주세요.")
    else:  # also happens when a draft with the same title is updated in place
        print("임시저장 숫자가 그대로예요: 창에서 '저장'이 됐는지 직접 확인해 주세요.")


OPEN_IDS = {"전체공개": "open_public", "이웃공개": "open_neighbor", "서로이웃공개": "open_both_neighbor", "비공개": "open_private"}


def pick_date(ed, page, day):
    """The date box is read-only (jQuery UI datepicker, 12/3 inspect): open it, go to the month, click the day."""
    want = f"{day.year}. {day.month:02d}. {day.day:02d}"
    box = ed.locator(SEL["reserve_date"]).first
    if box.input_value().strip() == want:
        return
    box.click()
    page.wait_for_timeout(500)
    for _ in range(3):
        title = ed.locator(".ui-datepicker-title").first.inner_text()
        if f"{day.year}" in title and f"{day.month}월" in title:
            break
        ed.locator(".ui-datepicker-next").first.click()
        page.wait_for_timeout(300)
    ed.locator(f"xpath=//div[contains(@class,'ui-datepicker')]//td[not(contains(@class,'ui-state-disabled'))]"
               f"/button[normalize-space(text())='{day.day}']").first.click()
    page.wait_for_timeout(500)
    got = box.input_value().strip()
    if got != want:
        raise RuntimeError(f"예약 날짜가 안 맞아요: {got} (원하는 날짜 {want})")


def publish_dialog(page, ed, pub, really, at=None):
    """Fill the 발행 layer: category, 공개 설정, 예약 time (at = datetime or None for 'now'), then 발행 if really."""
    ed.locator(SEL["publish"]).first.click()
    page.wait_for_timeout(1200)
    ed.locator(SEL["category_open"]).first.click()
    ed.locator(SEL["category_item"].format(name=pub["category"])).first.click()
    vis = pub.get("visibility") or "전체공개"
    ed.locator(f"label[for='{OPEN_IDS[vis]}']").first.click()
    # tags: Naver fills the tag box from the #tag line at the end of the body, so nothing to type here
    if at:
        ed.locator(SEL["reserve_radio"]).first.click()
        page.wait_for_timeout(600)
        pick_date(ed, page, at.date())
        hh, mm = f"{at.hour:02d}", f"{at.minute // 10 * 10:02d}"
        ed.locator(SEL["reserve_hour"]).first.select_option(hh)
        ed.locator(SEL["reserve_minute"]).first.select_option(mm)
        page.wait_for_timeout(300)
        got = (ed.locator(SEL["reserve_date"]).first.input_value().strip(), ed.locator(SEL["reserve_hour"]).first.input_value(),
               ed.locator(SEL["reserve_minute"]).first.input_value())
        if got[1:] != (hh, mm):
            raise RuntimeError(f"예약 시간이 안 맞아요: {got}")
        print("예약 시간:", *got, "/", vis)
    page.screenshot(path=str(Path(pub.get("_dir", ".")) / "_publish_dialog.png"))
    if really:
        url = page.url
        page.on("dialog", lambda d: (print("네이버 확인창:", d.message), d.accept()))  # default would be 'cancel'
        ed.locator(SEL["confirm"]).first.click()
        for _ in range(40):  # wait until the editor goes away (Naver opens the post / 예약 list)
            page.wait_for_timeout(500)
            if page.url != url and "PostWriteForm" not in page.url:
                break
        page.screenshot(path=str(Path(pub.get("_dir", ".")) / "_after_publish.png"))
        if "PostWriteForm" in page.url:
            raise RuntimeError("발행 버튼을 눌렀는데 글쓰기 화면이 그대로예요 (_after_publish.png)")
        print(("예약 발행 완료: " if at else "발행 완료: ") + page.url)
    else:
        print("발행 창까지 채웠어요. 확인하고 직접 '발행'을 눌러 주세요.")


def inspect_publish(page, ed, out):
    """12/3: dump the 발행 dialog (and its 예약 part) so the reservation selectors can be fixed from the cloud.
    Opens an EMPTY write page, never types, never saves; closes the tab at the end."""
    out.mkdir(exist_ok=True)
    def dump(tag):
        page.screenshot(path=str(out / f"{tag}.png"), full_page=False)
        html = page.content() + "".join("\n<!-- FRAME %s -->\n" % f.url + f.content() for f in page.frames[1:] if f.url.startswith("http"))
        (out / f"{tag}.html").write_text(html, encoding="utf-8")
    dump("0-editor")
    try:
        ed.locator(SEL["publish"]).first.click()
        page.wait_for_timeout(1500)
        dump("1-publish-dialog")
        for sel in ("label[for='radio_time2']", "label:has-text('예약')", "text=예약"):
            loc = ed.locator(sel)
            if loc.count():
                loc.first.click()
                page.wait_for_timeout(1000)
                (out / "clicked.txt").write_text(sel, encoding="utf-8")
                break
        dump("2-reserve")
        di = ed.locator(SEL["reserve_date"])
        if di.count():
            di.first.click()
            page.wait_for_timeout(800)
            dump("3-datepicker")
    except Exception as e:
        (out / "error.txt").write_text(repr(e), encoding="utf-8")
    print("검사 끝:", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft", nargs="?")
    ap.add_argument("--login", action="store_true")
    ap.add_argument("--publish", action="store_true", help="press 발행 (default: 임시저장 only)")
    ap.add_argument("--review", action="store_true", help="open the 발행 dialog filled, james presses the button")
    ap.add_argument("--inspect", action="store_true", help="dump the 발행/예약 dialog HTML to _inspect (no typing, no save)")
    ap.add_argument("--at", help="예약 발행 시각 'YYYY-MM-DD HH:MM' (KST, 10분 단위). 없으면 publish.json의 publish_at")
    ap.add_argument("--font", choices=list(FONT_NAMES), default=None)
    a = ap.parse_args()
    if BLOCK.exists() and not a.login:  # 12/1: never knock on Naver while it is asking for a login / 보호조치 check
        print("네이버 로그인이 필요해요(NAVER_LOGIN_NEEDED.txt): python naver_publish.py --login 으로 직접 로그인해 주세요")
        sys.exit(LOGIN_EXPIRED)
    with sync_playwright() as p:
        browser, ctx = open_chrome(p)
        page = ctx.new_page()  # one tab per run; Chrome itself stays open with the login
        if a.login:
            page.goto("https://nid.naver.com/nidlogin.login")
            print("창에서 직접 로그인하고('로그인 상태 유지' 체크) 이 탭을 닫아 주세요. Chrome 창은 열어 두셔도 돼요.")
            wait_closed(page)
            BLOCK.unlink(missing_ok=True)  # james logged in himself: auto_save may visit Naver again
            print("자동 임시저장 다시 켜졌어요.")
            return
        if a.inspect:
            page.goto(WRITE_URL)
            if "nid.naver.com" in page.url or "blog.naver.com" not in page.url:
                page.close()
                sys.exit(LOGIN_EXPIRED)
            page.wait_for_timeout(3000)
            ed = page.frame_locator(SEL["frame"]) if page.locator(SEL["frame"]).count() else page
            for key in ("draft_popup_cancel", "help_close"):
                if ed.locator(SEL[key]).count() and ed.locator(SEL[key]).first.is_visible():
                    ed.locator(SEL[key]).first.click()
                    page.wait_for_timeout(500)
            inspect_publish(page, ed, Path(__file__).resolve().with_name("_inspect"))
            page.close()
            return
        if not a.draft:
            sys.exit(__doc__)
        draft = Path(a.draft)
        pj, md = draft / "publish.json", draft / "post.md"
        if md.exists() and (not pj.exists() or pj.stat().st_mtime < md.stat().st_mtime):
            import subprocess  # post.md is newer than publish.json: rebuild it first
            subprocess.run([sys.executable, str(Path(__file__).with_name("finalize.py")), str(draft)], check=True)
        pub = json.loads((draft / "publish.json").read_text(encoding="utf-8"))
        pub["_dir"] = str(draft)
        at_text = a.at or pub.get("publish_at")
        at = __import__("datetime").datetime.strptime(at_text.strip(), "%Y-%m-%d %H:%M") if at_text else None
        if not any(b.get("cover") for b in pub["blocks"]):
            sys.exit("썸네일(thumbnail_file)이 아직 없어요: james의 Gemini 이미지가 오면 finalize부터 다시 돌려요")
        page.goto(WRITE_URL)
        if "nid.naver.com" in page.url or "blog.naver.com" not in page.url:  # login / 보호조치 / captcha page:
            # never type the password and never retry; stop and let james handle it himself (12/1)
            BLOCK.write_text(time.strftime("%Y-%m-%d %H:%M ") + page.url + "\n", encoding="utf-8")
            page.close()
            print("로그인이 풀렸어요: python naver_publish.py --login 으로 직접 다시 로그인해 주세요")
            sys.exit(LOGIN_EXPIRED)
        page.wait_for_timeout(3000)
        # PostWriteForm now hosts the editor in the page itself; older layouts put it in #mainFrame
        ed = page.frame_locator(SEL["frame"]) if page.locator(SEL["frame"]).count() else page
        for key in ("draft_popup_cancel", "help_close"):
            if ed.locator(SEL[key]).count() and ed.locator(SEL[key]).first.is_visible():
                ed.locator(SEL[key]).first.click()
                page.wait_for_timeout(500)
        try:
            fill(page, ed, pub, draft, browser, a.font)
        except Exception:
            page.screenshot(path=str(draft / "_error.png"))  # what the editor looked like when a step failed
            raise
        if not a.publish:
            save_draft(page, ed)  # --review saves too, so nothing is lost if james closes the window
        if a.publish or a.review:
            try:
                publish_dialog(page, ed, pub, a.publish, at)
            except Exception as e:  # 12/3: never lose the typed post: keep it as 임시저장 and report
                page.screenshot(path=str(draft / "_publish_error.png"))
                print("예약/발행 실패, 임시저장으로 남겨요:", repr(e))
                page.keyboard.press("Escape")
                page.wait_for_timeout(800)
                if "PostWriteForm" in page.url:
                    save_draft(page, ed)
                page.close()
                sys.exit(PUBLISH_FAILED)
        if a.review:
            page.wait_for_timeout(500)
            page.screenshot(path=str(draft / "_review.png"))  # the filled 발행 dialog, for checking from afar
            print("james가 창에서 확인하고 '발행'을 누른 뒤 창을 닫으면 끝나요.")
            wait_closed(page)
            return
        if sys.stdin and sys.stdin.isatty():  # auto_save (작업 스케줄러) runs without a keyboard: close right away
            try:  # on Windows NUL also says isatty() -> input() gets EOF; that is not a failure (11/8)
                input("엔터를 누르면 창을 닫아요…")
            except EOFError:
                pass
        page.close()  # only this tab; Chrome and the login stay


if __name__ == "__main__":
    main()
