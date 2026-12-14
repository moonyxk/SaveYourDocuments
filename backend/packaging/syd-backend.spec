# PyInstaller-Spezifikation fuer das Backend (Sidecar der Tauri-Huelle).
# Aufruf (aus backend/): pyinstaller packaging/syd-backend.spec --noconfirm --clean
# Voraussetzungen: frontend/dist ist gebaut, packaging/tesseract/ ist gefuellt
# (scripts/fetch-tesseract.ps1). Ergebnis: dist/syd-backend/ (onedir, kein Entpacken beim Start).
from pathlib import Path
import sys

from PyInstaller.utils.hooks import collect_all

root = Path(SPECPATH).parent
repo = root.parent

datas, binaries, hiddenimports = [], [], []

# Sentry imports its default integrations dynamically when SENTRY_DSN is set.
sentry_default_integrations = [
    "sentry_sdk.integrations.argv",
    "sentry_sdk.integrations.atexit",
    "sentry_sdk.integrations.dedupe",
    "sentry_sdk.integrations.excepthook",
    "sentry_sdk.integrations.modules",
    "sentry_sdk.integrations.stdlib",
    "sentry_sdk.integrations.threading",
    "sentry_sdk.integrations.unraisablehook",
]
hiddenimports += sentry_default_integrations

for pkg in ("sqlcipher3", "pypdfium2", "pypdfium2_raw", "pi_heif", "uvicorn", "websockets"):
    try:
        d, b, h = collect_all(pkg)
    except Exception:
        continue
    datas += d
    binaries += b
    hiddenimports += h

_abi3t = Path(sys.base_prefix) / "abi3t-compat" / "python3t.dll"
if _abi3t.is_file() and not any(
    Path(source).name.lower() == _abi3t.name.lower() for source, _ in binaries
):
    binaries.append((str(_abi3t), "."))

ui = repo / "frontend" / "dist"
if not (ui / "index.html").exists():
    raise SystemExit("frontend/dist fehlt: zuerst die Oberflaeche bauen (npm run build).")
datas.append((str(ui), "ui"))

tess = root / "packaging" / "tesseract"
if not (tess / "tessdata" / "deu.traineddata").exists():
    raise SystemExit("packaging/tesseract/tessdata/deu.traineddata fehlt: scripts/fetch-tesseract.ps1 ausfuehren.")

a = Analysis(
    [str(root / "packaging" / "syd_entry.py")],
    pathex=[str(root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports + ["syd", "syd.extract"],
    excludes=["tkinter", "pytest"],
    noarchive=False,
)
# Ein im PATH liegendes Tesseract bringt eigene MinGW-/OpenSSL-DLLs mit; PyInstaller darf
# weder diese noch Duplikate aus packaging/tesseract/ nach _internal\ ziehen: Python nutzt
# seine eigenen DLLs aus sys.base_prefix\DLLs, und tesseract.exe laedt seine DLLs direkt
# aus seinem eigenen Unterordner _internal\tesseract\.
_py_dlls = Path(sys.base_prefix) / "DLLs"
_own = {p.name.lower(): str(p) for p in _py_dlls.glob("*.dll")}
_tess_resolved = tess.resolve()


def _from_tesseract(src: str) -> bool:
    try:
        p = Path(src).resolve()
    except OSError:
        p = Path(src)
    s_low = str(p).lower()
    return _tess_resolved in p.parents or "tesseract-ocr" in s_low


_cleaned_binaries = []
for n, s, t in a.binaries:
    if Path(n).parent == Path("."):
        low = Path(n).name.lower()
        if low in _own:
            _cleaned_binaries.append((n, _own[low], t))
            continue
        if _from_tesseract(s):
            continue
    _cleaned_binaries.append((n, s, t))
a.binaries = _cleaned_binaries

pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="syd-backend",
    console=True,  # wird von der Huelle ohne Fenster gestartet
    upx=False,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    Tree(str(tess), prefix="tesseract"),
    name="syd-backend",
    upx=False,
)
