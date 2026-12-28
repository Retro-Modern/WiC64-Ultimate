# WiC64 for Ultimate 64 (Elite II and first generation), C64 Ultimate and MiSTer

WiC64 emulation as a RAM custom firmware (CFW) for the **Ultimate 64 Elite II**
(firmware 3.15 and 3.16) and the **Commodore C64 Ultimate** (firmware 1.1.0 and 1.2.1). Programs
on the C64 see a WiC64 on the user port; HTTP and HTTPS run over the
Ultimate's LAN or WLAN. HTTPS is handled by an app on the ESP32-S3 WLAN module.
Since 15 Nov 2026 there is also a port for the **first-generation Ultimate 64**
(Nios II, firmware 3.15a); there TLS runs on the Ultimate's CPU (`u64i/`).
Since 20 Nov 2026 there is also a WiC64 for the **MiSTer C64 core** (`mister/`):
a small bridge in the core passes the user port to a service on MiSTer Linux,
no extra hardware.

Created by **TheRealWanderer** (Forum64), who released the sources under
GPL-3.0 in November 2026 so that others can continue the project. Since his
last versions (U64E2 Beta 5, C64U Beta 2) it is maintained here by
**SanstarR / Retro-Modern**, with his permission. The MiSTer version
(`mister/`) is a separate re-creation by Retro-Modern, written after the
WiC64 firmware 2.4.4 command set and the PORT64 extensions.

*Deutsch weiter unten.*

> **Elite II, which version?** Firmware 3.16: **B6**. Firmware 3.15 or 3.15a: **B5RM3**.
> Neither runs with the other firmware.

## Status

| Folder | Device | Version | State |
|---|---|---|---|
| `u64e2-316/` | Ultimate 64 Elite II, **firmware 3.16** | **B6** (port of B5RM3) | built on macOS arm64, tested on hardware (LAN, WLAN) |
| `u64e2/` | Ultimate 64 Elite II, firmware 3.15/3.15a (**not 3.16**) | **B5RM3** (Beta 5 + changes below) | built on macOS arm64, tested on hardware |
| `u64i/` | Ultimate 64 / Elite, **first generation** (Nios II), firmware 3.15a | **B5RM3** (patch against Gideon 3.15a + `u64e2/`) | built on macOS arm64, tested on hardware (LAN, WLAN) |
| `c64u121/` | C64 Ultimate, **firmware 1.2.1** | **B3**, test version (port of B5RM3) | built on macOS arm64, tested on an Ultimate 64 Elite II running Commodore's firmware 1.2.1 (LAN, WLAN), **not tested on a C64U** (no device here) |
| `c64u/` | C64 Ultimate, firmware 1.1.0 | **B2RM1** (Beta 2 + `WOLFSSL_ALT_CERT_CHAINS` + reset fix) | built (Ubuntu 24.04 x86_64), **not tested on a C64U** (no device here) |
| `mister/` | MiSTer, C64 core (MiSTer-devel C64_MiSTer 88354ba) | **1.1** (core patch + bridge + Linux service, Downloader database) | tested on hardware and by Forum64 users |
| `tests/` | test programs (64tass) and telnet helpers | | |

**Download** (ready-to-use package, CFW + ESP app + restore + Control Center):
- https://retro-modern.net/downloads.html#wic64
- GitHub releases: https://github.com/Retro-Modern/WiC64-Ultimate/releases
  (`u64e2-…` for the Elite II, `u64i-…` for the first generation,
  `c64u-…` for the C64 Ultimate, `mister-…` for the MiSTer)

Discussion (German): https://www.forum64.de/index.php?thread/167059/

### U64E2 B6 (firmware 3.16)

- Based on Gideon's firmware 3.16 (`a7c16e895`), with the WiC64 changes from B5RM3.
- The 3.16 update replaces our app in the WLAN module. B6 offers a new one, based on the
  app of firmware 3.16, on the first start (once per load). The original app 1.36 is
  included for going back. Without our app the Ultimate does HTTPS itself, which is very
  slow, and over WLAN some connections fail.
- No BASIC ROM is included any more, the SID player uses the one selected on the Ultimate.
- The Control Center reports "NOT FOUND" with parallel cable Kernals such as DolphinDOS.

