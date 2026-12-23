# Ispravljac

Python alat za uklanjanje dijakritičkih znakova iz titlova i drugih tekstualnih fajlova. Čuva velika i mala slova, pa `Č Ć Đ Š Ž` postaju `C C D S Z`, a `č ć đ š ž` postaju `c c d s z`.

Primjer: `Đorđe čita, a Željko šeće.` → `Dorde cita, a Zeljko sece.`

## Pokretanje

Potreban je Python 3.8 ili noviji. Dodatni paketi nisu potrebni.

Na Windowsu otvori terminal u folderu gdje se nalazi skripta i pokreni:

```powershell
py ispravljac.py ispravi "C:\Moji fajlovi\Moj titl.srt"
```

Ako putanja sadrži razmake, stavi je u navodnike.

## Podržani fajlovi

Alat radi s običnim tekstualnim fajlovima kao što su `.srt`, `.vtt`, `.txt`, `.csv` i `.md`. Vremenske oznake u titlovima ostaju iste.

Skripta prepravi sadržaj fajla i sačuva original pored njega s nastavkom `.bak`. U ovom primjeru kopija se zove `Moj titl.srt.bak`.

## Licenca i navođenje autora

Copyright © 2026 Isah Riković.

Kod možeš koristiti, kopirati, mijenjati i dijeliti pod uslovom da uz svaku kopiju koda ili njegovog značajnog dijela zadržiš ovu obavijest i referencu ispod. Isti uslov važi za originalne i izmijenjene verzije.

**Autor originalnog projekta:** Isah Riković, [Ispravljac na GitHubu](https://github.com/rikovicisah/ispravljac).
