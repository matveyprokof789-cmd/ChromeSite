import ctypes
import os
import shutil
import winreg
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

INSTALL_DIR = os.path.join(os.environ["LOCALAPPDATA"], "ChromeSite")
EXT_KEY = r"Software\Classes\.chrs"
PROG_ID = "ChromeSite.File"
PROG_KEY = rf"Software\Classes\{PROG_ID}"

# 1. Тихий запускатор на VBScript (убирает чёрное окно и запускает PowerShell-скрипт)
VBS_CODE = r'''Set args = WScript.Arguments
If args.Count = 0 Then WScript.Quit
filePath = args(0)
psPath = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName) & "\chrs_runner.ps1"
cmd = "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & psPath & """ """ & filePath & """"
CreateObject("WScript.Shell").Run cmd, 0, False
'''

# 2. Обработчик на PowerShell: читает .chrs, открывает Chrome, жмёт Ctrl+L, вставляет текст и жмёт Enter
PS1_CODE = r'''param([string]$FilePath)
if (-not (Test-Path -LiteralPath $FilePath)) { exit }

$lines = Get-Content -LiteralPath $FilePath -Encoding UTF8 | Where-Object { $_.Trim() -ne "" }
$text = ($lines -join " ").Trim()
if ([string]::IsNullOrWhiteSpace($text)) { exit }

$chromePaths = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LocalAppData\Google\Chrome\Application\chrome.exe"
)
$chrome = $chromePaths | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $chrome) {
    $reg = Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe" -ErrorAction SilentlyContinue
    if ($reg) { $chrome = $reg.'(default)' }
}
if (-not $chrome) { exit }

Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Clipboard]::SetText($text)

Start-Process -FilePath $chrome
Start-Sleep -Milliseconds 900

$wshell = New-Object -ComObject WScript.Shell
for ($i = 0; $i -lt 15; $i++) {
    if ($wshell.AppActivate("Chrome")) { break }
    Start-Sleep -Milliseconds 200
}
Start-Sleep -Milliseconds 250

[System.Windows.Forms.SendKeys]::SendWait("^l")
Start-Sleep -Milliseconds 120
[System.Windows.Forms.SendKeys]::SendWait("^v")
Start-Sleep -Milliseconds 120
[System.Windows.Forms.SendKeys]::SendWait("{ENTER}")
'''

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
        self.title("Chrome Site (.chrs) — Установщик v1.1")
        self.geometry("450x270")
        self.resizable(False, False)

        self.chrome_exe = find_chrome()

        ctk.CTkLabel(
            self,
            text="Chrome Site (.chrs) v1.1",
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
            vbs_path = os.path.join(INSTALL_DIR, "chrs_launch.vbs")
            ps1_path = os.path.join(INSTALL_DIR, "chrs_runner.ps1")

            with open(vbs_path, "w", encoding="utf-8") as f:
                f.write(VBS_CODE)
            # Сохраняем с UTF-8 BOM, чтобы PowerShell 5.1 корректно читал кириллицу
            with open(ps1_path, "w", encoding="utf-8-sig") as f:
                f.write(PS1_CODE)

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, EXT_KEY) as key:
                winreg.SetValue(key, "", winreg.REG_SZ, PROG_ID)
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{EXT_KEY}\ShellNew") as key:
                winreg.SetValueEx(key, "NullFile", 0, winreg.REG_SZ, "")

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, PROG_KEY) as key:
                winreg.SetValue(key, "", winreg.REG_SZ, "Файл Chrome Site (.chrs)")

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\DefaultIcon") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, f"{self.chrome_exe},0")

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\shell\open\command") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, f'wscript.exe "{vbs_path}" "%1"')

            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\shell\edit") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, "Изменить текст (.chrs)")
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{PROG_KEY}\shell\edit\command") as key:
                winreg.SetValue(key, "", winreg.REG_SZ, 'notepad.exe "%1"')

            ctypes.windll.shell32.SHChangeNotify(0x08000000, 0x0000, None, None)

            self.status_label.configure(
                text="✓ Установлено! Откройте любой файл .chrs для проверки.",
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
