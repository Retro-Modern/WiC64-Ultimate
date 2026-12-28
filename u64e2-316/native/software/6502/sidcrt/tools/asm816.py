#!/usr/bin/env python3
# FABULA 6502-Assembler
# Copyright (c) 2026 retro-modern.net
#
# Diese Software wird ohne jede ausdrueckliche oder implizierte Garantie
# bereitgestellt. In keinem Fall haften die Autoren fuer Schaeden, die
# aus der Benutzung entstehen.
#
# Es wird hiermit jedem gestattet, diese Software fuer beliebige Zwecke
# zu benutzen - auch fuer kommerzielle -, sie zu veraendern und frei
# weiterzugeben, unter den folgenden Bedingungen:
#
# 1. Die Herkunft dieser Software darf nicht falsch dargestellt werden.
#    Wer sie in einem Produkt benutzt, darf nicht behaupten, sie selbst
#    geschrieben zu haben. Eine Nennung in der Produktdokumentation
#    waere nett, ist aber nicht Bedingung.
# 2. Veraenderte Fassungen muessen als solche gekennzeichnet sein und
#    duerfen nicht als das Original ausgegeben werden.
# 3. Dieser Hinweis darf aus keiner Weitergabe entfernt werden.
#
# (zlib-Lizenz. Der englische Originalwortlaut steht in
#  advengine/LICENSE-zlib-asm6502.md - im Zweifel gilt dieser.)
#
# Du darfst diesen Assembler also auch fuer eigene Projekte benutzen,
# die nichts mit FABULA zu tun haben.

"""asm816 - der FABULA-Assembler mit dem Befehlssatz des 65816.

EINE KOPIE von asm6502.py aus FABULA, erweitert um den 65816.

OHNE `.cpu "65816"` VERHAELT SICH DIESE KOPIE WIE DAS ORIGINAL - dieselbe
Kick-Assembler-Schreibweise, dieselben Bytes. Daran haengt das spaetere
Zusammenfuehren: wer die C64-Module mit dieser Datei baut, muss
byteidentisch dasselbe bekommen wie mit asm6502.py.

Mit `.cpu "65816"` kommt dazu:

  * alle 256 Opcodes des 65816 mit ihren Adressierungsarten: [dp], [dp],y,
    (dp), d,s, (d,s),y, lange Adressen (24 Bit) mit und ohne ,x, (abs,x),
    [abs], brl/per, mvn/mvp, rep/sep, xba, xce, pea/pei, jml/jsl/rtl ...
  * die Breite der Konstanten nach dem M- und X-Flag: rep/sep mit fester
    Zahl schalten mit, `.as .al .xs .xl` erklaeren ausdruecklich
  * `.dpage` - wo die direkte Seite liegt; danach wird ein Zugriff in
    diese 256 Bytes zu einem Direct-Page-Zugriff
  * Adressen ueber $ffff werden lang (4 Bytes), wo es die Art gibt;
    `@l`, `@w`, `@b` vor dem Operanden erzwingen lang, absolut, direkt
  * `^` vor einem Wert ist das Bankbyte (Bits 16-23), `.long` legt
    24-Bit-Werte ab, `.encoding "latin1"` laesst `.text` die Zeichen
    unveraendert (fuer den MERIDIAN, der keine Bildschirmcodes kennt)

DIE MODUSPRUEFUNG ist der Grund, warum es diese Kopie gibt und nicht
einfach 64tass: beim ersten Bau der MERIDIAN-FABULA (06.10.2026) waren
fast alle Fehler von einer Sorte - ein Label, an dem der Assembler
8 Bit annahm, waehrend die CPU mit 16 ankam. 64tass uebersetzt das still
falsch. Hier merkt sich der Assembler, mit welcher Breite jeder Sprung,
jeder Zweig und jeder jsr an einem Label ankommt:

  * kommen alle gleich an (und faellt der Code davor nicht mit einer
    anderen Breite hinein), gilt diese Breite dort von selbst
  * sind sie sich uneinig, ist der Modus dort UNKLAR - und jede Konstante,
    deren Laenge vom Modus abhaengt, wird zum Fehler, bis rep/sep oder
    eine Erklaerung ihn wieder festlegt
  * steht direkt hinter einem Label eine Erklaerung (.as/.al/.xs/.xl),
    die den ankommenden Spruengen widerspricht, ist das ein Fehler
  * tax/tay mit 8-Bit-Akku und 16-Bit-Index uebertraegt auch das obere
    Akkubyte B - ein Fehler, ausser `.mitb` steht unmittelbar davor
  * jmp (tabelle,x) und jsr (tabelle,x) kommen an jedem Label an, das in
    den .word-Zeilen hinter `tabelle:` steht - die Befehle der
    Skriptmaschine brauchen deshalb keine eigene Erklaerung; ebenso
    `lda tabelle,x` bei Eintraegen `name-1` (der RTS-Trick: pha / rts)
  * ein Label, an dem gar nichts ankommt (ein Einsprung von aussen, eine
    Routine, deren Aufruf ein Schalter weglaesst), ist unklar, bis eine
    Erklaerung oder rep/sep folgt

Nach einem jsr gilt weiter der Modus von vor dem Aufruf; wer ein
Unterprogramm schreibt, das anders zurueckkehrt, erklaert das hinter dem
Aufruf (`jsr s_wort` / `.al`).

Mit -alle meldet der Assembler alle Funde der Moduspruefung auf einmal,
statt beim ersten aufzuhoeren.

`.langzweig` ... `.kurzzweig` umschliesst Code, in dem ein zu weiter Zweig
umgedreht und mit einem brl verlaengert wird (bra wird brl) - fuer fremde
Quellen, die mit 64tass --long-branch geschrieben sind (der Abspieler von
TAKTSTOCK). Ausserhalb bleibt ein zu weiter Zweig ein Fehler.

LANGE ZWEIGE baut dieser Assembler NICHT still ein. 64tass mit
--long-branch macht aus einem zu weiten `bcc ziel` heimlich `bcs *+5` /
`brl ziel` - und laesst spaetere Zweige zum selben Ziel auf dieses brl
springen. Hier ist ein zu weiter Zweig ein Fehler, und wer ihn so haben
will, schreibt es hin (so stehen die drei Stellen jetzt in bild.asm,
figur.asm und text.asm).

DER BEWEIS (06.10.2026): die Engine der Szene ABZWEIG, maschinell aus
der 64tass-Fassung umgesetzt, baut mit dieser Datei byteidentisch -
15242 Bytes ohne Schalter, 15368 mit ZEITRAFFER, OHNE_TITEL und
DIAGNOSE. Dazu alle 256 Opcodes in beiden Breiten gegen 64tass, und die
C64-Abnahme (fabula/abnahme.py) besteht mit dieser Datei an Stelle von
asm6502.py: ohne `.cpu "65816"` aendert sich am 6502-Teil nichts.

Die Moduspruefung hat dabei drei Stellen gefunden, die 64tass still
hingenommen hatte: s_wort erklaerte `.as`, wird aber aus bf_raum mit
16-Bit-Akku gerufen (harmlos, es schaltet sofort um - die Erklaerung
ist weg); in auftrag_dazu nimmt ein tax das obere Byte mit, und das ist
dort gewollt (jetzt `.mitb`); titel_zeigen ruft im Testbau niemand
(jetzt `.xl`).

DAZUGEKOMMEN AM 06.11.2026 fuer den SCUMM-Motor (meridian-scummvm, rund
29 000 Zeilen 64tass, umgesetzt von motor/umsetzen816.py). Alles davon
greift nur, wo es dasteht - an bestehenden Quellen aendert sich kein
Byte (nachgewiesen mit allen Bauten unter meridian/, alt gegen neu):

  * MAKROS. `.macro name(a, b) { ... }` legt eins an, `name(x, y)` (oder
    `:name(x, y)`) setzt es ein, auch hinter einem Label. Im Rumpf steht
    ein Parameter als `\a` - als Text eingesetzt wie bei 64tass, auch
    mitten in einem Namen (`jsr mess_m\nr`), und mit einem Backslash
    davor, damit kein gleichnamiges Label still mit ersetzt wird.
    Anonyme Label im Rumpf (`!:`, `!weiter:`) gehoeren dem Makro: ein
    `!+` draussen zaehlt sie nicht mit, sonst verschoebe jedes Makro mit
    einem Zweig darin die Spruenge um sich herum. Gewoehnliche Label im
    Rumpf gaebe es bei zwei Aufrufen doppelt - das meldet die Pruefung
    auf doppelte Marken.
  * `.weak NAME = wert` ist ein Schalter mit Vorgabe; `-define NAME=WERT`
    auf der Befehlszeile ueberstimmt ihn. Er gilt im GANZEN Programm,
    auch oberhalb seiner Zeile: ein `.if ZEITPROBE` muss im ersten
    Durchgang entscheiden, und der Schalter steht oft in einer Datei, die
    erst spaeter eingebunden wird.
  * `.virtual adresse { ... }` vergibt Adressen an Label, ohne Bytes zu
    erzeugen - Felder in der direkten Seite oder in einer anderen Bank.
    Danach geht es an der alten Stelle weiter, auch mit den Breiten von
    vorher: die Feldnamen darin sind keine Ziele, an denen der Code
    ankommt, und duerfen die Pruefung nicht auf OFFEN setzen. Die
    Adresse darf (wie bei `.dpage`) ein Name sein, der erst spaeter
    steht; im ersten Durchgang gilt dann 0.
  * `.databank bank`: Adressen in dieser Bank werden absolut (16 Bit).
    Steht die Datenbank nicht auf 0, ist eine Adresse unter $10000 (und
    nicht in der direkten Seite) ein FEHLER, bis @l (Bank 0) oder @w
    (die Datenbank) davor steht. 64tass macht daraus still einen langen
    Zugriff auf Bank 0 - am 06.11.2026 wurde so aus `sta $0460` ein
    `sta $00:0460`, gemeint war die Datenbank. Gilt nur fuer Befehle,
    die eine absolute Form haben: jsl und jml bleiben lang.
  * `jsr ziel` in derselben Bank wie der Code ist absolut, auch ueber
    $ffff (das war ein Fehler: jsr kennt keine lange Form). `jmp` bleibt
    wie es war: ein Ziel ueber $ffff wird jml - wer in einer hohen Bank
    absolut springen will, schreibt `jmp @w ziel`.
  * `-namen datei` schreibt alle Namen, Marken UND Konstanten, als
    `NAME = $wert` - so lesen die Werkzeuge des Motors ihre Adressen.
  * Die Breitenpruefung merkt sich php/plp: `php / rep #$30 / ... / plp`
    stellt die Breiten von vor dem php wieder her, statt sie unklar zu
    lassen. Andere Push/Pull dazwischen werden mitgezaehlt; passt der
    Stapel nicht, wird es wie bisher unklar.
  * Sprungtafeln aus anonymen Labeln (`tafel: .word !a+, !b+` mit
    `jmp (tafel,x)`) gelten wie die mit Namen: die Ziele erben die
    Breiten des Sprungs.

DAZUGEKOMMEN AM 20.11.2026: eine zweite `.const` mit demselben Namen und
einem ANDEREN Wert ist ein Fehler, so wie eine doppelte Marke. Vorher
galt still die spaetere - und alles oberhalb ihrer Zeile hatte die erste
gesehen. In NORDLICHT 1.0 stand `PFO_UHR` zweimal ($C110, die
Mikrosekundenuhr, und $C130, die Echtzeituhr), und jeder Spielstart
schrieb in die Sekunden der Echtzeituhr. Derselbe Wert zweimal darf
bleiben; `.var` darf weiter ueberschreiben, dafuer ist es da.
Beim Einbau fanden sich vier weitere Stellen, alle noch harmlos (jeder
Verweis stand hinter der Zeile, die er meinte): PFO_UHR in der
HORIZONT-App JAM (dieselbe Falle wie NORDLICHT), PB in FILE, F_ART in
HANSE (das erste nie benutzt) und ECHO_BANK in TIEFGANG neben dem
Abspieler von TAKTSTOCK. Sie haben jetzt eigene Namen; alle Bauten
unter meridian/ und der SCUMM-Motor sind danach byteidentisch.

DAZUGEKOMMEN AM 26.12.2026 fuer die SID-Player der WiC64-Firmware: `@w`
und `@b` vor dem Operanden gelten auch ohne `.cpu "65816"`.

------------------------------------------------------------------------
Das Original:

Ein 6502-Assembler in Python - der Ersatz fuer Kick Assembler.

Dies ist KEIN allgemeiner Kick-Assembler-Ersatz. Es ist genau die
Teilmenge, die advengine benutzt - gemessen, nicht geraten:

    .byte .word .fill .const .var .pc .pseudopc .for .if/else .errorif
    .text .import source   .import binary
    #if / #else / #endif
    BasicUpstart2
    Label, anonyme Label (!:) mit !+ !++ !- !--, benannte (!name:)
    Ausdruecke mit $hex %binaer 1.5 'z' * ( ) + - * / << >> & | ^ < >
    ? : und die Funktionen floor ceil round abs mod min max sin cos
    tan sqrt pow log exp toRadians toDegrees
    und die 46 offiziellen 6502-Mnemonics.

Was NICHT drin ist, weil es niemand hier benutzt: .macro, .function,
.namespace, .segment, .struct, .eval, List(), Hashtable(), Plugins,
illegale Opcodes. Wer eines davon schreibt, bekommt hier einen klaren
Fehler und keine stillschweigend falsche Uebersetzung - das ist
Absicht.

Am 28./29.08.2026 dazugekommen, weil das Labor unter
ultimate77-labor/ es brauchte: Kommazahlen, die Winkel- und
Wurzelfunktionen (fuer Tabellen, die zur Uebersetzungszeit entstehen -
Sinustabellen, Kamerafahrten) und der else-Zweig von .if.

Und drei Loecher gestopft, die alle drei still waren:

  * ZWEI BLOECKE UEBEREINANDER wurden klaglos angenommen; der aeltere
    ging verloren. Jetzt ein Fehler mit beiden Adressen.
  * EINE MARKE ZWEIMAL wurde klaglos angenommen; der zweite gewann,
    und alle Verweise auf den ersten zeigten woandershin. Jetzt ein
    Fehler.
  * Ein Fehler beim Uebersetzen warf eine PYTHON-RUECKVERFOLGUNG aus.
    Fuer jemanden, der ein Spiel baut, ist das kein Hinweis, sondern
    eine Zumutung - und dieses Werkzeug geht mit der Werkstatt an
    Kaeufer. Jetzt nur noch die Meldung.

Dass sich an bestehenden Modulen nichts geaendert hat, ist mit
Vollbauten nachgewiesen: SENDESCHLUSS (295552 Bytes) und TIEFENRUF
(558208 Bytes), beide byteidentisch mit Kick Assembler, dazu die
vierzehn Proben in asm6502_vergleich.py und die sechs Programme des
Labors.

DIE EINE REGEL, DIE MAN KENNEN MUSS: Kick Assembler optimiert
Vorwaertsverweise NICHT. Nachgemessen am 28.08.2026:

    lda ziel   ... ziel: steht spaeter, ziel = $0080   ->  ad 80 00
    ziel: ...  lda ziel                                ->  a5 80

Ein Zugriff auf ein noch unbekanntes Label wird also absolut, auch wenn
sich spaeter herausstellt, dass es in der Zeropage liegt. Das ist keine
Schwaeche, die man "besser" machen darf: wer hier optimiert, erzeugt
andere Bytes als Kick Assembler, und dann laesst sich nicht mehr
beweisen, dass die Uebersetzung stimmt. Deshalb genau ein
Vorwaertsdurchgang, der die Groessen festlegt, und ein zweiter, der nur
noch Bytes einsetzt.
"""
import math
import os
import re

