"""Auto 임시저장 for james's PC: picks up new drafts Claude pushes and saves them to Naver as 임시저장.

Runs every 10 minutes from Windows 작업 스케줄러 (see install line below). Each run:
  1. lists the public repo's claude/* branches and reads the ones that changed (GitHub API, no login),
  2. finds publishing/drafts/<YYYY-MM-DD-N>/ folders dated today (KST),
  3. downloads any folder that is new or changed since the last run into drafts\\<name>,
  4. runs `python naver_publish.py drafts\\<name>` (임시저장 only, never 발행),
  5. remembers the folder NAME in auto_save_done.json: each folder is tried exactly once, ever.
     (james 11/6: 8 duplicate 임시저장 copies) A re-pushed or changed folder is NOT saved again,
     and a failed run is not retried automatically. To save an updated draft, Claude pushes it
     under a new folder name (e.g. 2026-11-06-1b).
james then opens the Naver blog app > 글쓰기 > 임시저장, picks the category and presses 발행.

Install: double-click install_task.bat once. The task runs `pythonw run_auto_save.pyw` (no window, no popups;
run_hidden.vbs was blocked on the company PC with VBScript error 800A0046, 11/16).
Remove: schtasks /delete /tn NaverAutoSave /f
Needs the PC on and james logged in to Windows (Chrome opens a window while it types).
"""
import datetime
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO = "chanhee9709-afk/football-blog-cards"
API = f"https://api.github.com/repos/{REPO}"
HERE = Path(__file__).resolve().parent
DRAFTS = HERE / "drafts"
DONE = HERE / "auto_save_done.json"
KST = datetime.timezone(datetime.timedelta(hours=9))
# 12/1 (james: 네이버 '비정상 접근' 보호모드 반복): once Naver asks to log in, this file is written and NO run touches
# Naver again until james logs in himself with `python naver_publish.py --login` (that deletes the file).
# Before, an expired login was re-checked every 10 minutes all day (6 visits/hour to the login page).
BLOCK = HERE / "NAVER_LOGIN_NEEDED.txt"
ACCESS_LOG = HERE / "naver_access.log"  # one line per Naver visit, kept whatever launcher runs this


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "naver-auto-save", "Accept": "application/vnd.github+json"})
    data = urllib.request.urlopen(req, timeout=30).read()
    return data if raw else json.loads(data)


GAP_SECONDS = 0  # james 12/2 chose back-to-back (no pause); raise to 300 if 보호모드 comes back


def log(*a):
    line = " ".join([datetime.datetime.now(KST).strftime("%m/%d %H:%M"), *map(str, a)])
    print(line, flush=True)
    with open(ACCESS_LOG, "a", encoding="utf-8") as f:  # auto_save.log stopped growing after 11/5; this one always does
        f.write(line + "\n")


