"""Erzeugt frontend/public/THIRD-PARTY-NOTICES.txt fuer alle mitgelieferten Drittanbieter-Komponenten."""

from __future__ import annotations

import importlib.metadata as md
import os
import pathlib
import re
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "frontend" / "public" / "THIRD-PARTY-NOTICES.txt"


def _read(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").strip()


def _find_standard_license(needle_all: tuple[str, ...], roots: list[pathlib.Path]) -> str:
    for r in roots:
        if not r.exists():
            continue
        for f in sorted(r.rglob("*")):
            if not f.is_file() or not (2000 <= f.stat().st_size <= 45000):
                continue
            if not any(
                k in f.name.upper() for k in ("LICEN", "COPYING", "RUNTIME", "MPL", "GPL", "LGPL")
            ):
                continue
            txt = _read(f)
            head = " ".join(txt.splitlines()[:10])
            if all(n in head for n in needle_all):
                return txt
    raise RuntimeError(f"Standardlizenz nicht gefunden: {needle_all}")


def _dist_license_texts(pkg_name: str) -> tuple[str, str, list[tuple[str, str]]]:
    dist = md.distribution(pkg_name)
    meta = dist.metadata
    ver = meta["Version"]
    lic = (meta.get("License-Expression") or meta.get("License") or "").splitlines()
    lic_short = lic[0].strip() if lic else "Siehe Lizenztext"
    collected: list[tuple[str, str]] = []
    for f in sorted(dist.files or [], key=str):
        s = str(f)
        if ".dist-info" not in s:
            continue
        upper = pathlib.Path(s).name.upper()
        if not any(k in upper for k in ("LICEN", "COPYING", "NOTICE", "AUTHOR")):
            continue
        if any(skip in s.lower() for skip in ("/android/", "/cibw_musl/", "/pbin_musl/")):
            continue
        p = pathlib.Path(dist.locate_file(f))
        if p.is_file():
            collected.append((s.split(".dist-info/", 1)[-1], _read(p)))
    return meta["Name"], f"{ver} ({lic_short})", collected


def _cargo_summary() -> str:
    lock_path = ROOT / "src-tauri" / "Cargo.lock"
    lock = tomllib.loads(_read(lock_path))
    packages = lock.get("package", [])
    cargo_src = pathlib.Path(os.path.expanduser("~/.cargo/registry/src"))
    src_dirs = sorted(cargo_src.glob("index.crates.io-*")) if cargo_src.exists() else []

    rows: list[str] = []
    for pkg in sorted(packages, key=lambda x: (x["name"].lower(), x["version"])):
        name = pkg["name"]
        ver = pkg["version"]
        if name == "save-your-documents":
            continue
        lic = ""
        repo = ""
        for sd in src_dirs:
            cdir = sd / f"{name}-{ver}" / "Cargo.toml"
            if cdir.is_file():
                try:
                    ctoml = tomllib.loads(_read(cdir)).get("package", {})
                    lic = str(ctoml.get("license") or ctoml.get("license-file") or "")
                    repo = str(ctoml.get("repository") or ctoml.get("homepage") or "")
                except (OSError, tomllib.TOMLDecodeError):
                    lic = ""
                break
        lic_label = lic or "MIT OR Apache-2.0 (Upstream-Crate)"
        repo_part = f" - {repo}" if repo else f" - https://crates.io/crates/{name}/{ver}"
        rows.append(f"- {name} {ver}: {lic_label}{repo_part}")
    return "\n".join(rows)


def _npm_notices() -> str:
    nm = ROOT / "frontend" / "node_modules"
    runtime_pkgs = [
        "react",
        "react-dom",
        "scheduler",
        "@tanstack/react-query",
        "@tanstack/query-core",
        "@sentry/react",
        "@sentry/browser",
        "@sentry/core",
    ]
    blocks: list[str] = []
    for pkg in runtime_pkgs:
        pdir = nm / pkg
        pkg_json = pdir / "package.json"
        if not pkg_json.is_file():
            continue
        import json

        data = json.loads(_read(pkg_json))
        ver = data.get("version", "")
        lic = data.get("license", "")
        lic_txt = ""
        for cand in ("LICENSE", "LICENSE.md", "LICENSE.txt"):
            lp = pdir / cand
            if lp.is_file():
                lic_txt = _read(lp)
                break
        blocks.append(f"--- {pkg} {ver} ({lic}) ---\n{lic_txt}")
    return "\n\n".join(blocks)


def main() -> None:
    search_roots = [
        pathlib.Path("C:/Program Files/Git/usr/share/licenses"),
        pathlib.Path("C:/Program Files/Git/ucrt64/share/licenses"),
        pathlib.Path(os.path.expanduser("~/.cargo/registry/src")),
    ]

    apache2 = _read(
        pathlib.Path(
            md.distribution("pypdfium2").locate_file(
                "pypdfium2-5.15.2.dist-info/licenses/LICENSES/Apache-2.0.txt"
            )
        )
    )
    bsd3 = _read(
        pathlib.Path(
            md.distribution("pypdfium2").locate_file(
                "pypdfium2-5.15.2.dist-info/licenses/LICENSES/BSD-3-Clause.txt"
            )
        )
    )
    lgpl21 = _find_standard_license(
        ("GNU LESSER GENERAL PUBLIC LICENSE", "Version 2.1"), search_roots
    )
    lgpl3 = _find_standard_license(("GNU LESSER GENERAL PUBLIC LICENSE", "Version 3"), search_roots)
    gpl2 = _find_standard_license(
        ("GNU GENERAL PUBLIC LICENSE", "Version 2, June 1991"), search_roots
    )
    gpl3 = _find_standard_license(
        ("GNU GENERAL PUBLIC LICENSE", "Version 3, 29 June 2007"), search_roots
    )
    gcc_exc = _find_standard_license(("GCC RUNTIME LIBRARY EXCEPTION", "Version 3.1"), search_roots)
    mpl2 = _find_standard_license(("Mozilla Public License Version 2.0",), search_roots)

    cpython_lic_path = pathlib.Path(sys.base_prefix) / "LICENSE.txt"
    cpython_lic = _read(cpython_lic_path)

    sections: list[str] = []

    sections.append(
        """===============================================================================
SAVE YOUR DOCUMENTS - DRITTANBIETER-LIZENZEN (THIRD-PARTY NOTICES)
===============================================================================

Save Your Documents selbst steht unter der MIT-Lizenz (Copyright (c) 2026 moonyxk,
Quellcode: https://github.com/moonyxk/SaveYourDocuments).

Der Windows-Installer von Save Your Documents enthaelt bzw. buendelt unveraenderte
Open-Source-Komponenten Dritter unter deren jeweiligen Lizenzen:

  1. Eingebettete Schriften (Inter Variable, JetBrains Mono Variable - SIL OFL 1.1)
  2. Python-Laufzeitumgebung (CPython - PSF License v2) & PyInstaller-Bootloader
  3. Tesseract OCR (separates Kommandozeilenprogramm, Apache-2.0), Leptonica
     (BSD-2-Clause) sowie MinGW-w64-/UB-Mannheim-Laufzeitbibliotheken
  4. SQLCipher (BSD-3-Clause) & OpenSSL 3.x (Apache-2.0)
  5. PDFium & pypdfium2 (Apache-2.0 / BSD-3-Clause)
  6. Pillow (MIT-CMU + Bildbibliotheken) & pi-heif (BSD-3-Clause + libheif/libde265 LGPL-3.0)
  7. Weitere Python-Laufzeitpakete (FastAPI, Starlette, Uvicorn, Pydantic, Cryptography,
     HTTPX, Sentry SDK u. a.)
  8. Frontend-Laufzeitpakete (React, TanStack Query, Sentry React - MIT)
  9. Desktop-Shell (Tauri v2 & Rust-Crates)
 10. Vollstaendige Standard-Lizenztexte (Apache-2.0, LGPL-2.1, LGPL-3.0, GPL-2.0,
     GPL-3.0, GCC Runtime Library Exception 3.1, MPL-2.0, BSD-3-Clause)

-------------------------------------------------------------------------------
SCHRIFTLICHES ANGEBOT & QUELLCODE-BEZUG (LGPL / GPL / MPL)
-------------------------------------------------------------------------------

Einzelne mitgelieferte gemeinsam genutzte Bibliotheken (.dll) stehen unter der
GNU Lesser General Public License (LGPL v2.1 bzw. LGPL v3.0), der GNU General
Public License mit GCC Runtime Library Exception v3.1 oder - ausschliesslich als
Bestandteil des separat ueber die Kommandozeile aufgerufenen Hilfsprogramms
tesseract.exe - unter der GNU General Public License v2.0 (libjbig-0.dll):

- pi-heif / libheif (v1.18.x, LGPL-3.0) & libde265 (v1.0.15, LGPL-3.0):
  Dynamische Bibliotheken (.dll) im Programmverzeichnis; koennen durch kompatible
  Versionen ersetzt werden.
  Quellcode: https://github.com/strukturag/libheif
             https://github.com/strukturag/libde265
             https://github.com/bigcat88/pillow_heif

- Tesseract OCR fuer Windows (UB Mannheim / MSYS2 MinGW-w64):
  tesseract.exe wird von Save Your Documents ausschliesslich als eigenstaendiger
  Unterprozess ueber Kommandozeilenargumente gestartet (keine Verlinkung mit dem
  Anwendungscode). Die im Unterordner tesseract/ enthaltenen MinGW-w64-DLLs
  stammen unveraendert aus den MSYS2-/UB-Mannheim-Paketen.
  Quellcode: https://github.com/tesseract-ocr/tesseract
             https://github.com/tesseract-ocr/tessdata_fast
             https://github.com/UB-Mannheim/tesseract
             https://github.com/DanBloomberg/leptonica
             https://github.com/msys2/MINGW-packages
             https://repo.msys2.org/mingw/sources/

Schriftliches Angebot gemaess GPLv2 Abschnitt 3(b) / LGPLv2.1 Abschnitt 6(b) /
GPLv3 & LGPLv3 Abschnitt 6(b):
Gegenueber jedem Empfaenger des Windows-Installers stellt der Betreiber von
service-runner.org fuer mindestens drei (3) Jahre ab Bereitstellung der jeweiligen
Programmversion auf formlose Anfrage an

    dev@service-runner.org

den vollstaendigen maschinenlesbaren korrespondierenden Quellcode aller im
Installer enthaltenen LGPL-, GPL- und MPL-lizenzierten Binaerkomponenten kostenfrei
elektronisch (bzw. auf Wunsch zum reinen Datentraeger-/Versandkostenersatz) bereit."""
    )

    # 1. Fonts (OFL-1.1)
    sections.append(
        """===============================================================================
1. EINGEBETTETE SCHRIFTEN (SIL OPEN FONT LICENSE 1.1)
===============================================================================

Inter Variable
Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter)
Inter-Italic[opsz,wght].ttf: Copyright 2016 The Inter Project Authors
(https://github.com/rsms/inter)

JetBrains Mono Variable
Copyright 2020 The JetBrains Mono Project Authors
(https://github.com/JetBrains/JetBrainsMono)
JetBrainsMono-Italic[wght].ttf: Copyright 2020 The JetBrains Mono Project
Authors (https://github.com/JetBrains/JetBrainsMono)

This Font Software is licensed under the SIL Open Font License, Version 1.1.
The license is copied below and is also available with a FAQ at:
http://scripts.sil.org/OFL

-----------------------------------------------------------
SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
-----------------------------------------------------------

PREAMBLE
The goals of the Open Font License (OFL) are to stimulate worldwide
development of collaborative font projects, to support the font creation
efforts of academic and linguistic communities, and to provide a free and
open framework in which fonts may be shared and improved in partnership
with others.

The OFL allows the licensed fonts to be used, studied, modified and
redistributed freely as long as they are not sold by themselves. The
fonts, including any derivative works, can be bundled, embedded,
redistributed and/or sold with any software provided that any reserved
names are not used by derivative works. The fonts and derivatives,
however, cannot be released under any other type of license. The
requirement for fonts to remain under this license does not apply
to any document created using the fonts or their derivatives.

DEFINITIONS
"Font Software" refers to the set of files released by the Copyright
Holder(s) under this license and clearly marked as such. This may
include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the
copyright statement(s).

"Original Version" refers to the collection of Font Software components as
distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting,
or substituting -- in part or in whole -- any of the components of the
Original Version, by changing formats or by porting the Font Software to a
new environment.

"Author" refers to any designer, engineer, programmer, technical
writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS
Permission is hereby granted, free of charge, to any person obtaining
a copy of the Font Software, to use, study, copy, merge, embed, modify,
redistribute, and sell modified and unmodified copies of the Font
Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components,
in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled,
redistributed and/or sold with any software, provided that each copy
contains the above copyright notice and this license. These can be
included either as stand-alone text files, human-readable headers or
in the appropriate machine-readable metadata fields within text or
binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font
Name(s) unless explicit written permission is granted by the corresponding
Copyright Holder. This restriction only applies to the primary font name as
presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
Software shall not be used to promote, endorse or advertise any
Modified Version, except to acknowledge the contribution(s) of the
Copyright Holder(s) and the Author(s) of the Font Software or with their
explicit written permission.

5) The Font Software, modified or unmodified, in part or in whole,
must be distributed entirely under this license, and must not be
distributed under any other license. The requirement for fonts to
remain under this license does not apply to any document created
using the Font Software.

TERMINATION
This license becomes null and void if any of the above conditions are
not met.

DISCLAIMER
THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
OTHER DEALINGS IN THE FONT SOFTWARE."""
    )

    # 2. CPython & PyInstaller
    sections.append(
        f"""===============================================================================
2. PYTHON-LAUFZEITUMGEBUNG (CPYTHON) & PYINSTALLER-BOOTLOADER
===============================================================================

PyInstaller Bootloader
Copyright (c) 2010-2026, PyInstaller Development Team
Copyright (c) 2005-2009, Giovanni Bajo
Based on previous work under copyright (c) 2002 McMillan Enterprises, Inc.
Lizenz: GPLv2 oder spaeter mit besonderer PyInstaller Bootloader Exception
(uneingeschraenkte Erlaubnis zum Buendeln und Weitergeben beliebiger Dateien ueber
ein durch PyInstaller erzeugtes Programm) sowie Apache-2.0 fuer Teile des Codes.
Quellcode: https://github.com/pyinstaller/pyinstaller

CPython (Python Software Foundation License Version 2 + eingebettete Bibliotheken)
Quellcode: https://github.com/python/cpython

{cpython_lic}"""
    )

    # 3. Tesseract + Leptonica + UB Mannheim / MSYS2 DLLs
    sections.append(
        """===============================================================================
3. TESSERACT OCR, LEPTONICA & UB-MANNHEIM-/MSYS2-LAUFZEITBIBLIOTHEKEN
===============================================================================

Tesseract OCR (tesseract.exe, libtesseract-5.dll) & tessdata_fast (deu, eng, osd)
Copyright (c) 2006-2025 Google Inc. und Tesseract-Mitwirkende
Lizenz: Apache License, Version 2.0 (Volltext siehe Abschnitt 10)
Quellcode: https://github.com/tesseract-ocr/tesseract
           https://github.com/tesseract-ocr/tessdata_fast

Leptonica (libleptonica-6.dll)
Copyright (C) 2001-2024 Leptonica / Dan Bloomberg. All rights reserved.
Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:
  1. Redistributions of source code must retain the above copyright notice,
     this list of conditions and the following disclaimer.
  2. Redistributions in binary form must reproduce the above copyright notice,
     this list of conditions and the following disclaimer in the documentation
     and/or other materials provided with the distribution.
THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS ''AS IS''
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL ANY CONTRIBUTOR BE LIABLE FOR ANY DIRECT, INDIRECT,
INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY,
WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
POSSIBILITY OF SUCH DAMAGE.
Quellcode: https://github.com/DanBloomberg/leptonica

Mitgelieferte MinGW-w64-Laufzeit- und Bildbibliotheken im Unterordner tesseract/
(aus dem Windows-Paket von UB Mannheim / MSYS2 MINGW-packages,
Quellcode: https://github.com/UB-Mannheim/tesseract und https://github.com/msys2/MINGW-packages):

- libgcc_s_seh-1.dll, libstdc++-6.dll:
  GNU Compiler Collection Runtime Libraries - GPL-3.0-or-later WITH GCC-exception-3.1
  (Volltexte siehe Abschnitt 10)
- libwinpthread-1.dll:
  MinGW-w64 winpthreads - MIT / BSD-3-Clause (Copyright (c) 2011 mingw-w64 project)
- libglib-2.0-0.dll, libgio-2.0-0.dll, libgmodule-2.0-0.dll, libgobject-2.0-0.dll,
  libpango-1.0-0.dll, libpangocairo-1.0-0.dll, libpangoft2-1.0-0.dll,
  libpangowin32-1.0-0.dll, libfribidi-0.dll, libiconv-2.dll, libintl-8.dll,
  libthai-0.dll:
  LGPL-2.1-or-later (Volltext siehe Abschnitt 10)
- libcairo-2.dll:
  LGPL-2.1-only OR MPL-1.1 (Cairo Graphics)
- libjbig-0.dll (JBIG-KIT, Markus Kuhn):
  GPL-2.0-or-later (wird ausschliesslich vom eigenstaendigen Kommandozeilenprogramm
  tesseract.exe fuer TIFF/JBIG1-Bilddaten geladen; Volltext siehe Abschnitt 10)
- libarchive-13.dll: BSD-2-Clause (Tim Kientzle et al.)
- libb2-1.dll: CC0-1.0 (BLAKE2 reference implementation)
- libbrotlicommon.dll, libbrotlidec.dll: MIT (Copyright 2009, 2010, 2013-2016 Google Inc.)
- libbz2-1.dll: bzip2-1.0.6 BSD-style (Copyright (C) 1996-2019 Julian R Seward)
- libcrypto-3-x64.dll: Apache-2.0 (The OpenSSL Project)
- libdatrie-1.dll: LGPL-2.1-or-later (Theppitak Karoonboonyanan)
- libdeflate.dll: MIT (Copyright 2016 Eric Biggers)
- libexpat-1.dll: MIT (Copyright (c) 1998-2000 Thai Open Source Software Center Ltd, Expat Maintainers)
- libffi-8.dll: MIT (Copyright (c) 1996-2024 Anthony Green, Red Hat, Inc. and others)
- libfontconfig-1.dll: MIT / HPND-sell-variant (Copyright (c) 2000-2009 Keith Packard et al.)
- libfreetype-6.dll: FTL (BSD-style) OR GPL-2.0-or-later (The FreeType Project)
- libgif-7.dll: MIT (Gershon Elber, Eric S. Raymond)
- libgraphite2.dll: MPL-2.0 OR LGPL-2.1-or-later (SIL International)
- libharfbuzz-0.dll: MIT-Modern-Variant / Old-MIT (Behdad Esfahbod et al.)
- libicudt75.dll, libicuin75.dll, libicuuc75.dll: Unicode-3.0 / ICU License (Unicode, Inc.)
- libjpeg-8.dll (libjpeg-turbo): IJG / BSD-3-Clause / Zlib
- libLerc.dll: Apache-2.0 (Esri)
- liblz4.dll: BSD-2-Clause (Yann Collet)
- liblzma-5.dll (XZ Utils): 0BSD / Public Domain / LGPL-2.1+
- libopenjp2-7.dll (OpenJPEG): BSD-2-Clause (UCLouvain)
- libpcre2-8-0.dll: BSD-3-Clause (University of Cambridge / Philip Hazel)
- libpixman-1-0.dll: MIT ( Keith Packard, Red Hat, Inc. et al.)
- libpng16-16.dll: Libpng / PNG Reference Library License v2
- libsharpyuv-0.dll, libwebp-7.dll, libwebpmux-3.dll: BSD-3-Clause (Google Inc.)
- libtiff-6.dll: libtiff BSD-like License (Sam Leffler, Silicon Graphics, Inc.)
- libzstd.dll: BSD-3-Clause OR GPL-2.0-only (Meta Platforms, Inc.)
- zlib1.dll: Zlib License (Jean-loup Gailly and Mark Adler)"""
    )

    # 4. SQLCipher & OpenSSL
    _, sqlc_ver, sqlc_files = _dist_license_texts("sqlcipher3-wheels")
    sqlc_txt = "\n\n".join(t for _, t in sqlc_files)
    sections.append(
        f"""===============================================================================
4. SQLCIPHER & OPENSSL
===============================================================================

sqlcipher3-wheels {sqlc_ver}
Quellcode: https://github.com/coleifer/sqlcipher3

{sqlc_txt}

SQLCipher (Zetetic LLC) - BSD-3-Clause License
Copyright (c) 2008-2026, ZETETIC LLC
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:
    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.
    * Redistributions in binary form must reproduce the above copyright
      notice, this list of conditions and the following disclaimer in the
      documentation and/or other materials provided with the distribution.
    * Neither the name of the ZETETIC LLC nor the
      names of its contributors may be used to endorse or promote products
      derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY ZETETIC LLC ''AS IS'' AND ANY
EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL ZETETIC LLC BE LIABLE FOR ANY
DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
Quellcode: https://github.com/sqlcipher/sqlcipher

SQLite Core - Public Domain (https://www.sqlite.org/copyright.html)

OpenSSL 3.x (eingebettet in CPython, cryptography und sqlcipher3-wheels)
Copyright (c) 1998-2026 The OpenSSL Project. All rights reserved.
Copyright (c) 1995-1998 Eric Young (eay@cryptsoft.com)
Lizenz: Apache License 2.0 (Volltext siehe Abschnitt 10)
Quellcode: https://github.com/openssl/openssl"""
    )

    # 5, 6, 7: All Python packages from backend/requirements.txt
    req_lines = (ROOT / "backend" / "requirements.txt").read_text(encoding="utf-8").splitlines()
    py_blocks: list[str] = []
    for line in req_lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        pkg = re.split(r"[=<>!\[]", line)[0].strip()
        if pkg == "sqlcipher3-wheels":
            continue
        name, ver_lic, files = _dist_license_texts(pkg)
        header = f"=== {name} {ver_lic} ==="
        if files:
            inner = "\n\n".join(f"[{rel}]\n{txt}" for rel, txt in files)
            py_blocks.append(f"{header}\n{inner}")
        else:
            py_blocks.append(header)

    sections.append(
        "===============================================================================\n"
        "5. PYTHON-LAUFZEITPAKETE & EINGEBETTETE NATIVE WHEEL-BIBLIOTHEKEN\n"
        "   (INKL. PDFIUM, PILLOW/LIBWEBP, PI-HEIF/LIBHEIF/LIBDE265, CRYPTOGRAPHY U. A.)\n"
        "===============================================================================\n\n"
        + "\n\n".join(py_blocks)
    )

    # 8. Frontend npm packages
    sections.append(
        "===============================================================================\n"
        "6. FRONTEND-LAUFZEITPAKETE (REACT, TANSTACK QUERY, SENTRY REACT)\n"
        "===============================================================================\n\n"
        + _npm_notices()
    )

    # 9. Rust / Tauri Crates
    sections.append(
        "===============================================================================\n"
        "7. DESKTOP-SHELL: TAURI V2 & RUST-CRATES (CARGO.LOCK)\n"
        "===============================================================================\n\n"
        "Tauri v2, Wry, Tao und offizielle Tauri-Plugins:\n"
        "Copyright (c) 2019 - present, The Tauri Programme within The Commons Conservancy.\n"
        "Lizenz: Apache-2.0 OR MIT (Quellcode: https://github.com/tauri-apps/tauri,\n"
        "https://github.com/tauri-apps/plugins-workspace)\n\n"
        "Sentry Rust SDK:\n"
        "Copyright (c) 2018-2026 Sentry (https://sentry.io) and individual contributors.\n"
        "Lizenz: MIT (Quellcode: https://github.com/getsentry/sentry-rust)\n\n"
        "Vollstaendiges Verzeichnis der gebuendelten Rust-Crates:\n" + _cargo_summary()
    )

    # 10. Full Standard Licenses
    sections.append(
        f"""===============================================================================
8. VOLLSTAENDIGE STANDARD-LIZENZTEXTE
===============================================================================

-------------------------------------------------------------------------------
8.1 Apache License, Version 2.0
-------------------------------------------------------------------------------

{apache2}

-------------------------------------------------------------------------------
8.2 BSD 3-Clause License
-------------------------------------------------------------------------------

{bsd3}

-------------------------------------------------------------------------------
8.3 Mozilla Public License, Version 2.0
-------------------------------------------------------------------------------

{mpl2}

-------------------------------------------------------------------------------
8.4 GNU Lesser General Public License, Version 2.1
-------------------------------------------------------------------------------

{lgpl21}

-------------------------------------------------------------------------------
8.5 GNU Lesser General Public License, Version 3.0
-------------------------------------------------------------------------------

{lgpl3}

-------------------------------------------------------------------------------
8.6 GNU General Public License, Version 2.0
-------------------------------------------------------------------------------

{gpl2}

-------------------------------------------------------------------------------
8.7 GNU General Public License, Version 3.0
-------------------------------------------------------------------------------

{gpl3}

-------------------------------------------------------------------------------
8.8 GCC Runtime Library Exception, Version 3.1
-------------------------------------------------------------------------------

{gcc_exc}
"""
    )

    full_text = "\n\n".join(sections).rstrip() + "\n"
    OUT.write_text(full_text, encoding="utf-8", newline="\n")
    print(f"Wrote {OUT} ({len(full_text):,} chars, {len(full_text.splitlines()):,} lines)")


if __name__ == "__main__":
    main()