# Die Rechenfunktionen von Kick Assembler, soweit advengine sie nutzt.
# ui.asm rechnet damit die Bildschirmadressen der neun Verbfelder aus:
# floor(i/3) ist die Zeile, mod(i,3) die Spalte.
FUNKTIONEN = {
    "floor": lambda x: math.floor(x),
    "ceil":  lambda x: math.ceil(x),
    "round": lambda x: int(round(x)),
    "abs":   abs,
    "mod":   lambda a, b: a % b,
    "min":   min,
    "max":   max,
    # Fuer Tabellen, die zur Uebersetzungszeit ausgerechnet werden -
    # Sinus- und Kosinustabellen, Kamerafahrten, Kennlinien. Ein
    # 6502 kann das nicht, ein Assembler schon, und dann steht im
    # Modul nur noch das fertige Ergebnis. (28.08.2026, fuer das
    # Labor gebraucht; advengine selbst benutzt nichts davon.)
    "sin":   math.sin,
    "cos":   math.cos,
    "tan":   math.tan,
    "sqrt":  math.sqrt,
    "pow":   lambda a, b: a ** b,
    "log":   math.log,
    "exp":   math.exp,
    "toRadians": math.radians,
    "toDegrees": math.degrees,
}

# ---------------------------------------------------------------------
# Die Befehle. Nur die offiziellen - advengine benutzt keine anderen.
# ---------------------------------------------------------------------
IMP, AKK, IMM, ZP, ZPX, ZPY, ABS, ABSX, ABSY, IND, INDX, INDY, REL = range(13)

BEFEHLE = {
    "adc": {IMM: 0x69, ZP: 0x65, ZPX: 0x75, ABS: 0x6d, ABSX: 0x7d,
            ABSY: 0x79, INDX: 0x61, INDY: 0x71},
    "and": {IMM: 0x29, ZP: 0x25, ZPX: 0x35, ABS: 0x2d, ABSX: 0x3d,
            ABSY: 0x39, INDX: 0x21, INDY: 0x31},
    "asl": {AKK: 0x0a, ZP: 0x06, ZPX: 0x16, ABS: 0x0e, ABSX: 0x1e},
    "bcc": {REL: 0x90}, "bcs": {REL: 0xb0}, "beq": {REL: 0xf0},
    "bit": {ZP: 0x24, ABS: 0x2c},
    "bmi": {REL: 0x30}, "bne": {REL: 0xd0}, "bpl": {REL: 0x10},
    "brk": {IMP: 0x00},
    "bvc": {REL: 0x50}, "bvs": {REL: 0x70},
    "clc": {IMP: 0x18}, "cld": {IMP: 0xd8}, "cli": {IMP: 0x58},
    "clv": {IMP: 0xb8},
    "cmp": {IMM: 0xc9, ZP: 0xc5, ZPX: 0xd5, ABS: 0xcd, ABSX: 0xdd,
            ABSY: 0xd9, INDX: 0xc1, INDY: 0xd1},
    "cpx": {IMM: 0xe0, ZP: 0xe4, ABS: 0xec},
    "cpy": {IMM: 0xc0, ZP: 0xc4, ABS: 0xcc},
    "dec": {ZP: 0xc6, ZPX: 0xd6, ABS: 0xce, ABSX: 0xde},
    "dex": {IMP: 0xca}, "dey": {IMP: 0x88},
    "eor": {IMM: 0x49, ZP: 0x45, ZPX: 0x55, ABS: 0x4d, ABSX: 0x5d,
            ABSY: 0x59, INDX: 0x41, INDY: 0x51},
    "inc": {ZP: 0xe6, ZPX: 0xf6, ABS: 0xee, ABSX: 0xfe},
    "inx": {IMP: 0xe8}, "iny": {IMP: 0xc8},
    "jmp": {ABS: 0x4c, IND: 0x6c},
    "jsr": {ABS: 0x20},
    "lda": {IMM: 0xa9, ZP: 0xa5, ZPX: 0xb5, ABS: 0xad, ABSX: 0xbd,
            ABSY: 0xb9, INDX: 0xa1, INDY: 0xb1},
    "ldx": {IMM: 0xa2, ZP: 0xa6, ZPY: 0xb6, ABS: 0xae, ABSY: 0xbe},
    "ldy": {IMM: 0xa0, ZP: 0xa4, ZPX: 0xb4, ABS: 0xac, ABSX: 0xbc},
    "lsr": {AKK: 0x4a, ZP: 0x46, ZPX: 0x56, ABS: 0x4e, ABSX: 0x5e},
    "nop": {IMP: 0xea},
    "ora": {IMM: 0x09, ZP: 0x05, ZPX: 0x15, ABS: 0x0d, ABSX: 0x1d,
            ABSY: 0x19, INDX: 0x01, INDY: 0x11},
    "pha": {IMP: 0x48}, "php": {IMP: 0x08},
    "pla": {IMP: 0x68}, "plp": {IMP: 0x28},
    "rol": {AKK: 0x2a, ZP: 0x26, ZPX: 0x36, ABS: 0x2e, ABSX: 0x3e},
    "ror": {AKK: 0x6a, ZP: 0x66, ZPX: 0x76, ABS: 0x6e, ABSX: 0x7e},
    "rti": {IMP: 0x40}, "rts": {IMP: 0x60},
    "sbc": {IMM: 0xe9, ZP: 0xe5, ZPX: 0xf5, ABS: 0xed, ABSX: 0xfd,
            ABSY: 0xf9, INDX: 0xe1, INDY: 0xf1},
    "sec": {IMP: 0x38}, "sed": {IMP: 0xf8}, "sei": {IMP: 0x78},
    "sta": {ZP: 0x85, ZPX: 0x95, ABS: 0x8d, ABSX: 0x9d, ABSY: 0x99,
            INDX: 0x81, INDY: 0x91},
    "stx": {ZP: 0x86, ZPY: 0x96, ABS: 0x8e},
    "sty": {ZP: 0x84, ZPX: 0x94, ABS: 0x8c},
    "tax": {IMP: 0xaa}, "tay": {IMP: 0xa8}, "tsx": {IMP: 0xba},
    "txa": {IMP: 0x8a}, "txs": {IMP: 0x9a}, "tya": {IMP: 0x98},
}

# Wie viele Bytes eine Adressierungsart braucht, den Opcode mitgezaehlt.
LAENGE = {IMP: 1, AKK: 1, IMM: 2, ZP: 2, ZPX: 2, ZPY: 2, REL: 2,
          ABS: 3, ABSX: 3, ABSY: 3, IND: 3, INDX: 2, INDY: 2}

# ---------------------------------------------------------------------
# Der 65816 (nur mit .cpu "65816")
# ---------------------------------------------------------------------
# Neue Arten. ZP heisst hier "direkte Seite" (sie liegt, wo .dpage sagt),
# IND ist jmp (abs). Die Matrix ist die aus meridian/tools/opcodes.py,
# dort Opcode fuer Opcode gegen 64tass geprueft.
DPIND, DPINDL, DPINDLY, SR, SRIY, ABSL, ABSLX, ABSINDX, ABSINDL, RELL, BLK = \
    range(13, 24)

LAENGE.update({DPIND: 2, DPINDL: 2, DPINDLY: 2, SR: 2, SRIY: 2, ABSL: 4,
               ABSLX: 4, ABSINDX: 3, ABSINDL: 3, RELL: 3, BLK: 3})

_ART816 = {"IMP": IMP, "AKKU": AKK, "IMM_M": IMM, "IMM_X": IMM, "IMM8": IMM,
           "DP": ZP, "DPX": ZPX, "DPY": ZPY, "DPI": DPIND, "DPIX": INDX,
           "DPIY": INDY, "DPL": DPINDL, "DPLY": DPINDLY, "ABS": ABS,
           "ABSX": ABSX, "ABSY": ABSY, "LONG": ABSL, "LONGX": ABSLX,
           "ABSI": IND, "ABSIX": ABSINDX, "ABSL": ABSINDL, "REL": REL,
           "RELL": RELL, "SR": SR, "SRIY": SRIY, "BLOCK": BLK}

KARTE816 = """
BRK IMM8 | ORA DPIX | COP IMM8 | ORA SR | TSB DP | ORA DP | ASL DP | ORA DPL | PHP IMP | ORA IMM_M | ASL AKKU | PHD IMP | TSB ABS | ORA ABS | ASL ABS | ORA LONG
BPL REL | ORA DPIY | ORA DPI | ORA SRIY | TRB DP | ORA DPX | ASL DPX | ORA DPLY | CLC IMP | ORA ABSY | INC AKKU | TCS IMP | TRB ABS | ORA ABSX | ASL ABSX | ORA LONGX
JSR ABS | AND DPIX | JSL LONG | AND SR | BIT DP | AND DP | ROL DP | AND DPL | PLP IMP | AND IMM_M | ROL AKKU | PLD IMP | BIT ABS | AND ABS | ROL ABS | AND LONG
BMI REL | AND DPIY | AND DPI | AND SRIY | BIT DPX | AND DPX | ROL DPX | AND DPLY | SEC IMP | AND ABSY | DEC AKKU | TSC IMP | BIT ABSX | AND ABSX | ROL ABSX | AND LONGX
RTI IMP | EOR DPIX | WDM IMM8 | EOR SR | MVP BLOCK | EOR DP | LSR DP | EOR DPL | PHA IMP | EOR IMM_M | LSR AKKU | PHK IMP | JMP ABS | EOR ABS | LSR ABS | EOR LONG
BVC REL | EOR DPIY | EOR DPI | EOR SRIY | MVN BLOCK | EOR DPX | LSR DPX | EOR DPLY | CLI IMP | EOR ABSY | PHY IMP | TCD IMP | JML LONG | EOR ABSX | LSR ABSX | EOR LONGX
RTS IMP | ADC DPIX | PER RELL | ADC SR | STZ DP | ADC DP | ROR DP | ADC DPL | PLA IMP | ADC IMM_M | ROR AKKU | RTL IMP | JMP ABSI | ADC ABS | ROR ABS | ADC LONG
BVS REL | ADC DPIY | ADC DPI | ADC SRIY | STZ DPX | ADC DPX | ROR DPX | ADC DPLY | SEI IMP | ADC ABSY | PLY IMP | TDC IMP | JMP ABSIX | ADC ABSX | ROR ABSX | ADC LONGX
BRA REL | STA DPIX | BRL RELL | STA SR | STY DP | STA DP | STX DP | STA DPL | DEY IMP | BIT IMM_M | TXA IMP | PHB IMP | STY ABS | STA ABS | STX ABS | STA LONG
BCC REL | STA DPIY | STA DPI | STA SRIY | STY DPX | STA DPX | STX DPY | STA DPLY | TYA IMP | STA ABSY | TXS IMP | TXY IMP | STZ ABS | STA ABSX | STZ ABSX | STA LONGX
LDY IMM_X | LDA DPIX | LDX IMM_X | LDA SR | LDY DP | LDA DP | LDX DP | LDA DPL | TAY IMP | LDA IMM_M | TAX IMP | PLB IMP | LDY ABS | LDA ABS | LDX ABS | LDA LONG
BCS REL | LDA DPIY | LDA DPI | LDA SRIY | LDY DPX | LDA DPX | LDX DPY | LDA DPLY | CLV IMP | LDA ABSY | TSX IMP | TYX IMP | LDY ABSX | LDA ABSX | LDX ABSY | LDA LONGX
CPY IMM_X | CMP DPIX | REP IMM8 | CMP SR | CPY DP | CMP DP | DEC DP | CMP DPL | INY IMP | CMP IMM_M | DEX IMP | WAI IMP | CPY ABS | CMP ABS | DEC ABS | CMP LONG
BNE REL | CMP DPIY | CMP DPI | CMP SRIY | PEI DPI | CMP DPX | DEC DPX | CMP DPLY | CLD IMP | CMP ABSY | PHX IMP | STP IMP | JML ABSL | CMP ABSX | DEC ABSX | CMP LONGX
CPX IMM_X | SBC DPIX | SEP IMM8 | SBC SR | CPX DP | SBC DP | INC DP | SBC DPL | INX IMP | SBC IMM_M | NOP IMP | XBA IMP | CPX ABS | SBC ABS | INC ABS | SBC LONG
BEQ REL | SBC DPIY | SBC DPI | SBC SRIY | PEA ABS | SBC DPX | INC DPX | SBC DPLY | SED IMP | SBC ABSY | PLX IMP | XCE IMP | JSR ABSIX | SBC ABSX | INC ABSX | SBC LONGX
"""

BEFEHLE816 = {}
IMM_BREITE = {}         # Mnemonic -> "m", "x" oder 1 (Bytes fester Breite)
for _nr, _feld in enumerate(f for z_ in KARTE816.strip().splitlines()
                            for f in z_.split("|")):
    _m, _a = _feld.split()
    _m = _m.lower()
    BEFEHLE816.setdefault(_m, {})[_ART816[_a]] = _nr
    if _a.startswith("IMM"):
        IMM_BREITE[_m] = {"IMM_M": "m", "IMM_X": "x", "IMM8": 1}[_a]
assert sum(len(v) for v in BEFEHLE816.values()) == 256
# brk ohne Operanden ist ein Byte; jmp mit langer Adresse ist jml,
# jmp [abs] ist jml [abs] - so schreibt es auch 64tass.
BEFEHLE816["brk"][IMP] = 0x00
BEFEHLE816["jmp"][ABSL] = 0x5c
BEFEHLE816["jmp"][ABSINDL] = 0xdc

# Die Breite eines Registers waehrend der Rechnung: True 16 Bit, False 8,
# None uneins/unklar - und OFFEN, solange noch gar nichts bekannt ist
# (noch kein Sprung gesehen). OFFEN zaehlt beim Zusammenfuehren nicht
# mit; uebrig bleibt es nur an Labels, die nichts erreicht (Tabellen).
OFFEN = "offen"


def _einig(werte):
    werte = {w for w in werte if w is not OFFEN}
    if not werte:
        return OFFEN
    return werte.pop() if len(werte) == 1 else None


# Ein Befehl, nach dem der Code an der naechsten Zeile NICHT weiterlaeuft
UNBEDINGT = {"rts", "rtl", "rti", "jmp", "jml", "bra", "brl", "stp"}
# Was auf den Stapel legt und herunternimmt - damit plp das php findet,
# das zu ihm gehoert (php / pha / ... / pla / plp)
STAPEL_REIN = {"pha", "phx", "phy", "phb", "phd", "phk", "pea", "pei", "per"}
STAPEL_RAUS = {"pla", "plx", "ply", "plb", "pld"}
# Spruenge, die ein Label erreichen (fuer die Moduspruefung)
SPRUNG_816 = {"bcc", "bcs", "beq", "bmi", "bne", "bpl", "bvc", "bvs", "bra",
              "brl", "jmp", "jml", "jsr", "jsl"}