def notify(text):
    """Windows popup that does not block this run (pythonw has no console). Best effort."""
    try:
        code = ("import ctypes;ctypes.windll.user32.MessageBoxW(0,%r,'네이버 자동 임시저장',0x40|0x40000)" % text)
        exe = Path(sys.executable).with_name("pythonw.exe")
        subprocess.Popen([str(exe if exe.exists() else sys.executable), "-c", code],
                         creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
    except Exception:
        pass


RUNLOCK = HERE / "auto_save_running.lock"


def fetch_photos():
    """12/3: Wikimedia Commons answers 429 to the shared cloud IP, so Claude drops PHOTO_REQUEST.json here
    ([{"url": "https://upload.wikimedia.org/...", "file": "Son_Heung-min.jpg"}, ...]) and this PC downloads
    the free-licensed photos into the photos folder for Claude to pick up. Not a Naver visit."""
    req = HERE / "PHOTO_REQUEST.json"
    if not req.exists():
        return
    items = json.loads(req.read_text(encoding="utf-8"))
    req.unlink()
    out = HERE / "photos"
    out.mkdir(exist_ok=True)
    ok = 0
    for it in items:
        if not it["url"].startswith(("https://upload.wikimedia.org/", "https://commons.wikimedia.org/")):
            continue
        dest = out / Path(it["file"]).name
        try:
            r = urllib.request.Request(it["url"], headers={"User-Agent": "FootballBlogThumb/1.0 (personal blog thumbnail tool)"})
            dest.write_bytes(urllib.request.urlopen(r, timeout=60).read())
            ok += 1
        except Exception as e:
            # 12/3: Python's cert bundle rejects the company network's certificate for Wikimedia;
            # Windows' own curl.exe checks against the Windows certificate store instead (still verified)
            r = subprocess.run(["curl.exe", "-sSfL", "-A", "FootballBlogThumb/1.0 (personal blog thumbnail tool)",
                                "-o", str(dest), it["url"]], capture_output=True, text=True)
            if r.returncode == 0 and dest.exists() and dest.stat().st_size > 1000:
                ok += 1
            else:
                print("사진 받기 실패:", it["file"], e, r.stderr[:200], flush=True)
        __import__("time").sleep(1)
    (out / "_done.txt").write_text(datetime.datetime.now(KST).strftime("%m/%d %H:%M ") + f"{ok}/{len(items)}", encoding="utf-8")


def main():
    (HERE / "last_run.txt").write_text(datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M:%S ") + sys.executable, encoding="utf-8")
    try:
        _guarded()
    except Exception:
        import traceback
        with open(HERE / "auto_save_error.log", "a", encoding="utf-8") as f:
            f.write(datetime.datetime.now(KST).strftime("%m/%d %H:%M ") + traceback.format_exc() + "\n")
        raise


def _guarded():
    if BLOCK.exists():  # stay away from Naver until james logs in himself
        return
    # 12/2: a run can now last a while (5-min pauses), so never let a second run type at the same time
    import os, time
    if RUNLOCK.exists() and time.time() - RUNLOCK.stat().st_mtime < 3 * 3600:
        print("다른 자동저장이 아직 돌고 있어요. 이번 회차는 건너뛰어요.", flush=True)
        return
    RUNLOCK.write_text(str(os.getpid()), encoding="utf-8")
    try:
        req = HERE / "INSPECT_PUBLISH.txt"  # 12/3: one-shot request from Claude to dump the 발행/예약 dialog
        if req.exists():
            req.unlink()
            log("발행 창 구조 검사 (--inspect, 입력/저장 없음)")
            subprocess.run([sys.executable, str(HERE / "naver_publish.py"), "--inspect"], stdin=subprocess.DEVNULL,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        fetch_photos()
        _main()
    finally:
        RUNLOCK.unlink(missing_ok=True)


def _main():
    state = json.loads(DONE.read_text(encoding="utf-8")) if DONE.exists() else {}
    done, heads, seen = state.setdefault("done", {}), state.setdefault("heads", {}), state.setdefault("seen", {})
    today = datetime.datetime.now(KST).date()
    days = {str(today)}  # today only (11/6): yesterday's folders were already handled
    # only branches whose head moved since the last run cost an API call (GitHub allows 60/hour without login)
    for br in get(f"{API}/branches?per_page=100"):
        name, head = br["name"], br["commit"]["sha"]
        if not name.startswith("claude/") or heads.get(name) == head:
            continue
        heads[name] = head
        for t in get(f"{API}/git/trees/{head}?recursive=1")["tree"]:
            parts = t["path"].split("/")
            if t["type"] == "tree" and len(parts) == 3 and parts[:2] == ["publishing", "drafts"]:
                seen[parts[2]] = [t["sha"], head, t["path"]]
    found = {k: v for k, v in seen.items() if k[:10] in days}
    for name in sorted(found):
        sha, commit_sha, path = found[name]
        if name in done:
            continue
        files = [t for t in get(f"{API}/git/trees/{sha}")["tree"] if t["type"] == "blob"]
        if not any(f["path"] == "publish.json" for f in files):
            log(name, "publish.json 없음, 건너뜀")
            continue
        out = DRAFTS / name
        out.mkdir(parents=True, exist_ok=True)
        for f in files:
            url = f"https://raw.githubusercontent.com/{REPO}/{commit_sha}/{path}/{urllib.request.quote(f['path'])}"
            (out / f["path"]).write_bytes(get(url, raw=True))
        # mark as done BEFORE typing, so a crash or error mid-save can never cause a second copy
        done[name] = sha
        DONE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
        # 12/3 james: posts go live by themselves in the 07-09 commute window -> 예약 발행 when publish_at is set
        pub = json.loads((out / "publish.json").read_text(encoding="utf-8"))
        args = []
        if pub.get("publish_at"):
            at = datetime.datetime.strptime(pub["publish_at"].strip(), "%Y-%m-%d %H:%M").replace(tzinfo=KST)
            soon = datetime.datetime.now(KST) + datetime.timedelta(minutes=15)  # Naver needs a future 10-min slot
            if at < soon:
                at = soon + datetime.timedelta(minutes=(10 - soon.minute % 10) % 10)
            at = at.replace(minute=at.minute // 10 * 10, second=0, microsecond=0)
            args = ["--publish", "--at", at.strftime("%Y-%m-%d %H:%M")]
            log(name, f"{len(files)}개 파일 받음, {at:%H:%M} 예약 발행 시작 ({pub.get('visibility') or '전체공개'})")
        else:
            log(name, f"{len(files)}개 파일 받음, 임시저장 시작")
        out_fd = sys.stdout if hasattr(sys.stdout, "fileno") and not sys.stdout.isatty() else None  # pythonw: into auto_save.log
        r = subprocess.run([sys.executable, str(HERE / "naver_publish.py"), str(out), *args], stdin=subprocess.DEVNULL,
                           stdout=out_fd, stderr=subprocess.STDOUT if out_fd else None,
                           env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
        if r.returncode == 0:
            log(name, "예약 발행 등록 끝" if args else "임시저장 끝")
        elif r.returncode == 4:
            log(name, "예약 발행 실패 -> 임시저장으로 남김 (drafts 폴더의 _publish_error.png 참고)")
            notify(f"{name}: 예약 발행이 안 돼서 임시저장으로 남겼어요. 네이버 임시저장 글에서 직접 발행해 주세요.")
        elif r.returncode == 3:  # Naver asked to log in: nothing was typed, so retry this folder later (11/16)
            del done[name]
            DONE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
            msg = ("네이버가 로그인(또는 보호조치 확인)을 요구해서 자동 임시저장을 멈췄어요. 다시 접속 시도하지 않아요.\n"
                   "1) 휴대폰 네이버 앱/PC에서 보호조치를 직접 풀고\n"
                   "2) cmd에서 cd C:\\Users\\Intellian\\naver-publish 후 python naver_publish.py --login 으로 직접 로그인하면\n"
                   "다음 10분 회차부터 이어서 저장해요.")
            BLOCK.write_text(datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M ") + name + "\n" + msg, encoding="utf-8")
            log(name, "네이버 로그인 요구 -> 멈춤, NAVER_LOGIN_NEEDED.txt 생성 (james가 --login 할 때까지 네이버 접속 안 함)")
            notify(msg)
        else:
            log(name, f"실패 (코드 {r.returncode}). 다시 시도하지 않아요: 임시저장 목록 확인 후 Claude에게 말해 주세요")
        if r.returncode == 3:
            break
        # 12/2 james: one run saves every pending draft back-to-back again (his choice)
        # (12/1 보호모드 came while 7 drafts were typed back-to-back with no pause)
        if GAP_SECONDS and any(k not in done for k in found):
            log(f"다음 원고까지 {GAP_SECONDS}초 쉬어요")
            __import__("time").sleep(GAP_SECONDS)
    DONE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    if all(k in done for k in found):
        print("새 원고 없음", flush=True)  # not into naver_access.log: only real Naver visits go there


if __name__ == "__main__":
    main()