### C64U B3 (firmware 1.2.1)

- B2RM1 and Beta 2 only run with firmware 1.1.0. For 1.2.1 use B3, and B3 only with 1.2.1.
- HTTPS needs our app in the WLAN module. B3 offers to install it on the first start
  (once per load). The original app 1.14 is included for going back.
- WiC64 settings are kept until power-off. B3 writes nothing to the machine's own flash.
- No Commodore ROMs are included, B3 uses the ones already loaded.
- The Control Center reports "NOT FOUND" with parallel cable Kernals such as DolphinDOS.

### Changes since Beta 5 (U64E2)

- **B5RM3:** WiC64 survives a C64 reset, like a real WiC64 on the user port.
  Before, every reset (also starting a PRG or CRT from the menu or the REST
  API) ended the session with `C64_RESET_NOTIFIED` and WiC64 stayed silent
  until it was stopped and started by hand. Now the service runs the normal
  verified stop/restore and starts a new session on its own (~1 s). A stopped
  WiC64 stays stopped; other errors behave as before (`p08_service.cc`,
  `reset_restart`; also in `c64u/` as B2RM1).
- ESP app **B5RM1**: certificate chains are built by mbedTLS from the app's own
  table of 118 Mozilla roots (`p18_ca.c`, taken from C64U Beta 2), so servers
  that send an extra cross-signed certificate (e.g. example.com) work. The
  older callback on top of the ESP-IDF bundle is gone. Older P18 apps
  (Beta 4, Beta 5) are offered the update when WiC64 starts.
- "Flash into ESP32" in the file browser verifies the image only once, in RAM,
  with a progress bar. SHA-256 is slow on the Ultimate CPU (~40 s per image);
  before, the file was hashed three times without any display.
- WiC64 Status shows the correct version ("B5RM3" instead of "Beta 4").
- `build.py` bundles the B5RM1 app by default (`assets/wic64_esp.bin`).

Earlier fixes by us that are already part of Beta 5 / C64U Beta 2: HTTPS to
cross-signed chains on the CPU (`WOLFSSL_ALT_CERT_CHAINS`), crash of the
on-screen menu when it was closed with a context menu open, "Connection"
cycling Auto → LAN → WLAN → Auto again, closing files on a removed medium,
"Flash into ESP32" running out of memory.

### Hardware test (U64 Elite II, firmware 3.15a, 07.11. and 14.11.2026)

B5RM3 (14.11.): with WiC64 active, a game was started as PRG and as Magic Desk
CRT; WiC64 was ACTIVE again after ~1 s and the program fetched data over HTTPS
without help. A stopped WiC64 stayed stopped after a reset.

`tests/tlsprobe.tass`: example.com 2.5 s, badssl.com 5.7 s, api.github.com
1.9 s; expired, wrong.host, self-signed, untrusted-root and incomplete-chain
(badssl.com) are rejected. ESP update from the Beta 5 app via "Start WiC64",
and "Flash into ESP32" from the file browser (prompt after ~45 s,
installation ~50 s) both worked.

### Known issues

- WiC64 Status shows the TLS engine of the last HTTPS connection ("ESP TLS (BIO)"
  or "wolfSSL" on the CPU); before the first connection it says "wolfSSL".
- C64U B2RM1 and B3 have not run on a C64U yet. For firmware 1.1.0, if in doubt,
  use Beta 2 by TheRealWanderer (also on the releases page).

## Build

**U64E2** (`u64e2/`, Linux x86_64, WSL2 or macOS arm64): see `u64e2/README.md`.
In short, with xPack RISC-V GCC 11.3.0-1 and 64tass:

```sh
cd u64e2
python3 build.py --toolchain /path/xpack-riscv-none-elf-gcc-11.3.0-1 --tass 64tass --work-dir build-work
```

On macOS arm64 this produced the tested CFW byte for byte (sha256
`b35d48c1…f64e`). The ESP app is built with ESP-IDF v5.3.1
(commit `c8fc5f64`): `python3 esp/build.py wic64 --work-dir esp-build`, then
`build.py … --esp-app esp-build/WiC64_ESP.ESP`.

**U64E2, firmware 3.16** (`u64e2-316/`, macOS arm64): see `u64e2-316/README.md`.

