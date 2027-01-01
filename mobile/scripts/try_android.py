#!/usr/bin/env python3
"""Opens the app on a connected (virtual) phone and goes through the main screens, without a connection at the end.

    python3 scripts/try_android.py app.apk      # screenshots and log in try/
"""
import html
import re
import subprocess
import sys
import time
from pathlib import Path

APP, OUT = "com.jgslearningenglish.app", Path("try")
OUT.mkdir(exist_ok=True)
shots = 0
missing = []


def adb(*a, binary=False):
    r = subprocess.run(["adb", *a], capture_output=True, timeout=120)
    return r.stdout if binary else r.stdout.decode(errors="replace")


def screen():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return html.unescape(adb("shell", "cat", "/sdcard/ui.xml")).replace("\u00a0", " ")


def find(text, wait=15):
    end = time.time() + wait
    while time.time() < end:
        for node in re.findall(r"<node [^>]*>", screen()):
            label = " ".join(re.findall(r'(?:text|content-desc)="([^"]*)"', node)).strip()
            box = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', node)
            if re.search(text, label) and box:
                x1, y1, x2, y2 = map(int, box.groups())
                if x2 > x1 and y2 > y1:
                    return (x1 + x2) // 2, (y1 + y2) // 2
        time.sleep(1)
    shot("missing")
    missing.append(text)         # go on with the other screens; the run fails at the end
    print("Not found on the screen:", text)


def tap(text):
    at = find(text)
    if not at:
        return
    x, y = at
    adb("shell", "input", "tap", str(x), str(y))
    time.sleep(1.5)


def seen(text, wait=8):
    end = time.time() + wait
    while time.time() < end:
        if any(re.search(text, x) for x in re.findall(r'(?:text|content-desc)="([^"]*)"', screen())):
            return True
    return False


def shot(name):
    global shots
    shots += 1
    (OUT / f"{shots:02d}-{name}.png").write_bytes(adb("exec-out", "screencap", "-p", binary=True))


def save_log():
    log = adb("logcat", "-d")
    lines = [x for x in log.splitlines() if re.search(r"ReactNative|AndroidRuntime|FATAL|jgslearning|ExoPlayer|DEBUG|SoLoader|libc ", x)]
    (OUT / "log.txt").write_text("\n".join(lines))
    print("\n".join([x for x in lines if re.search(r" [EF] ", x)][:60]))
    return log


def main():
    print(adb("install", "-r", sys.argv[1]))
    adb("logcat", "-c")
    start = adb("shell", "am", "start", "-W", "-n", f"{APP}/.MainActivity")
    print(start)
    for _ in range(3):           # just after the phone has started, its home screen can come back in front
        time.sleep(4)
        if APP in adb("shell", "dumpsys", "activity", "activities").split("ResumedActivity", 1)[-1][:200]:
            break
        adb("shell", "am", "start", "-W", "-n", f"{APP}/.MainActivity")
    find("^(Continuer|Continue)", 60); shot("welcome")
    tap("^(English)"); tap("^Continue"); tap("^Continue"); tap("19:00"); tap("^Start")
    if seen("(?i)^allow$"):
        tap("(?i)^allow$")
    find("Your goal today"); shot("today")
    print("reminder:", "jgslearningenglish" in adb("shell", "dumpsys", "alarm"))
    tap("Your next lesson"); find("Understand"); shot("lesson")
    tap("^Start"); tap("^Continue"); shot("section")
    adb("shell", "input", "keyevent", "4"); time.sleep(1); shot("back-asks"); tap("^Leave")
    tap("Listen and act"); shot("dialogue"); tap("^Anna"); time.sleep(1)
    tap("^Speak")
    if seen("(?i)while using"):
        tap("(?i)while using")
    time.sleep(2); shot("recording"); tap("I have finished"); tap("Listen to myself"); shot("recorded")
    adb("shell", "input", "keyevent", "4"); time.sleep(1); adb("shell", "input", "keyevent", "4"); time.sleep(1)
    # Lesson video in YouTube's player, and the PDF of the summary sheet.
    back = lambda: (adb("shell", "input", "keyevent", "4"), time.sleep(2))
    tap("Lesson video"); time.sleep(12); shot("video"); back()
    adb("shell", "input", "swipe", "540", "1700", "540", "700", "400"); time.sleep(1)
    tap("The whole lesson on one page"); time.sleep(1)
    for _ in range(3):
        adb("shell", "input", "swipe", "540", "1700", "540", "500", "300"); time.sleep(1)
    tap("Download as PDF"); time.sleep(8); shot("save-pdf"); back()
    tap("^(. )?Share"); time.sleep(4); shot("share-pdf"); back()
    # Without a connection: a level A1 sound must still play.
    adb("shell", "svc", "wifi", "disable"); adb("shell", "svc", "data", "disable"); time.sleep(3)
    adb("shell", "am", "force-stop", APP); adb("shell", "am", "start", "-W", "-n", f"{APP}/.MainActivity")
    find("Your goal today", 40); shot("offline-today")
    tap("^Lessons"); shot("lessons"); tap("Summary sheets"); tap("^Sheet A1 1"); find("Key points"); shot("offline-sheet"); adb("shell", "input", "keyevent", "4"); time.sleep(1); tap("^Speak"); shot("speak"); tap("^My words"); shot("words"); tap("^Me"); shot("me")
    log = save_log()
    if f"Process: {APP}" in log or "FATAL EXCEPTION" in log:
        raise SystemExit("The app stopped: see log.txt")
    if missing:
        raise SystemExit(f"Not found: {missing}")
    print("OK: every screen opened")


if __name__ == "__main__":
    main()
