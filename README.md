# CRIMSON EYE

A standalone animated desktop eye interface for Windows, built with Python and PySide6.

## Run from source
Requires Python 3.11+.

```powershell
py -m pip install -r requirements.txt
py main.py
```

## Controls
- **Space** — pause / resume animation
- **F11** — toggle fullscreen
- **Esc** — leave fullscreen, or close the app

## Download the Windows executable
Every push to `main` and every manual workflow run starts a Windows build.

1. Open the repository's **Actions** tab.
2. Select **Build Windows EXE**.
3. Open the completed run and download the **CRIMSON-EYE-Windows** artifact.

The ZIP artifact contains `CRIMSON-EYE.exe` and this README. Python is not required on the target PC.

## Build locally
```powershell
py -m pip install -r requirements.txt
py -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name CRIMSON-EYE main.py
```