# ---------------------------------------------------------------------
# Taktzahlen
# ---------------------------------------------------------------------
# Wofuer: dieses Projekt rechnet staendig in Takten. Die Eichschleife
# in ultimate77-labor/takt.asm muss genau 1000 haben, die Kopierschleife
# der Engine kostet 16 je Byte (advengine/SPEICHER.md), und ein
# Rasterinterrupt hat 63 Takte, bis die naechste Zeile anfaengt. Bisher
# stand das alles von Hand in Kommentaren - und ein Kommentar veraltet,
# ohne dass jemand es merkt. Mit -lst rechnet der Assembler mit.
ZYKLEN_ART = {IMP: 2, AKK: 2, IMM: 2, ZP: 3, ZPX: 4, ZPY: 4,
              ABS: 4, ABSX: 4, ABSY: 4, IND: 5, INDX: 6, INDY: 5, REL: 2}

# Lesen-Aendern-Schreiben: der geaenderte Wert muss zurueck, das kostet
# zwei Takte extra - und bei abs,x immer noch einen dritten, weil der
# Prozessor hier den Seitenwechsel nicht abkuerzen kann.
ZYKLEN_RMW = {"asl", "lsr", "rol", "ror", "inc", "dec"}
ZYKLEN_FEST = {"jsr": 6, "rts": 6, "rti": 6, "brk": 7,
               "pha": 3, "php": 3, "pla": 4, "plp": 4}
ZWEIGE = {"bcc", "bcs", "beq", "bmi", "bne", "bpl", "bvc", "bvs"}


def zyklen(mnem, art):
    """Was ein Befehl kostet, als (kleinster, groesster) Wert.

    Zwei Zahlen, wo es zwei gibt - das ist keine Unschaerfe, sondern
    die Wahrheit ueber den 6502:

      * Ein Zweig kostet 2 Takte, wenn er NICHT genommen wird, 3 wenn
        doch, und 4, wenn das Ziel auf einer anderen Speicherseite
        liegt. Ob die Seite wechselt, WEISS der Assembler - deshalb
        setzt die Liste dort den genauen Wert ein (siehe unten beim
        Aufzeichnen). Diese Funktion allein kennt das Ziel nicht und
        gibt darum den vorsichtigen Bereich 2 bis 4.
      * Ein Lesezugriff mit Index (abs,x / abs,y / (zp),y) kostet einen
        Takt mehr, sobald die Adressrechnung eine Seitengrenze
        ueberschreitet. Ob sie das tut, weiss erst die laufende
        Maschine - deshalb kann kein Assembler das ausrechnen.

    Wer eine Rasterzeile fuellen will, rechnet mit dem groesseren Wert.
    Wer eine Schleife eicht, sorgt dafuer, dass beide gleich sind.
    """
    if art >= DPIND or mnem not in BEFEHLE or art not in BEFEHLE[mnem]:
        return (0, 0)                   # 65816: keine Taktzahlen (noch)
    if mnem in ZWEIGE:
        return (2, 4)
    if mnem in ZYKLEN_FEST:
        n = ZYKLEN_FEST[mnem]
        return (n, n)
    if mnem == "jmp":
        return (3, 3) if art == ABS else (5, 5)
    if mnem in ZYKLEN_RMW and art != AKK:
        n = {ZP: 5, ZPX: 6, ABS: 6, ABSX: 7}[art]
        return (n, n)
    if mnem == "sta":
        n = {ZP: 3, ZPX: 4, ABS: 4, ABSX: 5, ABSY: 5,
             INDX: 6, INDY: 6}[art]
        return (n, n)
    grund = ZYKLEN_ART[art]
    if art in (ABSX, ABSY, INDY):          # Seitenwechsel moeglich
        return (grund, grund + 1)
    return (grund, grund)


class AsmFehler(Exception):
    """Ein Fehler mit Datei und Zeile - so wie Kick Assembler ihn meldet."""

    def __init__(self, text, wo=None):
        self.wo = wo
        super().__init__("%s%s" % (("%s: " % wo) if wo else "", text))


# ---------------------------------------------------------------------
# Ausdruecke
# ---------------------------------------------------------------------
# Zwei Zeichen haben je nach Stelle zwei Bedeutungen, und das ist der
# haeufigste Grund, warum ein selbstgebauter Assembler falsch rechnet:
#
#   *   am Anfang eines Ausdrucks = der Programmzaehler,
#       zwischen zwei Werten      = mal.
#   <   am Anfang                 = unteres Byte,
#       zwischen zwei Werten      = kleiner als.
#
# Ein Parser, der von "erwarte Wert" und "erwarte Rechenzeichen"
# abwechselnd ausgeht, trennt das von selbst richtig.

TOKEN = re.compile(r"""
      (?P<hex>   \$[0-9a-fA-F]+)
    | (?P<bin>   %[01]+)
    | (?P<zahl>  \d+\.\d+|\d+)
    | (?P<zeichen> '(?:[^']|\\.)')
    | (?P<name>  [a-zA-Z_][a-zA-Z0-9_]*)
    | (?P<anon>  !(?:[a-zA-Z_][a-zA-Z0-9_]*)?[+-]+)
    | (?P<op>    <<|>>|<=|>=|==|!=|&&|\|\||[-+*/&|^<>()\[\]~!,?:])
    | (?P<raum>  \s+)
""", re.X)

# Bindungsstaerke, von schwach nach stark - wie in Java, dem Vorbild
# von Kick Assembler.
STUFEN = [("||",), ("&&",), ("|",), ("^",), ("&",),
          ("==", "!="), ("<", ">", "<=", ">="), ("<<", ">>"),
          ("+", "-"), ("*", "/")]


def zerlegen(text, wo=None):
    """Den Ausdruck in Bausteine schneiden."""
    stellen, i = [], 0
    while i < len(text):
        m = TOKEN.match(text, i)
        if not m:
            raise AsmFehler("unverstaendlich ab %r" % text[i:i + 20], wo)
        i = m.end()
        art = m.lastgroup
        if art != "raum":
            stellen.append((art, m.group()))
    return stellen


class Rechner:
    """Wertet einen zerlegten Ausdruck aus.

    `hole` liefert den Wert eines Namens oder None, wenn er (noch) nicht
    bekannt ist. Ein unbekannter Name macht das ganze Ergebnis None -
    im ersten Durchgang ist das der Normalfall und kein Fehler.
    """

    def __init__(self, stellen, hole, pc, wo=None):
        self.s, self.hole, self.pc, self.wo = stellen, hole, pc, wo
        self.i = 0

    def fertig(self):
        return self.i >= len(self.s)

    def schau(self):
        return self.s[self.i] if self.i < len(self.s) else (None, None)

    def wert(self):
        w = self.ternaer()
        if not self.fertig():
            raise AsmFehler("Rest im Ausdruck: %r"
                            % " ".join(t for _, t in self.s[self.i:]), self.wo)
        return w

    def ternaer(self):
        """bedingung ? dann : sonst - schwaecher als alles andere.

        gamedata.asm rechnet damit aus, welche Raumbank in ROML liegt
        und welche nach ROMH ausweichen muss. Beide Zweige werden
        ausgerechnet; das ist billig und macht den Code einfacher.
        """
        b = self.stufe(0)
        if self.schau() != ("op", "?"):
            return b
        self.i += 1
        dann = self.ternaer()
        if self.schau() != ("op", ":"):
            raise AsmFehler("nach ? fehlt der :-Zweig", self.wo)
        self.i += 1
        sonst = self.ternaer()
        if b is None or dann is None or sonst is None:
            return None
        return dann if b else sonst

    def stufe(self, n):
        if n >= len(STUFEN):
            return self.einzel()
        links = self.stufe(n + 1)
        while True:
            art, t = self.schau()
            if art != "op" or t not in STUFEN[n]:
                return links
            self.i += 1
            rechts = self.stufe(n + 1)
            links = None if (links is None or rechts is None) \
                else self.rechnen(t, links, rechts)

    @staticmethod
    def rechnen(op, a, b):
        if op == "+":  return a + b
        if op == "-":  return a - b
        if op == "*":  return a * b
        if op == "/":
            # Kick Assembler rechnet mit Kommazahlen: floor(i/3) waere
            # sonst sinnlos. Geht es glatt auf, bleibt es eine ganze
            # Zahl - sonst darf floor() sich darum kuemmern.
            w = a / b
            return int(w) if float(w).is_integer() else w
        # Bit- und Schiebeoperatoren schneiden vorher ab. Nachgemessen:
        # ((33-16)/2) << 1 ergibt bei Kick Assembler 16, nicht 17 -
        # aus 8.5 wird also erst 8 und dann geschoben.
        if op == "<<": return int(a) << int(b)
        if op == ">>": return int(a) >> int(b)
        if op == "&":  return int(a) & int(b)
        if op == "|":  return int(a) | int(b)
        if op == "^":  return int(a) ^ int(b)
        # Vergleiche liefern 1/0, so wie .errorif und .if sie brauchen.
        if op == "<":  return int(a < b)
        if op == ">":  return int(a > b)
        if op == "<=": return int(a <= b)
        if op == ">=": return int(a >= b)
        if op == "==": return int(a == b)
        if op == "!=": return int(a != b)
        if op == "&&": return int(bool(a) and bool(b))
        if op == "||": return int(bool(a) or bool(b))
        raise AsmFehler("unbekanntes Rechenzeichen %r" % op)

    def einzel(self):
        art, t = self.schau()
        if art is None:
            raise AsmFehler("Ausdruck bricht ab", self.wo)
        self.i += 1
        if art == "op":
            if t in "([":                      # Kick Assembler laesst
                zu = ")" if t == "(" else "]"  # beide Klammerarten zu
                w = self.ternaer()
                if self.schau()[1] != zu:
                    raise AsmFehler("es fehlt ein %r" % zu, self.wo)
                self.i += 1
                return w
            if t == "<":                       # unteres Byte
                w = self.einzel()
                return None if w is None else int(w) & 0xff
            if t == ">":                       # oberes Byte
                w = self.einzel()
                return None if w is None else (int(w) >> 8) & 0xff
            if t == "-":
                w = self.einzel()
                return None if w is None else -w
            if t == "+":
                return self.einzel()
            if t == "^":                       # Bankbyte (65816)
                w = self.einzel()
                return None if w is None else (int(w) >> 16) & 0xff
            if t == "~":
                w = self.einzel()
                return None if w is None else ~w
            if t == "!":
                w = self.einzel()
                return None if w is None else int(not w)
            if t == "*":                       # der Programmzaehler
                return self.pc
            raise AsmFehler("%r steht hier falsch" % t, self.wo)
        if art == "name" and self.schau()[1] == "(":
            self.i += 1                       # die oeffnende Klammer
            args = []
            if self.schau()[1] != ")":
                while True:
                    args.append(self.ternaer())
                    if self.schau()[1] == ",":
                        self.i += 1
                        continue
                    break
            if self.schau()[1] != ")":
                raise AsmFehler("es fehlt eine schliessende Klammer nach "
                                "%s(" % t, self.wo)
            self.i += 1
            if t not in FUNKTIONEN:
                raise AsmFehler("unbekannte Funktion %s()" % t, self.wo)
            if any(a is None for a in args):
                return None
            return FUNKTIONEN[t](*args)
        if art == "hex":     return int(t[1:], 16)
        if art == "bin":     return int(t[1:], 2)
        # Eine Zahl mit Punkt bleibt eine Kommazahl - nur so lassen
        # sich Kennlinien ausrechnen (i/63.0). Ohne Punkt bleibt sie
        # ganz, damit sich an bestehenden Modulen nichts aendert.
        if art == "zahl":    return float(t) if "." in t else int(t)
        if art == "zeichen": return ord(t[1:-1].replace("\\", ""))
        if art in ("name", "anon"):
            return self.hole(t)
        raise AsmFehler("unerwartet: %r" % t, self.wo)


# ---------------------------------------------------------------------
# Quelltext einlesen
# ---------------------------------------------------------------------
def _ohne_kommentar(zeile):
    """// bis Zeilenende weg, aber nicht innerhalb einer Zeichenkette."""
    aus, i, in_text = [], 0, False
    while i < len(zeile):
        z = zeile[i]
        if z == '"':
            in_text = not in_text
        elif not in_text and z == "/" and zeile[i + 1:i + 2] == "/":
            break
        aus.append(z)
        i += 1
    return "".join(aus)


def _klammern_trennen(zeile):
    """{ und } auf eigene Zeilen legen.

    `.for (var i = 0; i < 25; i++) { .byte <(SCREEN + i * 40) }` steht in
    screen.asm komplett auf einer Zeile, `.pseudopc $0100 {` dagegen
    ueber mehrere. Wer beides zeilenweise verarbeiten will, muss die
    Klammern erst freistellen - danach ist alles gleich gebaut.
    """
    stuecke, jetzt, in_text = [], [], False
    for z in zeile:
        if z == '"':
            in_text = not in_text
        if z in "{}" and not in_text:
            stuecke.append("".join(jetzt))
            stuecke.append(z)
            jetzt = []
        else:
            jetzt.append(z)
    stuecke.append("".join(jetzt))
    return [s for s in (x.strip() for x in stuecke) if s]


def _finden(name, ordner):
    """Eine eingebundene Datei suchen - in derselben Reihenfolge wie
    Kick Assembler.

    Nachgemessen am 28.08.2026: erst neben der Datei, die sie einbindet,
    dann im Arbeitsverzeichnis. NICHT im Zielordner. Daran haengt mehr,
    als es aussieht: modul.asm liegt in advengine/, aber die
    modulconst.asm, die es braucht, schreibt modul.py in den
    Spielordner - gefunden wird sie nur ueber das Arbeitsverzeichnis.
    """
    neben = os.path.join(ordner, name)
    if os.path.exists(neben):
        return os.path.abspath(neben)
    hier = os.path.abspath(name)
    if os.path.exists(hier):
        return hier
    raise AsmFehler("Datei nicht gefunden: %s (weder neben %s noch in %s)"
                    % (name, ordner, os.getcwd()))


class Zeile:
    __slots__ = ("text", "datei", "nr", "aufruf")

    def __init__(self, text, datei, nr, aufruf=None):
        self.text, self.datei, self.nr = text, datei, nr
        # Bei einer Zeile aus einem Makrorumpf: die Zeile des Aufrufs.
        # Eine Meldung nur mit der Rumpfzeile sagte nicht, welcher von
        # hundert Aufrufen gemeint ist.
        self.aufruf = aufruf

    def __str__(self):
        if self.aufruf is not None:
            return "%s:%d (Makro, gerufen in %s)" % (
                os.path.basename(self.datei), self.nr, self.aufruf)
        return "%s:%d" % (os.path.basename(self.datei), self.nr)


