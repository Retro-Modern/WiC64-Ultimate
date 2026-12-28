WiC64 für den Ultimate 64 Elite II - B6
Für Firmware 3.16 / for firmware 3.16
WiC64 von TheRealWanderer, weitergepflegt von Retro-Modern
WiC64 by TheRealWanderer, maintained by Retro-Modern
https://retro-modern.net/downloads.html#wic64

DEUTSCH

B6 läuft nur mit Firmware 3.16. Wer noch 3.15 oder 3.15a hat, nimmt
B5RM3. Mit der falschen Firmware bleibt der Ultimate stehen, bis man
ihn aus- und wieder einschaltet. Kaputt geht dabei nichts.

Nutzung auf eigene Gefahr. B6 selbst läuft nur im Arbeitsspeicher und
ist nach dem Ausschalten wieder weg. Dauerhaft geändert wird nur die
App im WLAN-Modul (ESP32), und nur wenn du das bestätigst.

Installation
1. ZIP entpacken und alles samt Ordner WiC64 ins Hauptverzeichnis
   eines USB-Sticks kopieren. Die Ordnerstruktur beibehalten.
2. Ultimate aus- und wieder einschalten. Im Dateibrowser
   WiC64_U64E2_B6.cfw auswählen und "Run Update" wählen.
3. Mit F5 das Menü öffnen, "WiC64" wählen, unter "Connection" die
   Verbindung einstellen und "Start WiC64" oder "WiC64 Portal" wählen.
4. Wird das Update der ESP-App angeboten, mit "Yes" bestätigen und
   warten, bis es fertig gemeldet wird. Dabei nicht ausschalten.
   Danach WiC64 noch einmal starten. Das Angebot kommt auch, wenn die
   App von B5 schon im WLAN-Modul steckt: B6 bringt eine neuere mit.
   Gefragt wird nur einmal. Wer "No" gewählt hat, schaltet aus und
   ein, lädt die CFW neu und startet WiC64. Ohne die App ist HTTPS
   sehr langsam, und über WLAN klappt nicht jede Verbindung.

U64E2_ESP_WIC64.ESP ist dieselbe App zum Aufspielen von Hand ("Flash
into ESP32" im Dateibrowser), falls das Angebot nicht erscheint.
Nach jedem Ausschalten muss die CFW neu geladen werden. Die ESP-App
bleibt. Wer später die Firmware des Ultimate aktualisiert, bekommt
dabei wieder die Original-App und bestätigt das Angebot noch einmal.

Control Center
Den Ordner WiC64 auf dem Stick lassen, das Control Center wird von
dort geladen: F5, "WiC64", "WiC64 Control Center". Mit Kernals für
Parallelkabel wie DolphinDOS läuft es nicht. Dann den normalen Kernal
einstellen und neu starten.

Disketten bei laufendem WiC64
Laufwerk A gehört dann dem WiC64, Disketten kommen in Laufwerk B.

Zurück zur Original-App 1.36 im WLAN-Modul
1. B6 laden, falls sie nicht läuft. Im F5-Menü unter "WiC64"
   "Stop WiC64" wählen.
2. Im Dateibrowser U64E2_ESP_STOCK_1.36.ESP auswählen, "Flash into
   ESP32" wählen und mit "Yes" bestätigen.
3. Nicht ausschalten, bis "ESP application installed. Module
   restarted." erscheint.
4. Aus- und wieder einschalten. Alles ist wieder wie vorher.

Neu in B6
- Läuft mit Firmware 3.16 und bringt deren Neuerungen mit.
- Die ESP-App ist auf dem Stand der App aus der Firmware 3.16.
- Der SID-Player benutzt das BASIC-ROM, das auf dem Ultimate
  eingestellt ist. In der CFW steckt keines mehr.

ENGLISH

B6 only runs with firmware 3.16. If you still have 3.15 or 3.15a, use
B5RM3. With the wrong firmware the Ultimate stops until you switch it
off and on again. Nothing gets damaged.

Use at your own risk. B6 itself only runs in memory and is gone after
switching off. The only permanent change is the app in the WLAN module
(ESP32), and only if you confirm it.

Installation
1. Extract the ZIP and copy everything, including the WiC64 folder, to
   the root of a USB drive. Keep the folder structure.
2. Switch the Ultimate off and on again. In the file browser, select
   WiC64_U64E2_B6.cfw and choose "Run Update".
3. Press F5 to open the menu, choose "WiC64", set the connection under
   "Connection" and choose "Start WiC64" or "WiC64 Portal".
4. If the update of the ESP app is offered, confirm with "Yes" and wait
   until it reports completion. Do not switch off meanwhile. Then start
   WiC64 again. The offer also appears if the WLAN module already holds
   the app of B5: B6 comes with a newer one. You are only asked once.
   If you answered "No", switch off and on, load the CFW again and start
   WiC64. Without the app HTTPS is very slow, and over WLAN some
   connections fail.

U64E2_ESP_WIC64.ESP is the same app for installing by hand ("Flash into
ESP32" in the file browser) in case the offer does not appear.
The CFW has to be loaded again each time you switch the machine on. The
ESP app stays. If you update the Ultimate firmware later, that installs
the original app again; simply confirm the offer once more.

Control Center
Keep the WiC64 folder on the USB drive, the Control Center is loaded
from there: F5, "WiC64", "WiC64 Control Center". It does not work with
parallel cable Kernals such as DolphinDOS. Select the normal Kernal and
reboot in that case.

Disks while WiC64 is running
Drive A then belongs to WiC64, disks go into drive B.

Back to the original app 1.36 in the WLAN module
1. Load B6 if it is not running. In the F5 menu under "WiC64", choose
   "Stop WiC64".
2. In the file browser, select U64E2_ESP_STOCK_1.36.ESP, choose "Flash
   into ESP32" and confirm with "Yes".
3. Do not switch off until "ESP application installed. Module
   restarted." appears.
4. Switch off and on again. Everything is back to the way it was.

New in B6
- Runs with firmware 3.16 and includes its improvements.
- The ESP app is based on the app of firmware 3.16.
- The SID player uses the BASIC ROM selected on the Ultimate. The CFW
  no longer contains one.

Quellen / source: https://github.com/Retro-Modern/WiC64-Ultimate
Lizenz / license: GPL-3.0-or-later
