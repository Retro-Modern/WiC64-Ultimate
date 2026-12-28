#!/usr/bin/env python3
"""Baut die 6502-Teile der Firmware mit asm816.py: die SID-Player-Module
(sidcrt, muscrt, musplayer) und die .tas-Dateien unter software/6502.

    sidbau.py quelle.asm -o ziel.bin [-D NAME=WERT ...]

Die Quellen sind in 64tass-Schreibweise und bleiben unveraendert. Dieses
Werkzeug setzt sie in eine einzige Quelle in der Schreibweise von asm816
um und uebersetzt sie. Es kennt genau das, was diese Quellen benutzen;
alles andere ist ein Fehler, keine stille Annahme.

  * .binclude mit Label ist ein eigener Namensraum: clock.digit in
    extraPlayer wird extraplayer__clock__digit. Gesucht wird von innen
    nach aussen, Gross-/Kleinschreibung zaehlt nicht (wie bei 64tass).
  * Konstanten (NAME = Wert) stehen gesammelt am Anfang, damit asm816
    schon beim ersten Zugriff weiss, ob sie in der Zeropage liegen.
  * Listen (NAME = [a, b]) werden dort eingesetzt, wo .null sie nennt.
  * .section data sammelt, .dsection data gibt aus.
  * .if auf einen Schalter wird hier entschieden, .text/.enc hier in Bytes
    gewandelt. .if auf Adressen geht nur mit .error darin (wird .errorif).
"""
import argparse
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asm816  # noqa: E402

MNEM = set("""adc and asl bcc bcs beq bit bmi bne bpl brk bvc bvs clc cld cli clv cmp cpx cpy
dec dex dey eor inc inx iny jmp jsr lda ldx ldy lsr nop ora pha php pla plp rol ror rti rts sbc
sec sed sei sta stx sty tax tay tsx txa txs tya""".split())
TEIL = re.compile(r"""'[^']*'|"[^"]*"|""" r"\$[0-9A-Fa-f]+|%[01]+|\d+|[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*|\S|\s+")


class Fehler(Exception):
    pass


def ohne_kommentar(z):
    text = None
    for i, c in enumerate(z):
        if c in "'\"" and text in (None, c):
            text = None if text else c
        elif c == ";" and not text:
            return z[:i].rstrip()
    return z.rstrip()


def teilen(arg):
    """An Kommas trennen, die nicht in Text oder Klammern stehen."""
    aus, tief, text, akt = [], 0, None, ""
    for c in arg:
        if c in "'\"" and text in (None, c):
            text = None if text else c
        if not text:
            tief += (c in "([") - (c in ")]")
            if c == "," and tief == 0:
                aus.append(akt.strip())
                akt = ""
                continue
        akt += c
    if akt.strip():
        aus.append(akt.strip())
    return aus


def zeichen(c, enc):
    n = ord(c)
    if n > 0x7e or n < 0x20:
        raise Fehler("Zeichen %r" % c)
    if enc == "none" or n <= 0x3f:
        return n
    if n <= 0x5d and n != 0x5c:     # wie 64tass ohne -a: A-Z wird 1-26
        return n - 0x40
    if 0x61 <= n <= 0x7a:           # a-z wird $41-$5a (gegen 64tass geprueft)
        return n - 0x20
    raise Fehler("Zeichen %r hat keinen Bildschirmcode" % c)