def einlesen(weg, defines, gesehen=None):
    """Datei lesen, #if aufloesen, .import source einsetzen.

    Der Praeprozessor laeuft VOR allem anderen - genau wie bei Kick
    Assembler. `.import source` wird hier schon eingesetzt, weil die
    Engine ihre Konstanten in Lesereihenfolge erwartet: in vic.asm steht
    ein Kommentar, dass .const in Lesereihenfolge gilt, und daran haengt,
    ob ein Zeropage-Zugriff zwei oder drei Bytes lang wird.
    """
    gesehen = gesehen if gesehen is not None else []
    weg = os.path.abspath(weg)
    if not os.path.exists(weg):
        raise AsmFehler("Datei nicht gefunden: %s" % weg)
    ordner = os.path.dirname(weg)
    roh = open(weg, encoding="utf-8", errors="replace").read().split("\n")

    aus = []
    # Ein Stapel aus (nimmt_gerade, schon_ein_zweig_genommen) je #if.
    stapel = []
    for nr, zeile in enumerate(roh, 1):
        z = _ohne_kommentar(zeile).strip()
        if not z:
            continue
        wo = "%s:%d" % (os.path.basename(weg), nr)

        if z.startswith("#"):
            k = z.split(None, 1)
            wort = k[0]
            if wort == "#if":
                name = k[1].strip() if len(k) > 1 else ""
                an = (name in defines) and all(s[0] for s in stapel)
                stapel.append([an, an])
            elif wort == "#else":
                if not stapel:
                    raise AsmFehler("#else ohne #if", wo)
                aussen = all(s[0] for s in stapel[:-1])
                stapel[-1][0] = aussen and not stapel[-1][1]
                stapel[-1][1] = True
            elif wort == "#endif":
                if not stapel:
                    raise AsmFehler("#endif ohne #if", wo)
                stapel.pop()
            else:
                raise AsmFehler("unbekannte Praeprozessor-Anweisung %r"
                                % wort, wo)
            continue

        if stapel and not stapel[-1][0]:
            continue

        m = re.match(r'\.import\s+source\s+"([^"]+)"', z)
        if m:
            unter = _finden(m.group(1), ordner)
            if unter in gesehen:            # zweimal einbinden waere ein
                continue                    # Fehler, nicht doppelter Code
            gesehen.append(unter)
            aus.extend(einlesen(unter, defines, gesehen))
            continue

        for stueck in _klammern_trennen(z):
            aus.append(Zeile(stueck, weg, nr))

    if stapel:
        raise AsmFehler("#if ohne #endif in %s" % os.path.basename(weg))
    return aus


# ---------------------------------------------------------------------
# Makros (06.11.2026, fuer den SCUMM-Motor; siehe Kopf)
# ---------------------------------------------------------------------
# Eingesetzt wird VOR den Durchgaengen, als Text: danach sieht der
# Assembler nur noch gewoehnliche Zeilen, und alles andere - Moduspruefung,
# Liste, Marken - bleibt, wie es war. Ohne .macro im Quelltext laeuft hier
# nichts (bestehende Quellen bleiben unberuehrt).
_MAKRO_KOPF = re.compile(r'^\.macro\s+([A-Za-z_]\w*)\s*\((.*)\)\s*$')
_MAKRO_AUFRUF = re.compile(r'^((?:!?\w*):\s*)?:?([A-Za-z_]\w*)\s*\((.*)\)\s*$')
_ANON_DEF = re.compile(r'^!(\w*):')
_ANON_REF = re.compile(r'!((?:[a-zA-Z_][a-zA-Z0-9_]*)?)([+-]+)')


def _anon_eigen(text, makro):
    """Anonyme Label im Rumpf bekommen einen Namen, den nur dieses Makro
    hat: !weiter -> !weiter__vgl_s, !: -> !__vgl_s. Verweise zaehlen
    relativ, also reicht EIN Name je Makro fuer alle seine Aufrufe."""
    neu = lambda n: "%s__%s" % (n, makro)
    text = _ANON_DEF.sub(lambda m: "!%s:" % neu(m.group(1)), text, count=1)
    # nur im Teil hinter dem Label - und nicht in Zeichenketten
    teile = text.split('"')
    for k in range(0, len(teile), 2):
        teile[k] = _ANON_REF.sub(lambda m: "!%s%s" % (neu(m.group(1)), m.group(2)),
                                 teile[k])
    return '"'.join(teile)


def makros_einsetzen(zeilen):
    """.macro-Bloecke herausnehmen und jeden Aufruf durch den Rumpf ersetzen."""
    if not any(z.text.startswith(".macro") for z in zeilen):
        return zeilen
    makros, rest, i = {}, [], 0
    while i < len(zeilen):
        z = zeilen[i]
        m = _MAKRO_KOPF.match(z.text)
        if not m:
            if z.text.startswith(".macro"):
                raise AsmFehler(".macro braucht die Form .macro name(a, b) { ... }",
                                str(z))
            rest.append(z)
            i += 1
            continue
        name = m.group(1)
        if name.lower() in BEFEHLE816 or name == "BasicUpstart2":
            raise AsmFehler("ein Makro darf nicht %s heissen" % name, str(z))
        if name in makros:
            raise AsmFehler("das Makro %s gibt es schon (%s)"
                            % (name, makros[name][2]), str(z))
        params = [p.strip() for p in m.group(2).split(",") if p.strip()]
        for p in params:
            if not re.match(r'^[A-Za-z_]\w*$', p):
                raise AsmFehler("Parameter %r: nur ein Name" % p, str(z))
        if i + 1 >= len(zeilen) or zeilen[i + 1].text != "{":
            raise AsmFehler(".macro braucht einen Block", str(z))
        tiefe, j = 0, i + 1
        while j < len(zeilen):
            if zeilen[j].text == "{":
                tiefe += 1
            elif zeilen[j].text == "}":
                tiefe -= 1
                if tiefe == 0:
                    break
            elif zeilen[j].text.startswith(".macro"):
                raise AsmFehler("ein Makro im Makro gibt es nicht", str(zeilen[j]))
            j += 1
        else:
            raise AsmFehler("es fehlt die schliessende Klammer des Makros", str(z))
        # laengere Namen zuerst: \ab darf nicht als \a + "b" gelesen werden
        params_lang = sorted(params, key=len, reverse=True)
        rumpf = [(_anon_eigen(r.text, name), r) for r in zeilen[i + 2:j]]
        makros[name] = (params, params_lang, rumpf, str(z))
        i = j + 1
    return _makros_aufloesen(rest, makros, 0)


def _makros_aufloesen(zeilen, makros, tiefe):
    if tiefe > 20:
        raise AsmFehler("Makros rufen sich zu tief (Endlosschleife?)",
                        str(zeilen[0]) if zeilen else None)
    aus = []
    for z in zeilen:
        m = _MAKRO_AUFRUF.match(z.text)
        if not m or m.group(2) not in makros:
            aus.append(z)
            continue
        params, params_lang, rumpf, _kopf = makros[m.group(2)]
        if m.group(1):
            aus.append(Zeile(m.group(1).strip(), z.datei, z.nr, z.aufruf))
        werte = Assembler._teilen(m.group(3)) if m.group(3).strip() else []
        if len(werte) != len(params):
            raise AsmFehler("%s braucht %d Werte, hier stehen %d"
                            % (m.group(2), len(params), len(werte)), str(z))
        wert = dict(zip(params, werte))
        aufruf = z.aufruf if z.aufruf is not None else z
        neu = []
        for text, r in rumpf:
            for p in params_lang:
                text = text.replace("\\" + p, wert[p])
            if re.search(r'\\[A-Za-z_]', text):
                raise AsmFehler("unbekannter Parameter in %r" % text, str(r))
            neu.append(Zeile(text, r.datei, r.nr, aufruf))
        aus.extend(_makros_aufloesen(neu, makros, tiefe + 1))
    return aus


# ---------------------------------------------------------------------
# Der Assembler
# ---------------------------------------------------------------------
def _zahl(w):
    """Ein Wert fuer eine Meldung: Zahlen hexadezimal, sonst wie er ist."""
    if isinstance(w, int) and not isinstance(w, bool):
        return "$%x" % w if w >= 0 else str(w)
    return repr(w)


