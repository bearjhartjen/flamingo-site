#!/usr/bin/env python3
"""
Encrypt the private receipt PDFs for the Flank's locked receipts.

    python3 scripts/encrypt_receipts.py            # encrypt (default)
    python3 scripts/encrypt_receipts.py --check    # roundtrip-verify, write nothing

The plaintext receipt PDFs for private transactions live OUTSIDE the
repository, in ~/.config/flamingo-site/receipts/ (next to the notes
passphrase keyfile), named like the public ones: receipt-tx-<n>-<vendor>.pdf.
This script reads each one, encrypts it with the same passphrase that locks
the private notes (AES-256-CBC, deterministic IV so repeated runs are
no-ops), and writes assets/uploads/<name>.fcenc into the repo. The IV is the
first 16 bytes of that file; scripts/build_flank.py reads it and hands it to
the page, which decrypts the PDF in the browser after the password unlock.
A receipt for a public transaction is refused: those belong in the repo as
plain PDFs, attached like every other receipt.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flank_crypto as fc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path.home() / ".config" / "flamingo-site" / "receipts"
UPLOADS = ROOT / "assets" / "uploads"
DESKTOP = Path.home() / "Desktop" / "The Flank.md"

NAME_RE = re.compile(r"^receipt-tx-(\d+)-[a-z0-9]+\.pdf$")


def private_txs(ledger: Path) -> set:
    """Transaction numbers the ledger marks private (missing flag fails closed)."""
    out = set()
    for num, fields in fc.parse_ledger(ledger.read_text(encoding="utf-8")):
        flag = fc.private_flag(fields.get("private"))
        if flag is None or flag:
            out.add(num)
    return out


def source_files():
    if not SOURCE.is_dir():
        raise SystemExit(f"receipt source directory not found: {SOURCE}")
    files = []
    for p in sorted(SOURCE.glob("receipt-tx-*.pdf")):
        m = NAME_RE.match(p.name)
        if not m:
            raise SystemExit(f"unexpected receipt filename: {p.name}")
        files.append((int(m.group(1)), p))
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Encrypt the private receipt PDFs into assets/uploads/*.fcenc."
    )
    ap.add_argument("--keyfile", type=Path, default=fc.KEYFILE,
                    help="passphrase keyfile (default: %(default)s)")
    ap.add_argument("--check", action="store_true",
                    help="verify the encrypted copies decrypt back; write nothing")
    args = ap.parse_args(argv)

    sources = source_files()
    priv = private_txs(DESKTOP)

    # A private receipt's plaintext must never sit in the repo uploads.
    leaks = [p.name for _, p in sources if (UPLOADS / p.name).is_file()]
    if leaks:
        raise SystemExit(
            "plaintext private receipt(s) found in assets/uploads: " + ", ".join(leaks)
            + "\nmove them to " + str(SOURCE) + " first; the repo holds ciphertext only"
        )

    key = fc.derive_key(fc.load_passphrase(args.keyfile))
    ok = True
    written = 0
    for num, path in sources:
        if num not in priv:
            raise SystemExit(
                f"{path.name}: transaction {num} is not private in the ledger; "
                "public receipts belong in assets/uploads as plain PDFs"
            )
        data = path.read_bytes()
        blob = fc.encrypt_receipt(key, num, data)
        dest = UPLOADS / (path.name + ".fcenc")
        if args.check:
            if not dest.is_file():
                print(f"FAIL  {dest.name}: missing")
                ok = False
                continue
            if dest.read_bytes() != blob:
                print(f"FAIL  {dest.name}: not the encryption of {path.name}")
                ok = False
                continue
            if fc.decrypt_receipt(key, dest.read_bytes()) != data:
                print(f"FAIL  {dest.name}: does not decrypt back to {path.name}")
                ok = False
                continue
            print(f"PASS  {dest.name}: decrypts back to {path.name}")
        elif dest.is_file() and dest.read_bytes() == blob:
            print(f"up to date: {dest.name}")
        else:
            dest.write_bytes(blob)
            print(f"wrote {dest.name}")
            written += 1

    if args.check:
        if not ok:
            raise SystemExit("check FAILED")
        print("check passed: every locked receipt decrypts back to its private source")
    else:
        print(f"encrypted {written} receipt(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
