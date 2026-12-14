"""Verschluesselung fuer noch nicht bestaetigte Dateien im Eingang (Upload & LocalSend).

Dateien unter ``%APPDATA%\\SaveYourDocuments\\eingang\\`` werden mit einem vom geoeffneten
Archiv (``archiv.syd``) abgeleiteten Schluessel per AES-256-GCM in authentifizierten
Bloecken abgelegt. Bei gesperrtem oder geschlossenem Archiv liegt der Schluessel nicht
im Speicher vor und die Quarantaenedateien sind unlesbar.
"""

from __future__ import annotations

import os
import secrets
import struct
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

MAGIC = b"SYDQ\x01"
SALT_LEN = 16
HEADER_LEN = len(MAGIC) + SALT_LEN
FRAME_HEADER = struct.Struct(">IB")
AAD_STRUCT = struct.Struct(">IB")
CHUNK_SIZE = 256 * 1024
TAG_LEN = 16

_MASTER_INFO = b"SaveYourDocuments.quarantine.v1"
_FILE_INFO = b"SaveYourDocuments.quarantine.file.v1"


class QuarantineError(Exception):
    """Quarantaenedatei fehlt, ist beschaedigt oder passt nicht zum Archivschluessel."""


def derive_key(ikm: bytes) -> bytes:
    if len(ikm) != 32:
        raise ValueError("Quarantaene-IKM muss 32 Byte lang sein.")
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=_MASTER_INFO,
    ).derive(ikm)


def _derive_file_key(master_key: bytes, salt: bytes) -> bytes:
    if len(master_key) != 32:
        raise ValueError("Quarantaene-Schluessel muss 32 Byte lang sein.")
    return HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=_FILE_INFO,
    ).derive(master_key)


def _nonce(counter: int) -> bytes:
    return b"\x00" * 8 + struct.pack(">I", counter)


def _aad(counter: int, is_final: bool) -> bytes:
    return MAGIC + AAD_STRUCT.pack(counter, 1 if is_final else 0)


def is_encrypted_file(path: Path) -> bool:
    try:
        with Path(path).open("rb") as fh:
            return fh.read(len(MAGIC)) == MAGIC
    except OSError:
        return False


class Writer:
    """Streamender AES-256-GCM-Schreiber fuer Quarantaenedateien ohne Klartext-Zwischenablage."""

    def __init__(self, path: Path, key: bytes):
        self.path = Path(path)
        salt = secrets.token_bytes(SALT_LEN)
        self._aesgcm = AESGCM(_derive_file_key(key, salt))
        self._fh = self.path.open("wb")
        try:
            self._fh.write(MAGIC + salt)
        except BaseException:
            self._fh.close()
            raise
        self._buf = bytearray()
        self._counter = 0
        self._closed = False

    def __enter__(self) -> Writer:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        if exc_type is None:
            self.close()
        else:
            self.abort()

    def write(self, data: bytes | memoryview) -> None:
        if self._closed:
            raise ValueError("Writer ist bereits geschlossen.")
        if not data:
            return
        self._buf.extend(data)
        while len(self._buf) > CHUNK_SIZE:
            chunk = bytes(self._buf[:CHUNK_SIZE])
            del self._buf[:CHUNK_SIZE]
            self._write_frame(chunk, is_final=False)

    def _write_frame(self, plaintext: bytes, *, is_final: bool) -> None:
        ct = self._aesgcm.encrypt(
            _nonce(self._counter),
            plaintext,
            _aad(self._counter, is_final),
        )
        self._fh.write(FRAME_HEADER.pack(len(ct), 1 if is_final else 0))
        self._fh.write(ct)
        self._counter += 1

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            self._write_frame(bytes(self._buf), is_final=True)
            self._buf.clear()
            self._fh.flush()
        finally:
            self._fh.close()

    def abort(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._buf.clear()
        self._fh.close()


def write_bytes(path: Path, data: bytes, key: bytes) -> None:
    target = Path(path)
    tmp = target.with_name(f".{target.name}.{secrets.token_hex(4)}.tmp")
    try:
        with Writer(tmp, key) as writer:
            writer.write(data)
        os.replace(tmp, target)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def read_bytes(path: Path, key: bytes) -> bytes:
    target = Path(path)
    try:
        fh = target.open("rb")
    except OSError as exc:
        raise QuarantineError("Quarantänedatei konnte nicht geöffnet werden.") from exc
    with fh:
        header = fh.read(HEADER_LEN)
        if len(header) != HEADER_LEN or header[: len(MAGIC)] != MAGIC:
            raise QuarantineError("Quarantänedatei hat kein gültiges Format.")
        salt = header[len(MAGIC) :]
        aesgcm = AESGCM(_derive_file_key(key, salt))
        out = bytearray()
        counter = 0
        while True:
            raw_hdr = fh.read(FRAME_HEADER.size)
            if len(raw_hdr) != FRAME_HEADER.size:
                raise QuarantineError("Quarantänedatei ist unvollständig.")
            ct_len, final_flag = FRAME_HEADER.unpack(raw_hdr)
            if final_flag not in (0, 1) or ct_len < TAG_LEN or ct_len > CHUNK_SIZE + TAG_LEN:
                raise QuarantineError("Quarantänedatei ist beschädigt.")
            ct = fh.read(ct_len)
            if len(ct) != ct_len:
                raise QuarantineError("Quarantänedatei ist abgeschnitten.")
            try:
                pt = aesgcm.decrypt(_nonce(counter), ct, _aad(counter, bool(final_flag)))
            except InvalidTag as exc:
                raise QuarantineError("Quarantänedatei konnte nicht entschlüsselt werden.") from exc
            out.extend(pt)
            counter += 1
            if final_flag == 1:
                if fh.read(1):
                    raise QuarantineError("Quarantänedatei enthält unerwartete Zusatzdaten.")
                return bytes(out)