class Assembler:
    def __init__(self, quelle, defines=()):
        self.quelle = os.path.abspath(quelle)
        # -define NAME=WERT: ein Schalter mit Wert (fuer .weak und
        # Ausdruecke); er zaehlt auch fuer #if als definiert. Ein blosses
        # -define NAME bleibt, was es war.
        namen, self.vorgaben = set(), {}
        for d in defines:
            name, gleich, wert = d.partition("=")
            name = name.strip()
            namen.add(name)
            if gleich:
                w = Rechner(zerlegen(wert.strip()), lambda n: None, 0,
                            "-define %s" % d).wert()
                if w is None:
                    raise AsmFehler("-define %s: der Wert muss eine Zahl sein" % d)
                self.vorgaben[name] = w
        self.zeilen = makros_einsetzen(einlesen(self.quelle, namen))
        self.schwach = self._schalter_sammeln()
        self.liste = None          # wird zur Liste, wenn -lst gewuenscht
        self.zeile_jetzt = None
        self.konst = {}         # Name -> Wert (.const, Lesereihenfolge)
        self.konst_erst = {}    # Name -> (Wert, Fundstelle) der ersten .const
        self.marken = {}        # Name -> Adresse (Label, fuer die .sym)
        self.konst_alt = {}     # dasselbe aus dem vorigen Durchgang
        self.marken_alt = {}
        self.anon = []          # Adressen der !: in Reihenfolge
        self.anon_ben = {}      # Name -> [Adressen] fuer !name:
        self.anon_alt = []      # dieselben aus dem vorigen Durchgang -
        self.anon_ben_alt = {}  # nur so kennt !+ sein Ziel beim Setzen
        self.groessen = []      # im Messdurchgang festgelegt
        self.bloecke = []       # (start, bytes, name)
        # 65816: mit welcher Breite (M, X) Spruenge an Labels ankommen.
        # spruenge sammelt sie im laufenden Durchgang, eingang_alt ist,
        # was der vorige daraus gemacht hat (Label -> [(m, x, wo)]).
        # Gemerkt nach dem Label, nicht nach der Adresse: die wandert,
        # solange die Groessen noch nicht feststehen, und dann landet ein
        # Sprung im Messdurchgang am falschen Label.
        self.spruenge = {}
        self.eingang_alt = {}
        # Lange Zweige (.langzweig): Nummern der Befehle, die nicht reichten.
        # Einmal lang, bleibt lang - sonst schaukelten sich die Groessen auf.
        self.lang_nr = set()
        # Sprungtabellen: Label -> die Labels in den .word-Zeilen dahinter.
        # jmp (tabelle,x) kommt an jedem davon an.
        self.tabellen = {}
        self.tabellen_alt = {}
        # Ist das eine Liste, landen die Funde der Moduspruefung dort,
        # statt beim ersten abzubrechen (-alle auf der Kommandozeile).
        self.sammeln = None

    def _modusfehler(self, text, wo):
        if self.sammeln is None:
            raise AsmFehler(text, wo)
        self.sammeln.append("%s: %s" % (wo, text))

    def _schalter_sammeln(self):
        """Die .weak-Schalter vor dem ersten Durchgang - siehe Kopf."""
        schwach = {}
        for z in self.zeilen:
            if not z.text.startswith(".weak"):
                continue
            m = re.match(r'^\.weak\s+(\w+)\s*=\s*(.*)$', z.text)
            if not m:
                raise AsmFehler(".weak braucht Name = Wert", str(z))
            name = m.group(1)
            if name in schwach:
                raise AsmFehler("den Schalter %s gibt es schon" % name, str(z))
            w = Rechner(zerlegen(m.group(2), str(z)),
                        lambda n: self.vorgaben.get(n, schwach.get(n)), 0,
                        str(z)).wert()
            if w is None:
                raise AsmFehler(".weak %s: der Wert muss vorher feststehen "
                                "(Zahl oder ein anderer Schalter)" % name, str(z))
            schwach[name] = w
        return schwach

    # --- Namen nachschlagen ------------------------------------------
    def _hole(self, zaehler, vars_, voll=False):
        """Liefert die Nachschlagefunktion fuer den Rechner.

        `zaehler` sagt, wie viele anonyme Label an dieser Stelle schon
        gesehen wurden - daraus ergibt sich, was !+ und !- meinen.
        `vars_` sind die Schleifenvariablen der umgebenden .for; sie
        gelten vor allem anderen, aber nur innerhalb ihres Blocks.

        `voll` ist der feine, aber entscheidende Unterschied. Ohne ihn
        wird NUR nachgeschlagen, was in DIESEM Durchgang schon definiert
        wurde - und daran haengt die Entscheidung zwischen Zeropage und
        absolut, die Kick Assembler einpassig faellt. Mit `voll` darf
        auch der vorige Durchgang antworten; das braucht nur
        BasicUpstart2, dessen Laenge von der Stellenzahl seiner
        Zieladresse abhaengt und das Kick Assembler ueber mehrere
        Durchgaenge aufloest.
        """
        def hole(name):
            if name.startswith("!"):
                return self._anon_wert(name, zaehler, voll)
            if name in vars_:
                return vars_[name]
            if name in self.konst and self.konst[name] is not None:
                return self.konst[name]
            if name in self.marken:
                return self.marken[name]
            if voll:
                if self.konst_alt.get(name) is not None:
                    return self.konst_alt[name]
                return self.marken_alt.get(name)
            return None
        return hole

    def _anon_wert(self, t, zaehler, voll=False):
        m = re.match(r'!(\w*)([+-]+)$', t)
        if not m:
            raise AsmFehler("unverstaendlicher Verweis %r" % t)
        name, richtung = m.group(1), m.group(2)
        liste = self.anon_ben.get(name, []) if name else self.anon
        alt = self.anon_ben_alt.get(name, []) if name else self.anon_alt
        gesehen = zaehler.get(name, 0)
        n = len(richtung)
        # !+ ist das naechste noch kommende, !- das zuletzt gesehene.
        # Rueckwaerts steht es schon in der Liste dieses Durchgangs;
        # vorwaerts kann nur der vorige Durchgang helfen.
        stelle = gesehen + n - 1 if richtung[0] == "+" else gesehen - n
        if 0 <= stelle < len(liste):
            return liste[stelle]
        if voll and 0 <= stelle < len(alt):
            return alt[stelle]
        if richtung[0] == "+":
            return None                     # kommt erst noch - Messdurchgang
        raise AsmFehler("es gibt kein %s vor dieser Stelle" % t)

    # --- Ausdruecke ---------------------------------------------------
    def rechne(self, text, pc, zaehler, vars_, wo, pflicht=False, voll=False):
        w = Rechner(zerlegen(text, wo), self._hole(zaehler, vars_, voll),
                    pc, wo).wert()
        if w is None and pflicht:
            raise AsmFehler("Wert ist hier noch unbekannt: %r" % text, wo)
        return w

    @staticmethod
    def _teilen(text):
        """An Kommas trennen, aber nicht in Klammern oder Zeichenketten."""
        aus, jetzt, tiefe, in_text = [], [], 0, False
        for z in text:
            if z == '"':
                in_text = not in_text
            if not in_text:
                if z in "([":
                    tiefe += 1
                elif z in ")]":
                    tiefe -= 1
                elif z == "," and tiefe == 0:
                    aus.append("".join(jetzt).strip())
                    jetzt = []
                    continue
            jetzt.append(z)
        if "".join(jetzt).strip():
            aus.append("".join(jetzt).strip())
        return aus

    # --- Adressierungsart bestimmen -----------------------------------
    def adressart(self, mnem, rest, pc, zaehler, vars_, wo, feste=None):
        """Liefert (art, ausdruck_oder_None, wert_oder_None).

        `feste` ist im zweiten Durchgang die im ersten festgelegte Art.
        Sie wird NICHT neu entschieden - siehe der Kasten oben ueber
        Vorwaertsverweise.
        """
        moeglich = BEFEHLE[mnem]
        rest = rest.strip()

        if not rest:
            art = IMP if IMP in moeglich else AKK
            if art not in moeglich:
                raise AsmFehler("%s braucht einen Operanden" % mnem, wo)
            return art, None, None
        if rest.lower() == "a" and AKK in moeglich:
            return AKK, None, None

        if rest.startswith("#"):
            return IMM, rest[1:], None

        if REL in moeglich:
            return REL, rest, None

        # @w / @b erzwingen absolut / Zeropage, wie im 65816-Zweig
        groesse = None
        m = re.match(r'^@([bwBW])\s+(.*)$', rest)
        if m:
            groesse, rest = m.group(1).lower(), m.group(2).strip()

        # (...,x) / (...),y / (...)
        m = re.match(r'^\((.*)\)\s*,\s*[yY]$', rest)
        if m:
            return INDY, m.group(1), None
        m = re.match(r'^\((.*),\s*[xX]\)$', rest)
        if m:
            return INDX, m.group(1), None
        m = re.match(r'^\((.*)\)$', rest)
        if m and IND in moeglich:
            return IND, m.group(1), None

        # ausdruck,x  /  ausdruck,y
        index = None
        m = re.match(r'^(.*),\s*([xXyY])$', rest)
        if m:
            rest, index = m.group(1).strip(), m.group(2).lower()

        if feste is not None:
            # Setzdurchgang: die Art steht fest, der Wert darf voll
            # nachgeschlagen werden.
            return feste, rest, self.rechne(rest, pc, zaehler, vars_, wo,
                                            voll=True)
        wert = self.rechne(rest, pc, zaehler, vars_, wo)

        # Zeropage nur, wenn der Wert JETZT SCHON bekannt ist. Genau so
        # macht es Kick Assembler; wer hier optimiert, bekommt andere
        # Bytes und kann nichts mehr beweisen.
        klein = wert is not None and 0 <= wert <= 0xff
        if groesse:
            art = {None: (ZP, ABS), "x": (ZPX, ABSX),
                   "y": (ZPY, ABSY)}[index]["bw".index(groesse)]
            if art not in moeglich:
                raise AsmFehler("%s kann diese Adressierung nicht" % mnem, wo)
            return art, rest, wert
        if index == "x":
            art = ZPX if (klein and ZPX in moeglich) else ABSX
        elif index == "y":
            art = ZPY if (klein and ZPY in moeglich) else \
                (ABSY if ABSY in moeglich else ZPY)
        else:
            art = ZP if (klein and ZP in moeglich) else ABS
        if art not in moeglich:
            # z. B. ldx $12,y kennt kein ABSY-Gegenstueck in jeder Lage
            for ersatz in (ABS, ABSX, ABSY, ZP, ZPX, ZPY):
                if ersatz in moeglich:
                    art = ersatz
                    break
            else:
                raise AsmFehler("%s kann diese Adressierung nicht" % mnem, wo)
        return art, rest, wert

    # --- Ein Durchgang -------------------------------------------------
    def uebersetzen(self):
        """Messen, bis nichts mehr wandert - dann setzen.

        Zwei Durchgaenge wuerden reichen, gaebe es BasicUpstart2 nicht:
        dessen Laenge haengt an der Stellenzahl seiner Zieladresse, und
        die steht im ersten Durchgang noch nicht fest. Also wird
        gemessen, bis Groessen und Marken stillstehen.

        Das ist NICHT dasselbe wie eine Zeropage-Optimierung ueber
        mehrere Durchgaenge: die Entscheidung zwischen zwei und drei
        Bytes faellt weiterhin nur mit dem, was im LAUFENDEN Durchgang
        schon definiert ist (siehe _hole). Sonst wuerde aus einem
        Vorwaertsverweis nachtraeglich ein Zeropage-Zugriff, und die
        Bytes wichen von Kick Assembler ab.
        """
        vorher = None
        for _ in range(48):
            self._lauf(False)
            eingang = self.spruenge
            jetzt = (list(self.groessen), dict(self.marken), dict(self.konst),
                     {k: [(m, x) for m, x, _, _ in v]
                      for k, v in eingang.items()})
            self.marken_alt = dict(self.marken)
            self.konst_alt = dict(self.konst)
            self.anon_alt = list(self.anon)
            self.anon_ben_alt = {k: list(v) for k, v in self.anon_ben.items()}
            self.eingang_alt = eingang
            self.tabellen_alt = self.tabellen
            if jetzt == vorher:
                break
            vorher = jetzt
        else:
            raise AsmFehler("die Groessen kommen nicht zur Ruhe")
        self._lauf(True)

    def _lauf(self, setzen):
        self.marken, self.konst = {}, {}
        self.konst_erst = {}
        # Schalter gelten von der ersten Zeile an, die Befehlszeile zuletzt
        self.konst.update(self.schwach)
        self.konst.update(self.vorgaben)
        self.anon, self.anon_ben = [], {}
        self.spruenge = {}
        self.tabellen = {}
        if not setzen:
            self.groessen = []
        self.bloecke = []
        z = _Zustand()
        self._block(self.zeilen, 0, len(self.zeilen), z, setzen, {})
        z.abschliessen(self.bloecke)

    def _block(self, zeilen, von, bis, z, zweiter, vars_):
        i = von
        while i < bis:
            zeile = zeilen[i]
            i = self._eine(zeilen, i, bis, z, zweiter, vars_) or i + 1
        return i

    def _ende_der_klammer(self, zeilen, auf, bis):
        """Die passende schliessende Klammer zu der bei `auf` finden."""
        tiefe = 0
        for j in range(auf, bis):
            if zeilen[j].text == "{":
                tiefe += 1
            elif zeilen[j].text == "}":
                tiefe -= 1
                if tiefe == 0:
                    return j
        raise AsmFehler("es fehlt eine schliessende Klammer",
                        str(zeilen[auf]))

    def _eine(self, zeilen, i, bis, z, zweiter, vars_):
        """Eine Zeile abarbeiten. Gibt die naechste Zeilennummer zurueck
        oder None fuer 'einfach weiter'."""
        zeile = zeilen[i]
        t = zeile.text
        wo = str(zeile)
        self.zeile_jetzt = zeile        # fuer die Liste: Datei und Nummer

        if t in ("{", "}"):
            return None

        # --- Label -----------------------------------------------------
        m = re.match(r'^(!?\w*):\s*(.*)$', t)
        if m and (m.group(1) or t.startswith("!")):
            name, rest = m.group(1), m.group(2)
            if name.startswith("!"):
                kurz = name[1:]
                if kurz:
                    self.anon_ben.setdefault(kurz, []).append(z.lpc)
                    z.zaehler[kurz] = z.zaehler.get(kurz, 0) + 1
                else:
                    self.anon.append(z.lpc)
                    z.zaehler[""] = z.zaehler.get("", 0) + 1
            else:
                # Eine Marke zweimal zu vergeben ist immer ein Versehen:
                # der zweite gewinnt, und alle Verweise auf den ersten
                # zeigen stillschweigend woandershin. Im ersten Durchgang
                # wird noch nicht geprueft - da wandern die Adressen
                # naturgemaess noch.
                if (zweiter and name in self.marken
                        and self.marken[name] != z.lpc):
                    raise AsmFehler(
                        "Die Marke %r gibt es schon (bei $%04x). "
                        "Alle Verweise darauf zeigen sonst auf die "
                        "zweite." % (name, self.marken[name]), wo)
                # Dasselbe, wenn schon eine .const so heisst: beim
                # Nachschlagen gewinnt die Konstante, die Marke bleibt
                # still unbenutzt (ATLAS: a_nr, Dateizaehler).
                if zweiter and self.konst.get(name) is not None:
                    raise AsmFehler(
                        "Die Marke %r gibt es schon als .const (= %s). "
                        "Alle Verweise darauf zeigen sonst auf die "
                        "Konstante." % (name, _zahl(self.konst[name])), wo)
                self.marken[name] = z.lpc
                if zweiter and self.liste is not None:
                    self.liste.append(("marke", z.lpc, name, zeile))
            if z.cpu816:
                if name.startswith("!"):
                    kurz = name[1:]
                    schluessel = ("!", kurz, z.zaehler[kurz] - 1)
                else:
                    schluessel = name
                self._label816(z, schluessel, wo)
            if not rest:
                return None
            t = rest

        # --- Der Programmzaehler in alter Schreibweise -------------------
        # `* = $4000` ist dasselbe wie `.pc = $4000`. advengine schreibt
        # ueberall .pc, das Labor unter ultimate77-labor/ die alte Form.
        m = re.match(r'^\*\s*=\s*(.*?)\s*(?:"([^"]*)")?\s*$', t)
        if m:
            z.neuer_block(self.rechne(m.group(1), z.lpc, z.zaehler, vars_,
                                      wo, True, voll=zweiter),
                          m.group(2) or "", self.bloecke)
            z.fall = False
            return None

        # --- Direktiven -------------------------------------------------
        if t.startswith("."):
            return self._direktive(zeilen, i, bis, z, zweiter, vars_, t, wo)

        # --- Der eine Pseudobefehl --------------------------------------
        # Kick Assembler laesst den Doppelpunkt weg oder stehen: die
        # Engine schreibt ":BasicUpstart2(start)", das Labor unter
        # ultimate77-labor/ schreibt "BasicUpstart2(start)". Beides ist
        # dasselbe.
        # Ohne Doppelpunkt sieht das aus wie ein Befehl mit Klammern -
        # `lda (zeiger,x)` passt auf dasselbe Muster. Deshalb zaehlt nur
        # ein Name, den wir wirklich kennen.
        m = re.match(r'^(:?)(\w+)\s*\((.*)\)\s*$', t)
        if m and (m.group(2) == "BasicUpstart2" or m.group(1)):
            if m.group(2) != "BasicUpstart2":
                raise AsmFehler("nur BasicUpstart2 wird unterstuetzt, "
                                "nicht %r" % m.group(2), wo)
            self._basicupstart(m.group(3), z, zweiter, vars_, wo)
            return None

        # --- Befehl -----------------------------------------------------
        m = re.match(r'^([a-zA-Z]{3})\b\s*(.*)$', t)
        if not m:
            raise AsmFehler("verstehe die Zeile nicht: %r" % t, wo)
        mnem = m.group(1).lower()
        if z.cpu816:
            return self._befehl816(mnem, m.group(2), z, zweiter, vars_, wo)
        if mnem not in BEFEHLE:
            raise AsmFehler("unbekannter Befehl %r" % mnem, wo)

        nr = z.befehl_nr
        z.befehl_nr += 1
        feste = self.groessen[nr] if zweiter else None
        art, ausdruck, wert = self.adressart(
            mnem, m.group(2), z.lpc, z.zaehler, vars_, wo, feste)
        if not zweiter:
            self.groessen.append(art)

        opcode = BEFEHLE[mnem].get(art)
        if opcode is None:
            raise AsmFehler("%s kann diese Adressierung nicht" % mnem, wo)
        laenge = LAENGE[art]

        if not zweiter:
            z.vor(laenge)
            return None

        bytes_ = [opcode]
        if art in (IMM, ZP, ZPX, ZPY, INDX, INDY):
            w = int(self.rechne(ausdruck, z.lpc, z.zaehler, vars_, wo,
                                True, True))
            # Ein Byte ist ein Byte. Bis zum 13.09.2026 wurde hier still
            # abgeschnitten, und "lda (zeiger),y" mit einem Zeiger bei
            # $85e5 wurde zu "lda ($e5),y" - der 6502 kennt diese
            # Adressierung nur in der Zeropage, und der Assembler nahm
            # sie trotzdem an. Gefunden beim Mund der Sprechenden: die
            # Engine las durch einen zufaelligen Zeiger und schrieb
            # sogar hinein. Ein Fehler, der nichts meldet, ist der
            # teuerste - also meldet er jetzt.
            if not 0 <= w <= 0xff:
                raise AsmFehler(
                    "%s: $%04x passt nicht in ein Byte. %s"
                    % (mnem, w, "Diese Adressierung gibt es nur in der "
                                "Zeropage ($00-$ff)."
                       if art in (ZP, ZPX, ZPY, INDX, INDY)
                       else "Ein unmittelbarer Wert ist ein Byte."), wo)
            bytes_.append(w & 0xff)
        elif art in (ABS, ABSX, ABSY, IND):
            w = int(self.rechne(ausdruck, z.lpc, z.zaehler, vars_, wo,
                                True, True))
            bytes_ += [w & 0xff, (w >> 8) & 0xff]
        elif art == REL:
            w = int(self.rechne(ausdruck, z.lpc, z.zaehler, vars_, wo,
                                True, True))
            abstand = w - (z.lpc + 2)
            if not -128 <= abstand <= 127:
                raise AsmFehler("Sprung ist %d Bytes weit - zu weit fuer "
                                "einen Zweig" % abstand, wo)
            bytes_.append(abstand & 0xff)
            rel_ziel = w
        if self.liste is not None:
            takte = zyklen(mnem, art)
            if art == REL:
                # Hier ist der Bereich nicht noetig: das Ziel steht
                # fest, also steht auch fest, ob eine Seitengrenze
                # faellt. 2 wenn der Zweig nicht genommen wird, sonst
                # 3 - oder 4 ueber eine Seitengrenze hinweg.
                gleiche_seite = ((z.lpc + 2) & 0xff00) == (rel_ziel & 0xff00)
                takte = (2, 3) if gleiche_seite else (2, 4)
            self.liste.append(("befehl", z.lpc, list(bytes_), takte,
                               self.zeile_jetzt))
        z.setzen(bytes_)
        return None

    # --- 65816 ---------------------------------------------------------
    def _label816(self, z, schluessel, wo):
        """Mit welcher Breite kommt man an diesem Label an?

        Aus dem vorigen Durchgang ist bekannt, welche Spruenge, Zweige
        und Aufrufe hier landen und mit welchen Flags; dazu kommt der
        Code davor, wenn er hineinlaeuft. Sind alle einig, gilt das hier.
        Ist einer unklar oder sind sie uneins, ist es hier unklar. Kommt
        gar nichts an (ein Label, das nur in einer Sprungtabelle steht),
        ist es ebenfalls unklar - dort muss eine Erklaerung stehen.
        """
        # Spruenge von weiter oben kennt schon dieser Durchgang; die von
        # weiter unten (Schleifen) nur der vorige.
        ankommen = [(m, x, w) for m, x, w, _ in
                    self.spruenge.get(schluessel, [])]
        ankommen += [(m, x, w) for m, x, w, nr in
                     self.eingang_alt.get(schluessel, [])
                     if nr >= z.befehl_nr]
        if z.fall:
            ankommen.append((z.m16, z.x16, z.letzter or wo))
        z.label_offen = ankommen
        z.letztes_label = (schluessel, ankommen)
        z.stapel = []                   # wer hier ankommt, hat seinen eigenen
        z.fall = True
        z.tabelle = schluessel
        z.m16 = _einig(a[0] for a in ankommen)
        z.x16 = _einig(a[1] for a in ankommen)

    @staticmethod
    def _sprungziel(text, z):
        """Das Label, auf das ein Sprung zeigt, als Schluessel - wie in
        _label816: ein Name oder ("!", name, laufende Nummer)."""
        if re.match(r'^[A-Za-z_]\w*$', text):
            return text
        m = re.match(r'^!(\w*)([+-]+)$', text)
        if not m:
            return None
        name, richtung = m.group(1), m.group(2)
        gesehen = z.zaehler.get(name, 0)
        n = len(richtung)
        stelle = gesehen + n - 1 if richtung[0] == "+" else gesehen - n
        return ("!", name, stelle) if stelle >= 0 else None

    def _dp(self, w, z, mnem, wo):
        """Eine Adresse in der direkten Seite als Byte."""
        aus = w - z.dpage
        if not 0 <= aus <= 0xff:
            raise AsmFehler("%s: $%04x liegt nicht in der direkten Seite "
                            "($%04x-$%04x)" % (mnem, w, z.dpage,
                                               z.dpage + 0xff), wo)
        return aus

    def adressart816(self, mnem, rest, z, vars_, wo, feste=None):
        """Wie adressart, fuer den 65816. Liefert (art, ausdruck).

        Direkte Seite nur, wenn der Wert JETZT schon bekannt ist und in
        den 256 Bytes ab .dpage liegt; lang, wenn er jetzt schon bekannt
        ist und ueber $ffff liegt. Ein Vorwaertsverweis wird absolut -
        dieselbe Regel wie oben, und wer auf eine lange Adresse vorwaerts
        verweist, bekommt beim Setzen einen Fehler statt abgeschnittener
        Bytes (oder schreibt @l davor).
        """
        moeglich = BEFEHLE816[mnem]
        rest = rest.strip()
        if not rest:
            for art in (IMP, AKK):
                if art in moeglich:
                    return art, None
            raise AsmFehler("%s braucht einen Operanden" % mnem, wo)
        if rest.lower() == "a" and AKK in moeglich:
            return AKK, None
        if rest.startswith("#"):
            if IMM not in moeglich:
                raise AsmFehler("%s kennt keinen unmittelbaren Wert" % mnem, wo)
            return IMM, rest[1:]
        for art in (BLK, REL, RELL):
            if art in moeglich:
                return art, rest

        groesse = None
        m = re.match(r'^@([bwlBWL])\s+(.*)$', rest)
        if m:
            groesse, rest = m.group(1).lower(), m.group(2).strip()

        def nur(art, ausdruck):
            if art not in moeglich:
                raise AsmFehler("%s kann diese Adressierung nicht" % mnem, wo)
            return art, ausdruck

        m = re.match(r'^\[(.*)\]\s*,\s*[yY]$', rest)
        if m:
            return nur(DPINDLY, m.group(1))
        m = re.match(r'^\[(.*)\]$', rest)
        if m:
            return nur(ABSINDL if ABSINDL in moeglich else DPINDL, m.group(1))
        m = re.match(r'^\((.*),\s*[sS]\)\s*,\s*[yY]$', rest)
        if m:
            return nur(SRIY, m.group(1))
        m = re.match(r'^\((.*)\)\s*,\s*[yY]$', rest)
        if m:
            return nur(INDY, m.group(1))
        m = re.match(r'^\((.*),\s*[xX]\)$', rest)
        if m:
            return nur(ABSINDX if ABSINDX in moeglich else INDX, m.group(1))
        m = re.match(r'^\((.*)\)$', rest)
        if m:
            return nur(IND if IND in moeglich else DPIND, m.group(1))

        index = None
        m = re.match(r'^(.*),\s*([xXyYsS])$', rest)
        if m:
            rest, index = m.group(1).strip(), m.group(2).lower()
        if index == "s":
            return nur(SR, rest)
        if feste is not None:
            return feste, rest

        reihe = {None: (ZP, ABS, ABSL), "x": (ZPX, ABSX, ABSLX),
                 "y": (ZPY, ABSY, None)}[index]
        if groesse:
            art = reihe["bwl".index(groesse)]
            if art is None or art not in moeglich:
                raise AsmFehler("%s kann diese Adressierung nicht" % mnem, wo)
            return art, rest
        wert = self.rechne(rest, z.lpc, z.zaehler, vars_, wo)
        if wert is not None and 0 <= wert - z.dpage <= 0xff:
            wahl = (reihe[0], reihe[1], reihe[2])
        elif wert is not None and wert > 0xffff:
            wahl = (reihe[2],)
            # jsr kennt keine lange Form: in derselben Bank ist es absolut
            # (bis zum 06.11.2026 ein Fehler). jmp nicht - das wird jml.
            if mnem == "jsr" and (int(wert) >> 16) == (z.lpc >> 16):
                wahl = (reihe[1],)
            # .databank: eine Adresse in der Datenbank ist absolut - fuer
            # Befehle, die eine absolute Form haben (jsl/jml bleiben lang)
            elif (z.databank and mnem not in ("jmp", "jsr", "pea")
                    and reihe[1] in moeglich
                    and (int(wert) >> 16) == z.databank):
                wahl = (reihe[1],)
        else:
            wahl = (reihe[1], reihe[2])
        for art in wahl:
            if art is not None and art in moeglich:
                return art, rest
        raise AsmFehler("%s kann diese Adressierung nicht" % mnem, wo)

    def _imm_laenge(self, mnem, z, zweiter, wo):
        breite = IMM_BREITE[mnem]
        if breite == 1:
            return 1
        flag = z.m16 if breite == "m" else z.x16
        if flag is None or flag is OFFEN:
            if zweiter:
                woher = ""
                if z.letztes_label:
                    name, ank = z.letztes_label
                    feld = 0 if breite == "m" else 1
                    zeig = lambda w: {True: "16", False: "8", None: "?"}.get(w, "nichts")
                    if isinstance(name, tuple):
                        name = "!%s:" % name[1]
                    woher = (" Zuletzt %s, angekommen von: %s." % (
                        name, ", ".join("%s (%s)" % (a[2], zeig(a[feld]))
                                        for a in ank) or "nirgends"))
                self._modusfehler(
                    "%s #...: die Breite des %s ist hier unklar - Spruenge "
                    "kommen verschieden an, oder das Label steht nur in "
                    "einer Tabelle. rep/sep oder %s davor setzen.%s"
                    % (mnem, "Akkus" if breite == "m" else "Indexregisters",
                       ".as/.al" if breite == "m" else ".xs/.xl", woher), wo)
            return 1                        # erst einmal 8
        return 2 if flag else 1

    def _befehl816(self, mnem, rest, z, zweiter, vars_, wo):
        if mnem not in BEFEHLE816:
            raise AsmFehler("unbekannter Befehl %r" % mnem, wo)
        nr = z.befehl_nr
        z.befehl_nr += 1
        feste = self.groessen[nr][0] if zweiter else None
        art, ausdruck = self.adressart816(mnem, rest, z, vars_, wo, feste)
        opcode = BEFEHLE816[mnem][art]
        laenge = LAENGE[art]
        if art == IMM:
            laenge = 1 + self._imm_laenge(mnem, z, zweiter, wo)
        # .langzweig: reicht ein Zweig nicht, wird er umgedreht und ein brl
        # dahinter gesetzt (bra wird gleich brl) - nur, wo es so dasteht
        lang = False
        if art == REL and z.langzweig:
            if nr not in self.lang_nr and not zweiter:
                ziel_w = self.rechne(ausdruck, z.lpc, z.zaehler, vars_, wo,
                                     False, True)
                if ziel_w is not None and not -128 <= int(ziel_w) - (z.lpc + 2) <= 127:
                    self.lang_nr.add(nr)
            if nr in self.lang_nr:
                lang = True
                laenge = 3 if mnem == "bra" else 5

        # tax/tay mit 8-Bit-Akku und 16-Bit-Index nehmen B mit
        if (mnem in ("tax", "tay") and z.m16 is False and z.x16 is True
                and not z.mitb and zweiter):
            self._modusfehler(
                "%s mit 8-Bit-Akku und 16-Bit-Index uebertraegt auch das "
                "obere Akkubyte B. Gewollt? Dann .mitb davor." % mnem, wo)
        z.mitb = False
        z.label_offen = None

        def wert(pflicht=True):
            return self.rechne(ausdruck, z.lpc, z.zaehler, vars_, wo,
                               pflicht, True)

        # Wo ein Sprung ankommt, und mit welcher Breite. Nur ein Label als
        # Ziel zaehlt (jmp ziel, bne !+), keine Rechnung wie jmp ziel+3.
        if mnem in SPRUNG_816 and art in (ABS, ABSL, REL, RELL):
            ziel = self._sprungziel(ausdruck.strip(), z)
            if ziel is not None:
                self.spruenge.setdefault(ziel, []).append(
                    (z.m16, z.x16, wo, nr))
        if mnem in ("jmp", "jsr") and art == ABSINDX:
            tab = ausdruck.strip()
            if tab.startswith("!"):
                tab = self._sprungziel(tab, z)  # jmp (!tafel+,x)
            for ziel in self.tabellen.get(tab, self.tabellen_alt.get(tab, [])):
                self.spruenge.setdefault(ziel, []).append(
                    (z.m16, z.x16, wo, nr))
        # Eine Sprungtabelle, indiziert gelesen (lda tabelle,x / tabelle+1,x):
        # der RTS-Trick - das Ziel wird mit pha / rts angesprungen, also mit
        # der Breite, die beim naechsten rts gilt
        # (auch lang gelesen, lda @l tabelle,x: so liest der Abspieler von
        # TAKTSTOCK seit 08.10.2026, damit er auch aus dem System-ROM laeuft)
        if mnem == "lda" and art in (ABSX, ABSY, ABSLX):
            m_ = re.match(r'^(?:@[bwl]\s*)?([A-Za-z_]\w*)\s*(\+\s*1)?$', ausdruck.strip())
            tab = m_.group(1) if m_ else None
            if self.tabellen.get(tab, self.tabellen_alt.get(tab)):
                z.rts_tabelle = tab
        elif mnem in ("rts", "rtl") and z.rts_tabelle:
            tab = z.rts_tabelle
            z.rts_tabelle = None
            for ziel in self.tabellen.get(tab, self.tabellen_alt.get(tab, [])):
                self.spruenge.setdefault(ziel, []).append(
                    (z.m16, z.x16, wo, nr))
        elif mnem in ("jmp", "jml", "bra", "brl"):
            z.rts_tabelle = None
        pc = z.lpc

        if not zweiter:
            self.groessen.append((art, laenge))
            bytes_ = None
        else:
            if self.groessen[nr][1] != laenge:
                raise AsmFehler("%s: %d Bytes beim Setzen, %d beim Messen - "
                                "der Modus hat sich verschoben"
                                % (mnem, laenge, self.groessen[nr][1]), wo)
            bytes_ = [opcode]
            if art == IMM:
                w = int(wert())
                if laenge == 2:
                    if not -0x80 <= w <= 0xff:
                        raise AsmFehler("%s: $%x passt nicht in ein Byte"
                                        % (mnem, w), wo)
                    bytes_.append(w & 0xff)
                else:
                    if not -0x8000 <= w <= 0xffff:
                        raise AsmFehler("%s: $%x passt nicht in 16 Bit"
                                        % (mnem, w), wo)
                    bytes_ += [w & 0xff, (w >> 8) & 0xff]
            elif art in (ZP, ZPX, ZPY, INDX, INDY, DPIND, DPINDL, DPINDLY):
                bytes_.append(self._dp(int(wert()), z, mnem, wo))
            elif art in (SR, SRIY):
                w = int(wert())
                if not 0 <= w <= 0xff:
                    raise AsmFehler("%s: Stapelabstand $%x zu gross"
                                    % (mnem, w), wo)
                bytes_.append(w)
            elif art in (ABS, ABSX, ABSY, IND, ABSINDX, ABSINDL):
                w = int(wert())
                gross = re.match(r'^\s*@[wW]\s', rest) is not None
                if mnem in ("jmp", "jsr") and art in (ABS, ABSINDX):
                    if (w >> 16) != (pc >> 16):
                        raise AsmFehler("%s: $%x liegt in einer anderen Bank"
                                        % (mnem, w), wo)
                elif (z.databank and mnem != "pea" and not gross
                        and art in (ABS, ABSX, ABSY) and (w >> 16) == z.databank):
                    pass                    # in der Datenbank: absolut ist richtig
                elif w > 0xffff and not gross:
                    raise AsmFehler(
                        "%s: $%x ist eine lange Adresse, hier aber absolut "
                        "(Vorwaertsverweis?). Vorher festlegen oder @l "
                        "davor." % (mnem, w), wo)
                elif (z.databank and mnem != "pea" and not gross
                        and art in (ABS, ABSX, ABSY)):
                    # Bank 0 oder die Datenbank? 64tass nimmt still Bank 0
                    raise AsmFehler(
                        "%s: $%x - die Datenbank ist $%02x. Gemeint Bank 0: "
                        "@l davor; gemeint die Datenbank: @w davor."
                        % (mnem, w, z.databank), wo)
                bytes_ += [w & 0xff, (w >> 8) & 0xff]
            elif art in (ABSL, ABSLX):
                w = int(wert())
                bytes_ += [w & 0xff, (w >> 8) & 0xff, (w >> 16) & 0xff]
            elif art == REL and lang:
                w = int(wert())
                if mnem == "bra":
                    abstand = w - (pc + 3)
                    bytes_ = [0x82, abstand & 0xff, (abstand >> 8) & 0xff]
                else:
                    gegen = {"bcc": "bcs", "bcs": "bcc", "beq": "bne", "bne": "beq",
                             "bmi": "bpl", "bpl": "bmi", "bvc": "bvs", "bvs": "bvc"}
                    abstand = w - (pc + 5)
                    bytes_ = [BEFEHLE816[gegen[mnem]][REL], 3, 0x82,
                              abstand & 0xff, (abstand >> 8) & 0xff]
            elif art == REL:
                w = int(wert())
                abstand = w - (pc + 2)
                if not -128 <= abstand <= 127:
                    self._modusfehler("Sprung ist %d Bytes weit - zu weit "
                                      "fuer einen Zweig" % abstand, wo)
                bytes_.append(abstand & 0xff)
            elif art == RELL:
                w = int(wert())
                abstand = w - (pc + 3)
                if not -0x8000 <= abstand <= 0x7fff:
                    raise AsmFehler("%s: %d Bytes weit - zu weit"
                                    % (mnem, abstand), wo)
                bytes_ += [abstand & 0xff, (abstand >> 8) & 0xff]
            elif art == BLK:
                teile = self._teilen(ausdruck)
                if len(teile) != 2:
                    raise AsmFehler("%s braucht Quelle, Ziel" % mnem, wo)
                banken = []
                for teil in teile:
                    w = int(self.rechne(teil.lstrip("#"), pc, z.zaehler,
                                        vars_, wo, True, True))
                    banken.append(w & 0xff if w <= 0xff else (w >> 16) & 0xff)
                bytes_ += [banken[1], banken[0]]

        # Was der Befehl an den Flags aendert
        if mnem in ("rep", "sep"):
            w = wert(False)
            if w is None:
                z.m16 = z.x16 = OFFEN       # Messdurchgang: Wert kommt noch
            else:
                if int(w) & 0x20:
                    z.m16 = mnem == "rep"
                if int(w) & 0x10:
                    z.x16 = mnem == "rep"
        elif mnem == "php":
            z.stapel.append((z.m16, z.x16))
        elif mnem == "plp":
            # php ... plp ohne Label dazwischen (06.11.2026): es kommt die
            # Breite von vor dem php zurueck. Sonst ist sie unklar - und wie
            # bis dahin bei jedem plp. Der SCUMM-Motor rettet so das Carry
            # ueber ein jsr; ohne das war jede Schleife darum herum unklar.
            oben = z.stapel.pop() if z.stapel else None
            if isinstance(oben, tuple):
                z.m16, z.x16 = oben
            else:
                z.m16 = z.x16 = None
                z.stapel = []
        elif mnem in STAPEL_REIN:
            z.stapel.append(mnem)
        elif mnem in STAPEL_RAUS and z.stapel:
            z.stapel.pop()
        z.fall = mnem not in UNBEDINGT
        z.letzter = wo

        if not zweiter:
            z.vor(laenge)
            return None
        if self.liste is not None:
            self.liste.append(("befehl", pc, list(bytes_), (0, 0),
                               self.zeile_jetzt))
        z.setzen(bytes_)
        return None

    def _basicupstart(self, ausdruck, z, zweiter, vars_, wo):
        """Die BASIC-Zeile `10 SYS <adresse>`, die jedes PRG startet.

        Aufbau: Zeiger auf die naechste Zeile (2), Zeilennummer 10 (2),
        das SYS-Zeichen $9e, die Adresse als Ziffern, ein Null-Byte
        fuer das Zeilenende und zwei Null-Bytes fuer das Programmende.
        Bei vierstelliger Adresse sind das 12 Bytes, bei fuenfstelliger
        13.

        WAS DANACH KOMMT, FAENGT IMMER BEI $080e AN. Das ist keine
        Willkuer, sondern was Kick Assembler tut - nachgemessen am
        28.08.2026 mit -showmem:

            vierstellig:  $0801-$080c Basic,  dann $080e Programm
            fuenfstellig: $0801-$080d Basic,  dann $080e Programm

        Bei vier Stellen bleibt also ein ungenutztes Byte bei $080d.
        Der Grund ist klug: so liegt der Programmanfang FEST, egal ob
        die SYS-Zahl vier oder fuenf Stellen hat - und damit gibt es
        die Zwickmuehle gar nicht erst, in der die Laenge der Zeile von
        einer Adresse abhaengt, die von der Laenge der Zeile abhaengt.

        Bis zum 28.08.2026 setzte diese Fassung direkt hinter der Zeile
        fort, also bei $080d. Alles war dadurch um ein Byte verschoben,
        und SYS zeigte auf 2061 statt 2062. Aufgefallen ist es erst,
        als das Labor mit beiden Assemblern gegengeprueft wurde -
        advengine selbst baut ein Modul und hat gar keine BASIC-Zeile.
        """
        # Der Pseudobefehl setzt den Zaehler selbst auf $0801. Die Engine
        # schreibt vorher ohnehin `.pc = $0801`, das Labor unter
        # ultimate77-labor/ nicht - dort ist BasicUpstart2 die erste
        # Zeile ueberhaupt. Ein leerer Block davor faellt weg.
        if z.start is None or z.pc != 0x0801:
            z.neuer_block(0x0801, "Basic Upstart", self.bloecke)
        adr = self.rechne(ausdruck, z.lpc, z.zaehler, vars_, wo, voll=True)
        if adr is None:
            adr = 4096            # erster Durchgang: vierstellig raten
        ziffern = str(adr)
        zeiger = z.lpc + 6 + len(ziffern)
        roh = ([zeiger & 0xff, (zeiger >> 8) & 0xff, 0x0a, 0x00, 0x9e]
               + [ord(c) for c in ziffern] + [0x00, 0x00, 0x00])
        if zweiter:
            z.setzen(roh)
        else:
            z.vor(len(roh))
        # Und weiter bei $080e - siehe oben.
        z.neuer_block(0x080e, "Basic End", self.bloecke)

    def _direktive(self, zeilen, i, bis, z, zweiter, vars_, t, wo):
        kopf = t.split(None, 1)
        d = kopf[0].lower()
        rest = kopf[1].strip() if len(kopf) > 1 else ""

        def rechne(text, pflicht=True):
            # Im Setzdurchgang darf der vorige Durchgang antworten -
            # sonst waeren alle Vorwaertsverweise unbekannt.
            return self.rechne(text, z.lpc, z.zaehler, vars_, wo, pflicht,
                               voll=zweiter)

        # --- 65816 ----------------------------------------------------
        if d == ".cpu":
            name = rest.strip('"').lower()
            if name not in ("6502", "65816"):
                raise AsmFehler(".cpu kennt nur \"6502\" und \"65816\"", wo)
            z.cpu816 = name == "65816"
            z.m16 = z.x16 = False           # so startet der Prozessor
            return None
        if d in (".as", ".al", ".xs", ".xl"):
            if not z.cpu816:
                raise AsmFehler("%s gibt es nur mit .cpu \"65816\"" % d, wo)
            breit = d[2] == "l"
            feld = 0 if d[1] == "a" else 1
            if zweiter and z.label_offen:
                for a in z.label_offen:
                    if a[feld] in (True, False) and a[feld] != breit:
                        self._modusfehler(
                            "%s, aber %s kommt mit %d-Bit-%s hier an"
                            % (d, a[2], 16 if a[feld] else 8,
                               "Akku" if feld == 0 else "Index"), wo)
            if feld == 0:
                z.m16 = breit
            else:
                z.x16 = breit
            return None
        if d == ".mitb":
            z.mitb = True
            return None
        if d in (".langzweig", ".kurzzweig"):
            z.langzweig = d == ".langzweig"
            return None
        if d == ".dpage":
            # Wie bei .virtual darf der Wert weiter unten festgelegt sein
            # (die Ton-Bank des SCUMM-Motors bindet die Namen des Motors erst
            # am Ende ein); beim Messen gilt dann der vorige Durchgang.
            w = self.rechne(rest, z.lpc, z.zaehler, vars_, wo, zweiter, True)
            z.dpage = int(w) if w is not None else 0
            return None
        if d == ".databank":
            if not z.cpu816:
                raise AsmFehler(".databank gibt es nur mit .cpu \"65816\"", wo)
            z.databank = int(rechne(rest)) & 0xff
            return None
        if d == ".weak":
            return None                     # schon vor dem ersten Durchgang gelesen
        if d == ".virtual":
            # Wie .pseudopc, nur ohne Bytes: die Label bekommen ihre
            # Adressen, und danach geht es an der alten Stelle weiter.
            auf = i + 1
            if auf >= bis or zeilen[auf].text != "{":
                raise AsmFehler(".virtual braucht einen Block", wo)
            zu = self._ende_der_klammer(zeilen, auf, bis)
            alt = (z.pc, z.lpc, z.virtuell)
            # Die Anfangsadresse darf weiter unten festgelegt sein: der
            # SCUMM-Motor haengt seine Zustandsbloecke so aneinander
            # (eingabe.asm beginnt, wo verben.asm endet, und steht vorn).
            # Beim Messen gilt dann der vorige Durchgang, im allerersten 0 -
            # gemessen wird ohnehin, bis nichts mehr wandert. Bytes
            # entstehen hier keine, also verschiebt sich auch nichts.
            anfang = self.rechne(rest.rstrip("{").strip(), z.lpc, z.zaehler,
                                 vars_, wo, zweiter, True)
            z.lpc = anfang if anfang is not None else 0
            z.virtuell = True
            # Die Label darin sind Felder, kein Code: was sie fuer die
            # Moduspruefung bedeuten (an einem Label ohne Ankunft ist die
            # Breite offen), gilt nicht fuer den Code danach. Der macht
            # weiter, wie er vor dem Block war - so wie bei 64tass.
            fluss = (z.m16, z.x16, z.fall, z.label_offen, z.letztes_label,
                     z.tabelle, z.rts_tabelle, z.mitb, z.letzter)
            self._block(zeilen, auf + 1, zu, z, zweiter, vars_)
            z.pc, z.lpc, z.virtuell = alt
            (z.m16, z.x16, z.fall, z.label_offen, z.letztes_label,
             z.tabelle, z.rts_tabelle, z.mitb, z.letzter) = fluss
            return zu + 1
        if d == ".encoding":
            name = rest.strip('"').lower()
            if name not in ("latin1", "screencode_mixed"):
                raise AsmFehler(".encoding kennt nur \"latin1\" und "
                                "\"screencode_mixed\"", wo)
            z.latin1 = name == "latin1"
            return None
        if d in (".byte", ".word", ".long", ".fill", ".text", ".import"):
            z.fall = False                  # Daten sind kein Code
            z.label_offen = None
            if d == ".word" and z.cpu816 and z.tabelle is not None:
                for x in self._teilen(rest):
                    # name, oder name-1 fuer den RTS-Trick (pha / rts), auch
                    # nur das untere Wort davon: <>name-1 aus 64tass wird
                    # beim Umsetzen ((name-1) & $ffff)
                    x = x.strip()
                    w_ = re.match(r'^\(\((.*)\)\s*&\s*\$ffff\)$', x, re.I)
                    if w_:
                        x = w_.group(1).strip()
                    m_ = re.match(r'^([A-Za-z_]\w*)\s*(-\s*1)?$', x)
                    # Seit 06.11.2026 auch mit anonymen Labels: eine Tafel
                    # !tafel: .word !p0+, !p1+ hinter jmp (!tafel+,x) - so
                    # verteilt der SCUMM-Motor seine Unterbefehle
                    a_ = re.match(r'^(![A-Za-z_]\w*[+-]+)\s*(?:&\s*\$ffff)?$', x, re.I)
                    if m_ and isinstance(z.tabelle, str):
                        self.tabellen.setdefault(z.tabelle, []).append(
                            m_.group(1))
                    elif a_ and isinstance(z.tabelle, tuple):
                        ziel = self._sprungziel(a_.group(1), z)
                        if ziel is not None:
                            self.tabellen.setdefault(z.tabelle, []).append(ziel)
            elif z.cpu816:
                z.tabelle = None

        if d in (".const", ".var"):
            # .var ist bei Kick Assembler eine veraenderliche Groesse.
            # Weil hier ohnehin in Lesereihenfolge zugewiesen wird, ist
            # der Unterschied zu .const nur, dass ein zweites .var den
            # Wert ueberschreiben darf - und das tut ein Wörterbuch von
            # selbst. advengine benutzt nur .const; .var kommt aus dem
            # Labor unter ultimate77-labor/.
            m = re.match(r'^(\w+)\s*=\s*(.*)$', rest)
            if not m:
                raise AsmFehler("%s braucht Name = Wert" % d, wo)
            # Im Messdurchgang darf ein Wert noch fehlen (er haengt dann
            # an einem Label weiter unten); im Setzdurchgang nicht mehr.
            # Die Gegenprobe zur Marke gleichen Namens (siehe oben im
            # Label-Zweig): die Konstante gewinnt bei allen Verweisen.
            if zweiter and m.group(1) in self.marken:
                raise AsmFehler(
                    "Die Konstante %r gibt es schon als Marke (bei $%04x). "
                    "Alle Verweise darauf zeigen sonst auf die "
                    "Konstante." % (m.group(1), self.marken[m.group(1)]), wo)
            name, wert = m.group(1), rechne(m.group(2), pflicht=zweiter)
            # Zweimal .const mit verschiedenen Werten ist ein Versehen:
            # alles oberhalb der zweiten Zeile sieht den ersten Wert,
            # alles darunter den zweiten, und keiner merkt es (NORDLICHT
            # 1.0: PFO_UHR als Mikrosekundenuhr und als Echtzeituhr).
            # Derselbe Wert zweimal ist harmlos und darf bleiben. Erst im
            # Setzdurchgang, wenn jeder Wert feststeht; .var darf
            # ueberschreiben, dafuer ist es da.
            if d == ".const":
                erst = self.konst_erst.get(name)
                if zweiter and erst is not None and erst[0] != wert:
                    raise AsmFehler(
                        "Die Konstante %r gibt es schon (= %s, bei %s), "
                        "hier = %s. Bis hierher gilt der erste Wert, "
                        "danach der zweite." % (
                            name, _zahl(erst[0]), erst[1], _zahl(wert)), wo)
                if erst is None:
                    self.konst_erst[name] = (wert, wo)
            self.konst[name] = wert
            return None

        if d == ".pc":
            m = re.match(r'^=\s*(.*?)\s*(?:"([^"]*)")?\s*$', rest)
            if not m:
                raise AsmFehler(".pc braucht = Adresse", wo)
            z.neuer_block(rechne(m.group(1)), m.group(2) or "", self.bloecke)
            z.fall = False
            return None

        if d == ".pseudopc":
            auf = i + 1
            if auf >= bis or zeilen[auf].text != "{":
                raise AsmFehler(".pseudopc braucht einen Block", wo)
            zu = self._ende_der_klammer(zeilen, auf, bis)
            z.lpc = rechne(rest.rstrip("{").strip())
            self._block(zeilen, auf + 1, zu, z, zweiter, vars_)
            # Innerhalb des Blocks laufen beide Zaehler mit, nur von
            # verschiedenen Anfaengen. Danach zaehlt wieder die Stelle,
            # an der die Bytes wirklich liegen.
            z.lpc = z.pc
            return zu + 1

        if d == ".if":
            auf = i + 1
            if auf >= bis or zeilen[auf].text != "{":
                raise AsmFehler(".if braucht einen Block", wo)
            zu = self._ende_der_klammer(zeilen, auf, bis)
            wahr = bool(rechne(rest.strip().rstrip("{").strip()))

            # Ein else-Zweig ist erlaubt. Die Vorverarbeitung hat "}
            # else {" da schon in drei Zeilen zerlegt, deshalb wird
            # hinter der schliessenden Klammer nachgesehen.
            #
            # (28.08.2026 nachgeruestet. advengine selbst braucht es
            # nicht; ein abgerollter Rumpf, der je Durchgang das eine
            # ODER das andere erzeugt, schon - polygon.asm im Labor
            # rechnet so die acht Ecken eines Wuerfels aus.)
            sonst_auf = sonst_zu = None
            if (zu + 2 < bis and zeilen[zu + 1].text == "else"
                    and zeilen[zu + 2].text == "{"):
                sonst_auf = zu + 2
                sonst_zu = self._ende_der_klammer(zeilen, sonst_auf, bis)

            if wahr:
                self._block(zeilen, auf + 1, zu, z, zweiter, vars_)
            elif sonst_auf is not None:
                self._block(zeilen, sonst_auf + 1, sonst_zu, z, zweiter,
                            vars_)
            return (sonst_zu + 1) if sonst_zu is not None else (zu + 1)

        if d == ".for":
            auf = i + 1
            if auf >= bis or zeilen[auf].text != "{":
                raise AsmFehler(".for braucht einen Block", wo)
            zu = self._ende_der_klammer(zeilen, auf, bis)
            m = re.match(r'^\(\s*var\s+(\w+)\s*=\s*(.*?)\s*;\s*\1\s*'
                         r'(<=|<)\s*(.*?)\s*;\s*\1\+\+\s*\)\s*\{?$', rest)
            if not m:
                raise AsmFehler("nur die Form "
                                ".for (var i = A; i < B; i++) wird "
                                "unterstuetzt: %r" % rest, wo)
            name, start, vgl, ende = m.groups()
            a, b = rechne(start), rechne(ende)
            k = a
            while (k < b) if vgl == "<" else (k <= b):
                tiefer = dict(vars_)
                tiefer[name] = k
                self._block(zeilen, auf + 1, zu, z, zweiter, tiefer)
                k += 1
            return zu + 1

        if d == ".errorif":
            teile = self._teilen(rest)
            if zweiter and rechne(teile[0]):
                text = teile[1].strip('"') if len(teile) > 1 else "Fehler"
                raise AsmFehler(text, wo)
            return None

        if d == ".text":
            # Nachgemessen: "AbZ 09" wird zu 41 02 5a 20 30 39. Kleine
            # Buchstaben werden also zu 1..26, alles andere bleibt, wie
            # es ist - das sind die Bildschirmcodes des gemischten
            # Zeichensatzes.
            aus = []
            for stueck in self._teilen(rest):
                if stueck.startswith('"') and stueck.endswith('"'):
                    for c in stueck[1:-1]:
                        if z.latin1:
                            if ord(c) > 0xff:
                                raise AsmFehler("%r gibt es in Latin-1 nicht"
                                                % c, wo)
                            aus.append(ord(c))
                            continue
                        aus.append((ord(c) - 96) if "a" <= c <= "z"
                                   else ord(c) & 0xff)
                else:
                    aus.append(int(rechne(stueck, pflicht=zweiter) or 0) & 0xff)
            if zweiter:
                z.setzen(aus)
            else:
                z.vor(len(aus))
            return None

        if d in (".byte", ".word", ".long"):
            if d == ".long" and not z.cpu816:
                raise AsmFehler(".long gibt es nur mit .cpu \"65816\"", wo)
            werte = [rechne(x, pflicht=zweiter) for x in self._teilen(rest)]
            breit = {".byte": 1, ".word": 2, ".long": 3}[d]
            if not zweiter:
                z.vor(breit * len(werte))
            else:
                aus = []
                for w in werte:
                    w = int(w)          # Kick Assembler schneidet ab
                    aus.append(w & 0xff)
                    if breit >= 2:
                        aus.append((w >> 8) & 0xff)
                    if breit == 3:
                        aus.append((w >> 16) & 0xff)
                z.setzen(aus)
            return None

        if d == ".fill":
            # `.fill n, ausdruck` bindet `i` an den Zaehler und rechnet
            # den Ausdruck je Element NEU. Nachgemessen: `.fill 5, i`
            # ergibt 00 01 02 03 04. advengine fuellt zwar nur mit
            # Konstanten, wo das keinen Unterschied macht - aber einmal
            # falsch gebaut, faellt es erst auf, wenn es jemand anders
            # benutzt (das Labor tut es: `.fill 25, <($0400 + i*40)`).
            teile = self._teilen(rest)
            n = int(rechne(teile[0]))
            if not zweiter:
                z.vor(n)
            elif len(teile) < 2:
                z.setzen([0] * n)
            else:
                aus = []
                for k in range(n):
                    tiefer = dict(vars_)
                    tiefer["i"] = k
                    aus.append(int(self.rechne(teile[1], z.lpc, z.zaehler,
                                               tiefer, wo, True, True)) & 0xff)
                z.setzen(aus)
            return None

        if d == ".import":
            m = re.match(r'^binary\s+"([^"]+)"$', rest)
            if not m:
                raise AsmFehler("nur .import binary wird hier noch "
                                "erwartet: %r" % rest, wo)
            weg = _finden(m.group(1), os.path.dirname(zeilen[i].datei))
            roh = open(weg, "rb").read()
            if not zweiter:
                z.vor(len(roh))
            else:
                z.setzen(list(roh))
            return None

        raise AsmFehler("unbekannte Anweisung %r - dieser Assembler kennt "
                        "nur die Teilmenge, die advengine benutzt" % d, wo)


