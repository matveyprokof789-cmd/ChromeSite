import ctypes
from ctypes import wintypes
import os
import subprocess
import sys
import time
import winreg
import keyboard
import pyperclip

user32 = ctypes.windll.user32

def find_chrome():
    paths = [
        r"%ProgramFiles%\Google\Chrome\Application\chrome.exe",
        r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe",
        r"%LocalAppData%\Google\Chrome\Application\chrome.exe",
    ]
    for path in paths:
        expanded = os.path.expandvars(path)
        if os.path.exists(expanded):
            return expanded

    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for sub in (
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe",
        ):
            try:
                with winreg.OpenKey(root, sub) as key:
                    val, _ = winreg.QueryValueEx(key, "")
                    val = val.strip('"')
                    if os.path.exists(val):
                        return val
            except OSError:
                continue
    return None

def wait_for_window(pid, timeout=8.0):
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def enum_cb(hwnd, lparam):
        if user32.IsWindowVisible(hwnd):
            proc_id = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(proc_id))
            if proc_id.value == pid:
                found.append(hwnd)
                return False
        return True

    deadline = time.time() + timeout
    while time.time() < deadline:
        user32.EnumWindows(enum_cb, 0)
        if found:
            return found[0]
        time.sleep(0.15)
    return None

def main():
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        return

    try:
        with open(sys.argv[1], "r", encoding="utf-8-sig") as f:
            content = " ".join(line.strip() for line in f if line.strip())
    except Exception:
        return

    chrome_exe = find_chrome()
    if not content or not chrome_exe:
        return

    pyperclip.copy(content)

    proc = subprocess.Popen([chrome_exe])
    hwnd = wait_for_window(proc.pid)
    if hwnd:
        user32.SetForegroundWindow(hwnd)
    time.sleep(0.7)

    keyboard.send("ctrl+l")
    time.sleep(0.1)
    keyboard.send("ctrl+v")
    time.sleep(0.1)
    keyboard.send("enter")

if __name__ == "__main__":
    main()