**C64U, firmware 1.2.1** (`c64u121/`, macOS arm64): see `c64u121/README.md`.

**C64U, firmware 1.1.0** (`c64u/`, Ubuntu 24.04 x86_64 or WSL2): `./setup.sh`, then
`./build.sh all`. See `c64u/README.md`. Use a Linux file system (ext4):
`esp/setup.py` hashes the ESP-IDF tree including the executable bit, so a
share that marks every file executable fails the check. On a Mac with Apple
Silicon: an Ubuntu arm64 VM with Rosetta for Linux and Docker, then build in
an `ubuntu:24.04` container with `--platform linux/amd64`. Rebuilding the
unmodified Beta 2 this way gives Wanderer's UE2 except for build date, build
host and the embedded ESP app's timestamp.

**U64I** (`u64i/`, first generation, macOS arm64): nios2-elf GCC 13.3
(`u64i/werkzeug/nios2-toolchain.sh`), then `u64i/bauen.sh <workdir>`. The
script fetches Gideon's 3.15a, applies `u64i/patches/u64i.patch` and builds
`WiC64_U64I_B5RM3.u64` (about 30 s). Details (German): `u64i/README.md`.

**MiSTer** (`mister/`): apply `mister/patches/c64-wic64.patch` to
MiSTer-devel/C64_MiSTer commit `88354ba`, copy `mister/rtl/wic64_bridge.sv`
to `rtl/`, compile with Quartus Lite 17.0. The service `mister/linux/wic64d.py`
needs only the Python 3 of MiSTer Linux; `mister/paket.py <C64.rbf>` builds the
package. Setup and details: `mister/paket/README.TXT`, `mister/LIESMICH.md` (German).
The core with the WiC64 lives as a fork:
[Retro-Modern/C64_MiSTer](https://github.com/Retro-Modern/C64_MiSTer) (branch `wic64`).

Updates with Downloader / update_all – add to `/media/fat/downloader.ini`:

```ini
[retro-modern/wic64]
db_url = https://raw.githubusercontent.com/Retro-Modern/WiC64-Ultimate/db/db.json
```

then run update_all and once `Scripts > wic64_einrichten`.

The Control Center (`WIC64CC.PRG`) is included as a binary only, as in the
original packages.

## Licence

GPL-3.0-or-later (see `LICENSE`). Third-party parts keep their licences:
`u64e2/licenses/`, `u64e2/NOTICES.txt`, `u64e2-316/licenses/`, `u64e2-316/NOTICES.txt`, `c64u/LICENSES/`,
`c64u/THIRD_PARTY_NOTICES.txt`, `c64u121/licenses/`, `c64u121/NOTICES.txt`.
Based on the 1541 Ultimate firmware by Gideon Zweijtzer; `c64u121/` builds on
[jusii/prkl_ultimate](https://github.com/jusii/prkl_ultimate); uses wolfSSL, mbedTLS, ESP-IDF, lwIP, FreeRTOS and the
WiC64 API. `mister/`: the C64 core is MiSTer-devel/C64_MiSTer
(GPL-2.0-or-later); with our patch the built core is under GPL-3.0.

---

# WiC64 für Ultimate 64 (Elite II und erste Generation), C64 Ultimate und MiSTer

WiC64-Emulation als RAM-CFW für den **Ultimate 64 Elite II** (Firmware 3.15 und 3.16)
und den **Commodore C64 Ultimate** (Firmware 1.1.0 und 1.2.1). Programme auf dem C64
sehen am Userport ein WiC64; HTTP und HTTPS laufen über LAN oder WLAN des
Ultimate. HTTPS übernimmt eine App auf dem ESP32-S3 des WLAN-Moduls.
Seit dem 15.11.2026 gibt es auch eine Fassung für den **Ultimate 64 der ersten
Generation** (Nios II, Firmware 3.15a); dort rechnet der Ultimate TLS selbst (`u64i/`).
Seit dem 20.11.2026 gibt es auch eine WiC64 für den **C64-Kern des MiSTer**
(`mister/`): eine kleine Brücke im Kern reicht den Userport an einen Dienst
auf dem MiSTer-Linux weiter, ohne Zusatzhardware.

Geschrieben von **TheRealWanderer** (Forum64), der die Quellen im November
2026 unter GPL-3.0 freigegeben hat, damit andere weitermachen können. Seit
seinen letzten Fassungen (U64E2 Beta 5, C64U Beta 2) pflegt
**SanstarR / Retro-Modern** das Projekt hier weiter, mit seiner Erlaubnis.
Die MiSTer-Fassung (`mister/`) ist eine eigene Nachbildung von Retro-Modern
nach dem Befehlssatz der WiC64-Firmware 2.4.4 und den PORT64-Erweiterungen.

> **Elite II, welche Fassung?** Firmware 3.16: **B6**. Firmware 3.15 oder 3.15a: **B5RM3**.
> Mit der jeweils anderen Firmware laufen sie nicht.

## Stand

| Ordner | Gerät | Fassung | Zustand |
|---|---|---|---|
| `u64e2-316/` | Ultimate 64 Elite II, **Firmware 3.16** | **B6** (Portierung der B5RM3) | auf macOS arm64 gebaut, am Gerät getestet (LAN, WLAN) |
| `u64e2/` | Ultimate 64 Elite II, Firmware 3.15/3.15a (**nicht 3.16**) | **B5RM3** (Beta 5 + Änderungen unten) | auf macOS arm64 gebaut, am Gerät getestet |
| `u64i/` | Ultimate 64 / Elite, **erste Generation** (Nios II), Firmware 3.15a | **B5RM3** (Patch gegen Gideon 3.15a + `u64e2/`) | auf macOS arm64 gebaut, am Gerät getestet (LAN, WLAN) |
| `c64u121/` | C64 Ultimate, **Firmware 1.2.1** | **B3**, Testversion (Portierung der B5RM3) | auf macOS arm64 gebaut, auf einem Ultimate 64 Elite II mit Commodores Firmware 1.2.1 getestet (LAN, WLAN), **nicht am C64U getestet** (kein Gerät) |
| `c64u/` | C64 Ultimate, Firmware 1.1.0 | **B2RM1** (Beta 2 + `WOLFSSL_ALT_CERT_CHAINS` + Reset-Fix) | gebaut (Ubuntu 24.04 x86_64), **nicht am C64U getestet** (kein Gerät) |
| `mister/` | MiSTer, C64-Kern (MiSTer-devel C64_MiSTer 88354ba) | **1.1** (Kern-Patch + Brücke + Linux-Dienst, Downloader-Datenbank) | am Gerät und von Forum64-Nutzern getestet |
| `tests/` | Testprogramme (64tass) und Telnet-Helfer | | |

**Download** (fertiges Paket: CFW, ESP-App, Wiederherstellung, Control Center):
- https://retro-modern.net/downloads.html#wic64
- GitHub-Releases: https://github.com/Retro-Modern/WiC64-Ultimate/releases
  (`u64e2-…` für den Elite II, `u64i-…` für die erste Generation,
  `c64u-…` für den C64 Ultimate, `mister-…` für den MiSTer)

Diskussion: https://www.forum64.de/index.php?thread/167059/

### U64E2 B6 (Firmware 3.16)

- Grundlage ist Gideons Firmware 3.16 (`a7c16e895`) mit den WiC64-Änderungen aus B5RM3.
- Das Update auf 3.16 ersetzt unsere App im WLAN-Modul. B6 bietet beim ersten Start eine
  neue an, auf dem Stand der App aus Firmware 3.16 (einmal je Laden). Die Original-App 1.36
  für den Rückweg liegt bei. Ohne unsere App rechnet der Ultimate HTTPS selbst, das ist
  sehr langsam, und über WLAN klappt nicht jede Verbindung.
- Das BASIC-ROM liegt nicht mehr bei, der SID-Player benutzt das auf dem Ultimate eingestellte.
- Mit Kernals für Parallelkabel wie DolphinDOS meldet das Control Center „NOT FOUND“.

### C64U B3 (Firmware 1.2.1)

- B2RM1 und Beta 2 laufen nur mit Firmware 1.1.0. Für 1.2.1 gibt es B3, und B3 läuft
  nur mit 1.2.1.
- HTTPS braucht unsere App im WLAN-Modul. B3 bietet die Installation beim ersten Start
  an (einmal je Laden). Die Original-App 1.14 für den Rückweg liegt bei.
- WiC64-Einstellungen gelten bis zum Ausschalten. In den Flash des Rechners schreibt B3
  nichts.
- Commodores ROMs liegen nicht bei, B3 benutzt die schon geladenen.
- Mit Kernals für Parallelkabel wie DolphinDOS meldet das Control Center „NOT FOUND“.

### Änderungen gegenüber Beta 5 (U64E2)

- **B5RM3:** WiC64 übersteht einen C64-Reset, wie ein echter WiC64 am
  Userport. Bisher beendete jeder Reset (auch ein PRG-/CRT-Start über das
  Menü oder die REST-Schnittstelle) die Sitzung mit `C64_RESET_NOTIFIED`, und
  WiC64 blieb stumm, bis man ihn von Hand stoppte und neu startete. Jetzt
  läuft der normale geprüfte Stop/Restore und danach von selbst eine neue
  Sitzung (~1 s). Ein gestoppter WiC64 bleibt gestoppt, andere Fehler wie
  bisher (`p08_service.cc`, `reset_restart`; auch in `c64u/` als B2RM1).
- ESP-App **B5RM1**: Zertifikatsketten baut mbedTLS aus einer eigenen Tabelle
  mit 118 Mozilla-Wurzeln (`p18_ca.c`, aus C64U Beta 2). Server, die ein
  zusätzliches Querzertifikat mitschicken (z. B. example.com), gehen damit.
  Der bisherige Rückruf auf dem ESP-IDF-Bündel entfällt. Ältere P18-Apps
  (Beta 4, Beta 5) bekommen beim Start von WiC64 das Update angeboten.
- „Flash into ESP32“ im Dateibrowser prüft die Datei nur noch einmal, im RAM,
  mit Fortschrittsbalken. SHA-256 ist auf der Ultimate-CPU langsam (~40 s je
  Abbild); vorher wurde die Datei dreimal geprüft, ohne Anzeige.
- WiC64 Status zeigt die richtige Version („B5RM3“ statt „Beta 4“).
- `build.py` bündelt standardmäßig die B5RM1-App (`assets/wic64_esp.bin`).

Frühere Korrekturen von uns, die schon in Beta 5 / C64U Beta 2 stecken: HTTPS
zu quersignierten Ketten auf der CPU (`WOLFSSL_ALT_CERT_CHAINS`), Absturz des
Bildschirmmenüs beim Schließen mit offenem Kontextmenü, „Connection“ wieder
Auto → LAN → WLAN → Auto, Schließen von Dateien auf gezogenem Medium,
„Flash into ESP32“ ohne Speicherfehler.

### Test am Gerät (U64 Elite II, Firmware 3.15a, 07.11. und 14.11.2026)

B5RM3 (14.11.): bei laufendem WiC64 ein Spiel als PRG und als Magic-Desk-CRT
gestartet; WiC64 war nach ~1 s wieder ACTIVE, das Programm holte ohne
Nachhilfe Daten per HTTPS. Ein gestoppter WiC64 blieb nach Reset gestoppt.

`tests/tlsprobe.tass`: example.com 2,5 s, badssl.com 5,7 s, api.github.com
1,9 s; expired, wrong.host, self-signed, untrusted-root und incomplete-chain
(badssl.com) werden abgelehnt. ESP-Update von der Beta-5-App über „Start
WiC64“ und „Flash into ESP32“ aus dem Dateibrowser (Rückfrage nach ~45 s,
Installation ~50 s) liefen.

### Bekannte Punkte

- WiC64 Status zeigt den TLS-Weg der letzten HTTPS-Verbindung („ESP TLS (BIO)“
  oder „wolfSSL“ auf der CPU); vor der ersten Verbindung steht dort „wolfSSL“.
- C64U B2RM1 und B3 sind noch nie auf einem C64U gelaufen. Für Firmware 1.1.0 im
  Zweifel Beta 2 von TheRealWanderer nehmen (liegt ebenfalls bei den Releases).

## Bauen

**U64E2** (`u64e2/`, Linux x86_64, WSL2 oder macOS arm64): siehe
`u64e2/README.md`. Kurz, mit xPack RISC-V GCC 11.3.0-1 und 64tass:

```sh
cd u64e2
python3 build.py --toolchain /pfad/xpack-riscv-none-elf-gcc-11.3.0-1 --tass 64tass --work-dir build-work
```

Auf macOS arm64 kam dabei bytegleich die getestete CFW heraus (sha256
`b35d48c1…f64e`). Die ESP-App entsteht mit ESP-IDF v5.3.1 (Commit `c8fc5f64`):
`python3 esp/build.py wic64 --work-dir esp-build`, danach
`build.py … --esp-app esp-build/WiC64_ESP.ESP`.

**U64E2, Firmware 3.16** (`u64e2-316/`, macOS arm64): siehe `u64e2-316/README.md`.

**C64U, Firmware 1.2.1** (`c64u121/`, macOS arm64): siehe `c64u121/README.md`.

**C64U, Firmware 1.1.0** (`c64u/`, Ubuntu 24.04 x86_64 oder WSL2): `./setup.sh`, dann
`./build.sh all`. Siehe `c64u/README.md`. Nur auf einem Linux-Dateisystem
(ext4) bauen: `esp/setup.py` prüft den ESP-IDF-Baum samt Ausführbar-Bit,
auf einer Freigabe, die jede Datei ausführbar macht, scheitert die Prüfung.
Auf einem Mac mit Apple Silicon: Ubuntu-arm64-VM mit Rosetta für Linux und
Docker, gebaut wird in einem `ubuntu:24.04`-Container mit
`--platform linux/amd64`. Die unveränderte Beta 2 kommt so bis auf Baudatum,
Baurechner und Zeitstempel der eingebetteten ESP-App gleich zu Wanderers UE2 heraus.

**U64I** (`u64i/`, erste Generation, macOS arm64): nios2-elf GCC 13.3
(`u64i/werkzeug/nios2-toolchain.sh`), dann `u64i/bauen.sh <arbeitsordner>`.
Das Skript holt Gideons 3.15a, spielt `u64i/patches/u64i.patch` ein und baut
`WiC64_U64I_B5RM3.u64` (rund 30 s). Einzelheiten: `u64i/README.md`.

**MiSTer** (`mister/`): `mister/patches/c64-wic64.patch` auf
MiSTer-devel/C64_MiSTer, Commit `88354ba`, anwenden, `mister/rtl/wic64_bridge.sv`
nach `rtl/` kopieren, mit Quartus Lite 17.0 übersetzen. Der Dienst
`mister/linux/wic64d.py` braucht nur das Python 3 des MiSTer-Linux;
`mister/paket.py <C64.rbf>` baut das Paket. Einrichten und Einzelheiten:
`mister/paket/LIESMICH.TXT`, `mister/LIESMICH.md`. Der Kern mit WiC64 lebt
als Fork: [Retro-Modern/C64_MiSTer](https://github.com/Retro-Modern/C64_MiSTer)
(Zweig `wic64`).

Updates über Downloader / update_all – in `/media/fat/downloader.ini` eintragen:

```ini
[retro-modern/wic64]
db_url = https://raw.githubusercontent.com/Retro-Modern/WiC64-Ultimate/db/db.json
```

danach update_all und einmal `Scripts > wic64_einrichten`.

Das Control Center (`WIC64CC.PRG`) liegt wie in den Originalpaketen nur als
Programmdatei bei.

## Lizenz

GPL-3.0-or-later (siehe `LICENSE`). Fremdteile behalten ihre Lizenzen:
`u64e2/licenses/`, `u64e2/NOTICES.txt`, `u64e2-316/licenses/`, `u64e2-316/NOTICES.txt`, `c64u/LICENSES/`,
`c64u/THIRD_PARTY_NOTICES.txt`, `c64u121/licenses/`, `c64u121/NOTICES.txt`.
Grundlage ist die 1541-Ultimate-Firmware von Gideon Zweijtzer; `c64u121/` baut auf
[jusii/prkl_ultimate](https://github.com/jusii/prkl_ultimate) auf; verwendet werden wolfSSL, mbedTLS, ESP-IDF, lwIP, FreeRTOS
und die WiC64-API. `mister/`: Der C64-Kern ist MiSTer-devel/C64_MiSTer
(GPL-2.0-or-later); mit unserem Patch steht der gebaute Kern unter der GPL-3.0.