class _Zustand:
    """Programmzaehler und die entstehenden Speicherbloecke.

    `pc` ist die Stelle, an der die Bytes wirklich landen, `lpc` die,
    unter der die Label sie sehen. Beide sind gleich - ausser in einem
    .pseudopc-Block, wo Code an eine Stelle geschrieben wird, an der er
    nicht laeuft (der Bankumschalter, der spaeter im Stapelbereich
    ausgefuehrt wird).
    """

    def __init__(self):
        self.pc = 0
        self.lpc = 0
        self.daten = []
        self.start = None
        self.name = ""
        # 65816 (.cpu "65816"). m16/x16: True 16 Bit, False 8 Bit, None
        # unklar. fall: laeuft die Zeile davor in die naechste hinein?
        # label_offen: wie man an das Label eben gekommen ist - bis zum
        # ersten Befehl danach, fuer die Pruefung von .as/.al/.xs/.xl.
        self.cpu816 = False
        self.m16 = self.x16 = False
        self.dpage = 0
        self.fall = True
        self.label_offen = None
        self.mitb = False
        self.latin1 = False
        self.letzter = None
        self.tabelle = None             # Label vor den .word-Zeilen
        self.langzweig = False          # .langzweig: zu weite Zweige verlaengern
        self.rts_tabelle = None         # gelesene Sprungtabelle bis zum rts
        self.letztes_label = None       # (Label, Ankuenfte) fuer Meldungen
        self.databank = None            # .databank (None: nie gesagt, wie bisher)
        self.virtuell = False           # in .virtual: Adressen ja, Bytes nein
        self.stapel = []                # seit dem letzten Label: php -> (m16, x16)

    def neuer_block(self, adresse, name, bloecke):
        if self.virtuell:
            raise AsmFehler("* = ... in einem .virtual-Block")
        self.abschliessen(bloecke)
        self.pc = self.lpc = adresse
        self.start = adresse
        self.name = name
        self.daten = []

    def abschliessen(self, bloecke):
        if self.start is not None and self.daten:
            bloecke.append((self.start, bytes(self.daten), self.name))
        self.daten = []
        self.start = self.pc

    def vor(self, n):
        if self.virtuell:
            self.lpc += n
            return
        self.pc += n
        self.lpc += n

    def setzen(self, bytes_):
        if self.virtuell:
            self.lpc += len(bytes_)
            return
        if self.start is None:
            raise AsmFehler("Bytes vor dem ersten .pc")
        self.daten.extend(bytes_)
        self.pc += len(bytes_)
        self.lpc += len(bytes_)

    @property
    def zaehler(self):
        if not hasattr(self, "_z"):
            self._z = {}
        return self._z

    @property
    def befehl_nr(self):
        return getattr(self, "_bnr", 0)

    @befehl_nr.setter
    def befehl_nr(self, v):
        self._bnr = v


