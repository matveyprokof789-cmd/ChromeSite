import ctypes
import os
import shutil
import sys
import winreg
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

INSTALL_DIR = os.path.join(os.environ["LOCALAPPDATA"], "ChromeSite")
EXT_KEY = r"Software\Classes\.chrs"
PROG_ID = "ChromeSite.File"
PROG_KEY = rf"Software\Classes\{PROG_ID}"

def find_chrome():
    paths = [
        r"%ProgramFiles%\Google\Chrome\Application\chrome.exe",
        r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe",
        r"%LocalAppData%\Google\Chrome\Application\chrome.exe",
    ]
    for p in paths:
        expanded = os.path.expandvars(p)
        if os.path.exists(expanded):
            return expanded

    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for sub in (
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe",
            r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe",
        ):
            try:
                with winreg.OpenKey(root, sub) as k:
                    val, _ = winreg.QueryValueEx(k, "")
                    val = val.strip('"')
                    if os.path.exists(val):
                        return val
            except OSError:
                continue
    return None

def delete_reg_tree(root, subkey):
    try:
        with winreg.OpenKey(root, subkey, 0, winreg.KEY_ALL_ACCESS) as key:
            while True:
                try:
                    child = winreg.EnumKey(key, 0)
                    delete_reg_tree(root, f"{subkey}\\{child}")
                except OSError:
                    break
        winreg.DeleteKey(root, subkey)
    except OSError:
        pass

class ChromeSiteInstaller(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Chrome Site (.chrs) — Установщик v1.0")
        self.geometry("440x270")
        self.resizable(False, False)

        self.chrome_exe = find_chrome()

        ctk.CTkLabel(
            self,
            text="Chrome Site (.chrs) v1.0",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(pady=(22, 6))

        chrome_status = "✓ Google Chrome найден на ПК" if self.chrome_exe else "✗ Google Chrome не установлен"
        ctk.CTkLabel(
            self,
            text=chrome_status,
            font=ctk.CTkFont(size=14),
            text_color="#52b788" if self.chrome_exe else "#ff6b6b"
        ).pack(pady=(0, 20))

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=10)

        self.install_btn = ctk.CTkButton(
            btn_frame,
            text="Установить .chrs",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            width=180,
            state="normal" if self.chrome_exe else "disabled",
            command=self.install
        )
        self.install_btn.pack(side="left", padx=10)

        self.uninstall_btn = ctk.CTkButton(
            btn_frame,
            text="Удалить",
            font=ctk.CTkFont(size=14),
            height=40,
            width=110,
            fg_color="#8b2635",
            hover_color="#6e1d29",
            command=self.uninstall
        )
        self.uninstall_btn.pack(side="left", padx=10)

        self.status_label = ctk.CTkLabel(
            self,
            text="Готов к установке" if self.chrome_exe else "Установите Google Chrome и повторите",
            font=ctk.CTkFont(size=12),
            text_color="gray75"
        )
        self.status_label.pack(pady=(15, 10))

    def install(self):
        try:
            os.makedirs(INSTALL_DIR, exist_ok=True)
            base_dir = sys._MEIPASS if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))

            src_runner = os.path.join(base_dir, "chrs_runner.exe")
            dst_runner = os.path.join(INSTALL_DIR, "chrs_runner.exe")
            shutil.copy2(src_runner, dst_runner)

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, EXT_KEY) as key:
                winreg.SetValue(key, "", winreg.REG_SZ, PROG_ID)
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{EXT_KEY}\ShellNew") as key:
                winreg.SetValueEx(key, "NullFile", 0, winreg.REG_SZ, "")

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, PROG_KEY) as key:
                winreg.SetValue(key, "", winreg.REG_SZ, "Файл Chrome Site (.chrs)")

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\DefaultIcon") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, f"{self.chrome_exe},0")

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\shell\open\command") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, f'"{dst_runner}" "%1"')

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\shell\edit") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, "Изменить текст (.chrs)")
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\shell\edit\command") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, 'notepad.exe "%1"')

            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)

            self.status_label.configure(
                text="✓ Установлено! Создайте файл .chrs на рабочем столе и проверьте.",
                text_color="#52b788"
            )
        except Exception as e:
            self.status_label.configure(text=f"Ошибка: {e}", text_color="#ff6b6b")

    def uninstall(self):
        delete_reg_tree(winreg.HKEY_CURRENT_USER, EXT_KEY)
        delete_reg_tree(winreg.HKEY_CURRENT_USER, PROG_KEY)
        if os.path.exists(INSTALL_DIR):
            shutil.rmtree(INSTALL_DIR, ignore_errors=True)
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        self.status_label.configure(text="Формат .chrs удалён из системы.", text_color="#f4a261")

if __name__ == "__main__":
    app = ChromeSiteInstaller()
    app.mainloop()