class Umsetzer:
    def __init__(self, schalter):
        self.schalter = {k.lower(): v for k, v in schalter.items()}
        self.namen = {}             # voller Name -> "marke" | "konst" | "liste"
        self.listen = {}            # voller Name -> [(ausdruck, bereich)]
        self.konst = []             # (name, ausdruck, bereich, enc)
        self.zeilen = []            # (bereich, label, art, wert, enc, ort)
        self.abschnitt = {}
        self.ziel = self.zeilen
        self.enc = "none"

    # --- Lesen --------------------------------------------------------
    def merken(self, bereich, name, art, ort):
        voll = bereich + (name.lower(),)
        if voll in self.namen:
            raise Fehler("%s: %s doppelt" % (ort, ".".join(voll)))
        self.namen[voll] = art
        return voll

    def bedingung(self, arg, ort):
        m = re.fullmatch(r"(\w+)(?:\s*==\s*(\d+))?", arg.strip())
        if not m or m.group(1).lower() not in self.schalter:
            raise Fehler("%s: .if %s" % (ort, arg))
        w = self.schalter[m.group(1).lower()]
        return w == int(m.group(2)) if m.group(2) else bool(w)

    def lesen(self, pfad, bereich=()):
        with open(pfad, encoding="utf-8") as f:
            roh = f.read().split("\n")
        wenn, i = [], 0
        while i < len(roh):
            ort = "%s:%d" % (os.path.basename(pfad), i + 1)
            z = ohne_kommentar(roh[i])
            i += 1
            if not z.strip():
                continue
            m = re.match(r"^(\.\w+)\s*(.*)$", z.strip())
            d = m.group(1).lower() if m else None
            if d == ".if" and all(wenn) and ohne_kommentar(roh[i]).strip().startswith(".error"):
                if ohne_kommentar(roh[i + 1]).strip() != ".fi":
                    raise Fehler("%s: .error braucht .fi" % ort)
                self.dazu(bereich, None, ".cerror", m.group(2), ort)
                i += 2
                continue
            if d == ".if":
                wenn.append(all(wenn) and self.bedingung(m.group(2), ort))
                continue
            if d == ".else":
                wenn[-1] = all(wenn[:-1]) and not wenn[-1]
                continue
            if d == ".fi":
                wenn.pop()
                continue
            if not all(wenn):
                continue

            label, rest = "", z.strip()
            m = re.match(r"^\s+(\w+\s*=.*)$", z)
            if m:                               # eingerueckte Konstante
                z = m.group(1)
            if z.strip() in ("+", "-"):         # darf auch eingerueckt stehen
                label, rest = z.strip(), ""
            elif not z[0].isspace() and z[0] not in ".*":
                m = re.match(r"^(\+|-|\w+)(?::?\s+(.*)|:|(=.*))?$", z)
                if not m:
                    raise Fehler("%s: Label? %r" % (ort, z))
                label, rest = m.group(1), (m.group(2) or m.group(3) or "").strip()

            if rest.startswith("="):
                wert = rest[1:].strip()
                if wert.startswith("["):
                    while "]" not in wert:
                        wert += " " + ohne_kommentar(roh[i]).strip()
                        i += 1
                    voll = self.merken(bereich, label, "liste", ort)
                    innen = wert[1:wert.index("]")]
                    self.listen[voll] = [(a, bereich) for a in teilen(innen)]
                elif not self.fest(wert, bereich):  # haengt an einer Adresse
                    voll = self.merken(bereich, label, "marke", ort)
                    self.dazu(bereich, None, "=", (voll, wert), ort)
                else:
                    voll = self.merken(bereich, label, "konst", ort)
                    self.konst.append((voll, wert, bereich, self.enc))
                    if re.fullmatch(r"\d+", wert):
                        self.schalter.setdefault(label.lower(), int(wert))
                continue

            marke = None
            if label in ("+", "-"):
                marke = label
            elif label:
                marke = self.merken(bereich, label, "marke", ort)

            m = re.match(r"^(\.?\w+)\s*(.*)$", rest)
            wort, arg = (m.group(1).lower(), m.group(2).strip()) if m else ("", "")
            if wort == ".proc":
                # Wie 64tass: ein Block, den niemand nennt, faellt weg.
                ende = i
                while ohne_kommentar(roh[ende]).strip() != ".pend":
                    ende += 1
                rest_der_datei = roh[:i - 1] + roh[ende:]
                if not any(re.search(r"\b%s\b" % label, ohne_kommentar(x), re.I)
                           for x in rest_der_datei):
                    del self.namen[marke]
                    i = ende + 1
                    continue
                self.dazu(bereich, marke, "", "", ort)
                bereich = marke
                continue
            if wort == ".pend":
                bereich = bereich[:-1]
                continue
            if wort in (".include", ".binclude"):
                if marke:
                    self.dazu(bereich, marke, "", "", ort)
                innen = bereich
                if wort == ".binclude":
                    if not label:
                        raise Fehler("%s: .binclude ohne Label" % ort)
                    innen = marke
                self.lesen(os.path.join(os.path.dirname(pfad), arg.strip("'")), innen)
            elif wort == ".enc":
                self.enc = arg.strip("'\"")
                if self.enc not in ("none", "screen"):
                    raise Fehler("%s: .enc %s" % (ort, arg))
            elif wort == ".section":
                self.ziel = self.abschnitt.setdefault(arg, [])
            elif wort == ".send":
                self.ziel = self.zeilen
            elif wort == ".dsection":
                self.zeilen.extend(self.abschnitt.pop(arg))
            elif wort == ".rept":
                n = 1
                for t in arg.split("*"):
                    n *= int(t)
                block = []
                while ohne_kommentar(roh[i]).strip().lower() != ".next":
                    block.append(ohne_kommentar(roh[i]).strip())
                    i += 1
                i += 1
                if block != [".byte 0"]:
                    raise Fehler("%s: .rept %r" % (ort, block))
                self.dazu(bereich, marke, ".fill", "%d, 0" % n, ort)
            else:
                self.dazu(bereich, marke, wort if wort else rest, arg, ort)
        if wenn:
            raise Fehler("%s: .if ohne .fi" % pfad)

    def fest(self, wert, bereich):
        """Nur Zahlen und schon bekannte Konstanten?"""
        for m in TEIL.finditer(wert):
            t = m.group()
            if re.match(r"[A-Za-z_]", t) and not any(
                    self.namen.get(bereich[:n] + tuple(t.lower().split("."))) == "konst"
                    for n in range(len(bereich) + 1)):
                return False
        return not re.search(r"(^|[-+(])\s*\*", wert)

    def dazu(self, bereich, marke, wort, arg, ort):
        self.ziel.append((bereich, marke, wort, arg, self.enc, ort))

    # --- Schreiben ----------------------------------------------------
    def suchen(self, name, bereich, ort):
        teile = tuple(name.lower().split("."))
        for n in range(len(bereich), -1, -1):
            if bereich[:n] + teile[:1] in self.namen:
                voll = bereich[:n] + teile
                if voll in self.namen:
                    return voll
                break
        raise Fehler("%s: %s unbekannt" % (ort, name))

    def ausdruck(self, t, bereich, enc, ort):
        # adc #+'A' - ...: bei 64tass darf der Wert negativ sein
        t = re.sub(r"^#\s*\+(.*)$", r"#(\1) & $ff", t)
        zwang = re.match(r"^@w\s+", t)
        vorn = ""
        if zwang:
            vorn, t = "@w ", t[zwang.end():]
        aus = ""
        for m in TEIL.finditer(t):
            s = m.group()
            if s[0] in "'\"" and len(s) > 1:
                if len(s) != 3:
                    raise Fehler("%s: %s" % (ort, s))
                aus += str(zeichen(s[1], enc))
            elif re.match(r"[A-Za-z_]", s) and s.lower() not in ("x", "y"):
                aus += "__".join(self.suchen(s, bereich, ort))
            elif s in "xyXY":
                aus += s.lower()
            else:
                aus += s
        return vorn + aus

    def werte(self, arg, bereich, enc, ort):
        aus = []
        for a in teilen(arg):
            if re.fullmatch(r"[A-Za-z_][\w.]*", a):
                voll = self.suchen(a, bereich, ort)
                if voll in self.listen:
                    aus += [self.ausdruck(x, b, enc, ort) for x, b in self.listen[voll]]
                    continue
            if re.fullmatch(r"""'[^']*'|"[^"]*\"""", a):
                aus += [str(zeichen(c, enc)) for c in a[1:-1]]
            else:
                aus.append("0" if a == "?" else self.ausdruck(a, bereich, enc, ort))
        return ", ".join(aus)

    def text(self):
        aus = [".const %s = %s" % ("__".join(n), self.ausdruck(w, b, e, "Konstante"))
               for n, w, b, e in self.konst]
        anfang, tief, seiten = False, 0, []
        for bereich, marke, wort, arg, enc, ort in self.zeilen:
            if not anfang and not wort.startswith("*"):
                aus.append(".pc = $0000")
            anfang = True
            if marke:
                aus.append("!%s:" % {"+": "p", "-": "m"}[marke] if marke in ("+", "-")
                           else "__".join(marke) + ":")
            if not wort:
                continue
            if wort == "=":
                aus.append(".const %s = %s" % ("__".join(arg[0]),
                                               self.ausdruck(arg[1], bereich, enc, ort)))
                continue
            if wort.startswith("*"):
                aus.append(".pc = " + wort.split("=")[1].strip())
            elif wort == ".logical":
                aus.append(".pseudopc %s {" % self.ausdruck(arg, bereich, enc, ort))
                tief += 1
            elif wort == ".here":
                aus.append("}")
                tief -= 1
            elif wort == ".page":
                seiten.append("seite%d" % len(aus))
                aus.append(seiten[-1] + ":")
            elif wort == ".endp":
                a = seiten.pop()
                aus.append("%s_ende:" % a)
                aus.append('.errorif (>%s) != (>(%s_ende - 1)), "%s: Seitengrenze"'
                           % (a, a, ort))
            elif wort in (".byte", ".text", ".null"):
                w = self.werte(arg, bereich, enc, ort)
                aus.append(".byte " + w + (", 0" if wort == ".null" else ""))
            elif wort == ".cerror":
                aus.append('.errorif %s, "%s"' % (self.ausdruck(arg, bereich, enc, ort), ort))
            elif wort == ".align":
                grenze, fuell = teilen(arg)
                aus.append(".fill mod(%s - mod(*, %s), %s), %s" % (grenze, grenze, grenze, fuell))
            elif wort in (".word", ".fill"):
                aus.append("%s %s" % (wort, self.ausdruck(arg, bereich, enc, ort)))
            elif wort in MNEM:
                if re.fullmatch(r"\++", arg):
                    arg = "!p" + arg
                elif re.fullmatch(r"-+", arg):
                    arg = "!m" + arg
                elif arg.lower() == "a" and wort in ("asl", "lsr", "rol", "ror"):
                    arg = ""
                elif arg:
                    arg = self.ausdruck(arg, bereich, enc, ort)
                aus.append(("    %s %s" % (wort, arg)).rstrip() + "    // " + ort)
            else:
                raise Fehler("%s: %s %s kenne ich nicht" % (ort, wort, arg))
        if tief or seiten or self.abschnitt:
            raise Fehler("offener Block: .logical, .page oder .section")
        return "\n".join(aus) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("quelle")
    p.add_argument("-o", dest="ziel", required=True)
    p.add_argument("-D", dest="schalter", action="append", default=[])
    p.add_argument("--quelltext", help="die umgesetzte Quelle hierhin schreiben")
    a = p.parse_args()
    schalter = {}
    for s in a.schalter:
        name, _, wert = s.partition("=")
        schalter[name] = int(wert or "1")
    try:
        u = Umsetzer(schalter)
        u.lesen(a.quelle)
        text = u.text()
        if a.quelltext:
            with open(a.quelltext, "w", encoding="utf-8") as f:
                f.write(text)
        # Fertig bauen und dann umbenennen: make startet dieses Werkzeug
        # mehrmals zugleich, halbe Dateien darf dabei niemand sehen.
        with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(a.ziel))) as d:
            quelle, bau = os.path.join(d, "sid.asm"), os.path.join(d, "sid.bin")
            with open(quelle, "w", encoding="utf-8") as f:
                f.write(text)
            asm816.assemblieren(quelle, bau, sym=False, roh=True)
            groesse = os.path.getsize(bau)
            os.replace(bau, a.ziel)
    except (Fehler, asm816.AsmFehler) as e:
        raise SystemExit("Fehler: %s" % e)
    print("%s: %d Bytes" % (a.ziel, groesse))


if __name__ == "__main__":
    main()
