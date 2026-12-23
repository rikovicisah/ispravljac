#!/usr/bin/env python3
"""Zamijeni bosanska slova s dijakriticima u tekstualnom fajlu."""

import argparse
import codecs
import os
import re
import shutil
import stat
import tempfile
import unicodedata
from pathlib import Path


ZAMJENE = {
    "Č": "C", "č": "c", "Ć": "C", "ć": "c", "Đ": "D", "đ": "d",
    "Š": "S", "š": "s", "Ž": "Z", "ž": "z",
    "Ǆ": "DZ", "ǅ": "Dz", "ǆ": "dz",
    "Ǉ": "LJ", "ǈ": "Lj", "ǉ": "lj",
    "Ǌ": "NJ", "ǋ": "Nj", "ǌ": "nj",
}

# Unicode dozvoljava i zapis običnog slova i oznake u dva znaka.
for slovo, zamjena in tuple(ZAMJENE.items()):
    ZAMJENE[unicodedata.normalize("NFD", slovo)] = zamjena

UZORAK = re.compile("|".join(map(re.escape, ZAMJENE)))
BOM_KODIRANJA = (
    (codecs.BOM_UTF32_LE, "utf-32-le"),
    (codecs.BOM_UTF32_BE, "utf-32-be"),
    (codecs.BOM_UTF8, "utf-8"),
    (codecs.BOM_UTF16_LE, "utf-16-le"),
    (codecs.BOM_UTF16_BE, "utf-16-be"),
)
BINARNI_POTPISI = (
    b"%PDF-", b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08",
    b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", b"\x89PNG\r\n\x1a\n",
    b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"\x1f\x8b",
)


def procitaj_tekst(podaci, zadano_kodiranje):
    """Vrati tekst, kodiranje i početni BOM za ponovno spremanje."""
    if podaci.startswith(BINARNI_POTPISI):
        raise ValueError("Ovaj fajl je binarnog formata. Potreban je tekstualni fajl.")

    if zadano_kodiranje:
        return podaci.decode(zadano_kodiranje), zadano_kodiranje, b""

    for bom, kodiranje in BOM_KODIRANJA:
        if podaci.startswith(bom):
            return podaci[len(bom):].decode(kodiranje), kodiranje, bom

    try:
        return podaci.decode("utf-8"), "utf-8", b""
    except UnicodeDecodeError:
        return podaci.decode("cp1250"), "cp1250", b""


def sacuvaj_kopiju(putanja, original):
    osnovno_ime = putanja.name + ".bak"
    broj = 0
    while True:
        nastavak = f".{broj}" if broj else ""
        kopija = putanja.with_name(osnovno_ime + nastavak)
        try:
            izlaz = kopija.open("xb")
        except FileExistsError:
            broj += 1
            continue
        try:
            with izlaz:
                izlaz.write(original)
        except OSError:
            kopija.unlink(missing_ok=True)
            raise
        return kopija


def ispravi_fajl(putanja, kodiranje):
    putanja = putanja.expanduser().resolve(strict=True)
    svojstva = putanja.stat()
    if not stat.S_ISREG(svojstva.st_mode):
        raise ValueError("Putanja mora voditi do običnog fajla.")

    original = putanja.read_bytes()
    sadrzaj, kodiranje, bom = procitaj_tekst(original, kodiranje)
    if any(unicodedata.category(znak) == "Cc" and znak not in "\t\r\n\f" for znak in sadrzaj):
        raise ValueError("Fajl nije prepoznat kao tekst. Za starije fajlove provjeri --encoding.")

    ispravljen, broj_zamjena = UZORAK.subn(lambda zapis: ZAMJENE[zapis[0]], sadrzaj)
    if not broj_zamjena:
        return 0, None

    novi_podaci = bom + ispravljen.encode(kodiranje)
    privremeni = None
    try:
        with tempfile.NamedTemporaryFile(dir=putanja.parent, delete=False) as izlaz:
            privremeni = Path(izlaz.name)
            izlaz.write(novi_podaci)
        shutil.copymode(putanja, privremeni)
        if putanja.read_bytes() != original:
            raise ValueError("Fajl je promijenjen tokom obrade. Pokreni komandu ponovo.")

        kopija = sacuvaj_kopiju(putanja, original)
        os.replace(privremeni, putanja)
    finally:
        if privremeni is not None:
            privremeni.unlink(missing_ok=True)

    return broj_zamjena, kopija


def main():
    parser = argparse.ArgumentParser(description="Zamijeni bosanska slova u tekstualnom fajlu.")
    komande = parser.add_subparsers(dest="komanda", required=True)
    ispravi = komande.add_parser("ispravi", help="Prepravi fajl i sačuvaj original kao .bak.")
    ispravi.add_argument("putanja", type=Path, help="Putanja do fajla. Koristi navodnike za razmake.")
    ispravi.add_argument("--encoding", help="Ručno zadaj kodiranje teksta, npr. cp1250.")
    argumenti = parser.parse_args()

    try:
        broj_zamjena, kopija = ispravi_fajl(argumenti.putanja, argumenti.encoding)
    except UnicodeError:
        parser.exit(1, "Greška: Kodiranje teksta nije prepoznato. Probaj opciju --encoding.\n")
    except (OSError, ValueError, LookupError) as greska:
        parser.exit(1, f"Greška: {greska}\n")

    if kopija:
        print(f"Zamijenjeno znakova: {broj_zamjena}\nSigurnosna kopija: {kopija}")
    else:
        print("Nema znakova za zamjenu. Fajl je ostao isti.")


if __name__ == "__main__":
    main()
