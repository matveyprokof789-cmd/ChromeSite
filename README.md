<img width="1111" height="769" alt="{CC41FE15-67CE-4B40-A705-9B594700D8E6}" src="https://github.com/user-attachments/assets/db4f5f86-3dcd-442c-ae8d-14924231e457" />

# ChromeSite (`.chrs`)

**ChromeSite** — это удобный формат файлов **`.chrs`** (*Chrome Site*) и графический установщик для Windows, который позволяет открывать нужные сайты или поисковые запросы в **Google Chrome** одним двойным кликом по текстовому файлу.

---

## 🇷🇺 Описание и инструкция (Русский)

### ✨ Возможности
* **Собственный формат файлов `.chrs`** — обычный текстовый файл, внутри которого можно написать ссылку (например, `https://google.com`) или любой поисковый запрос.
* **Мгновенный запуск в Google Chrome** — при двойном клике по файлу `.chrs` открывается Google Chrome и сразу переходит на указанный сайт или запускает поиск.
* **Удобное меню Windows**:
  * Правый клик на рабочем столе → **Создать** → **Файл Chrome Site (.chrs)**.
  * Правый клик по файлу `.chrs` → **Изменить текст (.chrs)** (открывает файл в Блокноте).
* **Простой графический установщик** — устанавливает и удаляет поддержку формата `.chrs` в один клик без прав администратора и без необходимости устанавливать Python на ПК.

### Как установить и использовать
1. Скачайте готовый установщик **`ChromeSite_v1.1.exe`** во вкладке **[Releases](../../releases)**.
2. Запустите файл и нажмите кнопку **«Установить .chrs»**.
3. Создайте файл с расширением **`.chrs`** (или через меню *Правый клик → Создать → Файл Chrome Site (.chrs)*).
4. Нажмите по нему правой кнопкой мыши → **«Изменить текст (.chrs)»**, впишите адрес сайта или текст для поиска и сохраните (`Ctrl + S`).
5. Откройте файл двойным кликом — сайт сразу запустится в Google Chrome!

### ⚠️ Важно: предупреждение антивируса
Поскольку `.exe`-установщик собран с помощью **PyInstaller** и не имеет платной цифровой подписи, антивирусы (**360 Total Security**, **Защитник Windows**, **Kaspersky**, **Dr.Web**) могут выдавать ложное срабатывание (*False Positive*).
* **Решение:** при появлении уведомления нажмите **«Белый список»** / **«Разрешить»** (или добавьте файл в исключения вашего антивируса).
* Весь исходный код полностью открыт в этом репозитории — вы можете проверить его и собрать `.exe` самостоятельно.

### 🛠️ Сборка из исходного кода (для разработчиков)
```bash
pip install customtkinter pyinstaller
py -m PyInstaller --clean --onefile --noconsole --collect-all customtkinter --name "ChromeSite_Setup" setup_v2.py
```

---

## 🇬🇧 Description & Guide (English)

**ChromeSite** is a custom **`.chrs`** (*Chrome Site*) file format and a GUI installer for Windows that lets you open websites or search queries in **Google Chrome** with a simple double-click on a text file.

### ✨ Features
* **Custom `.chrs` file format** — a plain text file where you can write any URL (e.g., `https://google.com`) or search phrase.
* **Instant launch in Google Chrome** — double-clicking a `.chrs` file launches Google Chrome and immediately navigates to the URL or searches the text.
* **Windows Explorer integration**:
  * Right-click on Desktop → **New** → **Файл Chrome Site (.chrs)**.
  * Right-click on a `.chrs` file → **Изменить текст (.chrs)** to edit it in Notepad.
* **Clean GUI Installer** — installs or uninstalls `.chrs` file association in one click without requiring admin rights or Python on the target PC.

### 🚀 Installation & Usage
1. Download the installer (**`ChromeSite_v1.1.exe`** from the **[Releases](../../releases)** tab.
2. Run the installer and click **"Установить .chrs"** (*Install .chrs*).
3. Create a `.chrs` file, edit it with Notepad, type a website URL or search query, and save (`Ctrl + S`).
4. Double-click the `.chrs` file to open it directly in Google Chrome!

### ⚠️ Antivirus Notice (False Positive)
Because the executable is packaged with **PyInstaller** without a paid code-signing certificate, some antivirus programs (**360 Total Security**, **Windows Defender**, etc.) may flag it as a false positive.
* **Solution:** Add the file to your antivirus **Whitelist / Exclusions**, or build it directly from the open-source Python script in this repository.

### 🛠️ Build from Source
```bash
pip install customtkinter pyinstaller
py -m PyInstaller --clean --onefile --noconsole --collect-all customtkinter --name "ChromeSite_Setup" setup_v2.py
```