def _liste_schreiben(weg, protokoll, quelle):
    """Die Liste: Adresse, Bytes, Takte, Quellzeile.

    Gezeigt wird, was WIRKLICH entstanden ist, in Speicherreihenfolge -
    also auch jeder Durchgang einer abgerollten Schleife einzeln. Der
    Quelltext wird aus der Datei nachgeschlagen, damit die Kommentare
    danebenstehen; ohne die liest sich eine Liste wie ein Speicherabzug.

    Nach jeder Marke steht, was der Abschnitt bis zur naechsten
    zusammen kostet. Genau diese Zahl braucht man, wenn eine Routine in
    eine Rasterzeile passen muss.
    """
    dateien = {}

    def quelltext(zeile):
        if zeile is None:
            return ""
        if zeile.datei not in dateien:
            try:
                dateien[zeile.datei] = open(
                    zeile.datei, encoding="utf-8",
                    errors="replace").read().split("\n")
            except OSError:
                dateien[zeile.datei] = []
        z = dateien[zeile.datei]
        return z[zeile.nr - 1].rstrip() if 0 < zeile.nr <= len(z) else ""

    zeilen = []
    zeilen.append("; %s - Liste mit Taktzahlen" % os.path.basename(quelle))
    zeilen.append(";")
    zeilen.append("; Spalten: Adresse  Bytes  Takte  Quelle")
    zeilen.append(";")
    zeilen.append("; Zwei Taktzahlen 'a-b' heissen: a im guenstigen, b im")
    zeilen.append("; unguenstigen Fall. Bei einem Zweig ist das 'nicht")
    zeilen.append("; genommen' gegen 'genommen, andere Speicherseite'; bei")
    zeilen.append("; abs,x / abs,y / (zp),y der Seitenwechsel bei der")
    zeilen.append("; Adressrechnung. Welcher Fall eintritt, weiss erst die")
    zeilen.append("; laufende Maschine.")
    zeilen.append(";")
    zeilen.append("; Die Summe hinter einer Marke zaehlt jeden Befehl")
    zeilen.append("; EINMAL - sie ist der Preis fuer einen geraden Durchlauf,")
    zeilen.append("; nicht fuer eine Schleife. Was eine Schleife kostet,")
    zeilen.append("; rechnet man aus den Zeilen ihres Rumpfes mal der Zahl")
    zeilen.append("; der Durchgaenge; die kennt kein Assembler.")
    zeilen.append("")

    offen = None        # (name, min, max) seit der letzten Marke

    def abschnitt_schliessen():
        if offen and (offen[1] or offen[2]):
            wenn = ("%d" % offen[1] if offen[1] == offen[2]
                    else "%d-%d" % (offen[1], offen[2]))
            zeilen.append("%22s; %s: %s Takte" % ("", offen[0], wenn))
            zeilen.append("")

    for eintrag in protokoll:
        if eintrag[0] == "marke":
            _, adr, name, zeile = eintrag
            abschnitt_schliessen()
            offen = [name, 0, 0]
            zeilen.append("$%04x                 %s:" % (adr, name))
            continue
        _, adr, bytes_, (tmin, tmax), zeile = eintrag
        if offen:
            offen[1] += tmin
            offen[2] += tmax
        roh = " ".join("%02x" % b for b in bytes_)
        takt = "%d" % tmin if tmin == tmax else "%d-%d" % (tmin, tmax)
        if not tmax:
            takt = ""                   # 65816: (noch) ohne Taktzahlen
        zeilen.append("$%04x  %-9s %-4s %s"
                      % (adr, roh, takt, quelltext(zeile).strip()))
    abschnitt_schliessen()

    with open(weg, "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen) + "\n")


def _ueberlappung_pruefen(bloecke):
    """Zwei Bloecke duerfen nicht auf denselben Bytes liegen."""
    sortiert = sorted((s, s + len(d) - 1, n) for s, d, n in bloecke if d)
    for i in range(len(sortiert) - 1):
        a1, e1, n1 = sortiert[i]
        a2, e2, n2 = sortiert[i + 1]
        if a2 <= e1:
            raise AsmFehler(
                "Zwei Bloecke liegen uebereinander: %s ($%04x-$%04x) und "
                "%s ($%04x-$%04x). Der erste wuerde ab $%04x "
                "ueberschrieben." % (n1 or "ohne Namen", a1, e1,
                                     n2 or "ohne Namen", a2, e2, a2))


def _namen_schreiben(weg, a):
    """Alle Marken und Konstanten als NAME = $wert, nach Namen sortiert.

    Die .sym (.label name=$wert) kennt nur Marken. Der SCUMM-Motor braucht
    auch die Konstanten: seine Ton-Bank liest Adressen wie VB_ID oder
    RE_BREITE, die mit = festgelegt sind (bauen.sh, motor_ton.inc).
    """
    alle = dict(a.konst)
    alle.update(a.marken)
    with open(weg, "w", encoding="utf-8") as f:
        for name in sorted(alle):
            w = alle[name]
            if w is None:
                continue
            if isinstance(w, float) and not w.is_integer():
                f.write("%s = %r\n" % (name, w))
            else:
                w = int(w)
                f.write("%s = %s\n" % (name, "$%x" % w if w >= 0 else "%d" % w))


def assemblieren(quelle, ziel, defines=(), sym=True, lst=False, roh=False,
                 alle=False, namen=None):
    """Uebersetzen. Schreibt `ziel` (.prg) und daneben die .sym.

    sym=True legt die .sym neben die QUELLE (so hielt es Kick Assembler,
    und die Werkzeuge suchen sie dort), sym=False schreibt keine, und
    ein Pfad legt sie genau dorthin. Das Zweite braucht der Modulstarter:
    seine Quelle liegt bei der Engine, und die darf schreibgeschuetzt
    sein (siehe easyflash.assemblieren).

    Mit lst=True kommt eine .lst dazu: Adresse, Bytes, Takte und
    Quellzeile, dazu je Marke die Summe bis zur naechsten. Das kostet
    nichts an den erzeugten Bytes - es wird nur mitgeschrieben.

    Mit roh=True fehlen die zwei Bytes Ladeadresse vorn - ein reines
    Speicherabbild, wie es der MERIDIAN (tools/mer.py) braucht.

    Rueckgabe ist die Speicherkarte als Liste (start, ende, name) - das,
    was Kick Assembler mit -showmem ausgibt.
    """
    a = Assembler(quelle, defines)
    if lst:
        a.liste = []
    if alle:
        a.sammeln = []
    a.uebersetzen()
    if a.sammeln:
        raise AsmFehler("%d Funde der Moduspruefung:\n  %s"
                        % (len(a.sammeln), "\n  ".join(a.sammeln)))

    if not a.bloecke:
        raise AsmFehler("es ist nichts entstanden - fehlt ein .pc?")

    # Ueberlappen sich zwei Bloecke, geht der aeltere still verloren -
    # er wird vom juengeren ueberschrieben, und das Ergebnis baut,
    # startet und ist an einer Stelle falsch, die man erst nach
    # Stunden findet. Genau die Sorte Fehler, gegen die es diesen
    # Assembler gibt. (29.08.2026: Kick Assembler meldet das nicht.)
    _ueberlappung_pruefen(a.bloecke)

    tief = min(s for s, _, _ in a.bloecke)
    hoch = max(s + len(d) for s, d, _ in a.bloecke)
    speicher = bytearray(hoch - tief)          # Luecken bleiben $00,
    for s, d, _ in a.bloecke:                  # so wie bei Kick Assembler
        speicher[s - tief:s - tief + len(d)] = d

    with open(ziel, "wb") as f:
        if not roh:
            f.write(bytes([tief & 0xff, (tief >> 8) & 0xff]))
        f.write(speicher)

    if a.liste is not None:
        _liste_schreiben(os.path.splitext(ziel)[0] + ".lst", a.liste, quelle)

    if sym:
        weg = sym if isinstance(sym, str) \
            else os.path.splitext(quelle)[0] + ".sym"
        with open(weg, "w", encoding="utf-8") as f:
            for name, wert in a.marken.items():
                f.write(".label %s=$%x\n" % (name, wert))

    if namen:
        _namen_schreiben(namen, a)

    # Nach Adresse sortiert, nicht in Quellreihenfolge. Kick Assembler
    # gibt seine Speicherkarte so aus, und modul.py baut daraus das
    # Verzeichnis des Moduls - eine andere Reihenfolge ergibt ein
    # anderes Modul, obwohl jedes einzelne Byte stimmt. Genau daran ist
    # der erste Vollbau gescheitert.
    return sorted([(s, s + len(d) - 1, n) for s, d, n in a.bloecke])


if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    if not args:
        raise SystemExit("Aufruf: asm816.py quelle.asm [-o ziel.prg] "
                         "[-define NAME] [-define NAME=WERT] [-lst] [-roh] "
                         "[-sym ziel.sym] [-namen ziel] [-alle]")
    quelle = args[0]
    ziel = args[args.index("-o") + 1] if "-o" in args else \
        os.path.splitext(quelle)[0] + ".prg"
    defs = [args[i + 1] for i, x in enumerate(args) if x == "-define"]
    liste = "-lst" in args
    roh = "-roh" in args
    alle = "-alle" in args
    sym = args[args.index("-sym") + 1] if "-sym" in args else True
    namen = args[args.index("-namen") + 1] if "-namen" in args else None
    # Eine Python-Rueckverfolgung ist fuer den, der ein Spiel baut,
    # kein Hinweis, sondern eine Zumutung - und dieses Werkzeug geht
    # mit der Werkstatt an Kaeufer. Also nur die Meldung.
    try:
        karte = assemblieren(quelle, ziel, defs, sym=sym, lst=liste, roh=roh,
                             alle=alle, namen=namen)
    except AsmFehler as e:
        raise SystemExit("Fehler beim Uebersetzen:\n  %s" % e)
    for s, e, n in karte:
        print("  $%04x-$%04x %s" % (s, e, n))
