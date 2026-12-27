WiC64 für den Commodore C64 Ultimate - B3
Für Firmware 1.2.1 / for firmware 1.2.1
WiC64 von TheRealWanderer, weitergepflegt von Retro-Modern
WiC64 by TheRealWanderer, maintained by Retro-Modern
https://retro-modern.net/downloads.html#wic64

DEUTSCH

B3 läuft nur mit Firmware 1.2.1. Wer noch 1.1.0 hat, nimmt B2RM1.

Das ist eine Testversion. Sie läuft auf dem Ultimate 64 Elite II mit
Commodores Firmware 1.2.1. Auf einem C64 Ultimate konnten wir sie nicht
testen, wir haben keinen. Rückmeldungen sind willkommen.

Nutzung auf eigene Gefahr. B3 selbst läuft nur im Arbeitsspeicher und
ist nach dem Ausschalten wieder weg. Dauerhaft geändert wird nur die
App im WLAN-Modul (ESP32), und nur wenn du das bestätigst.

Installation
1. ZIP entpacken und alles samt Ordner WiC64 ins Hauptverzeichnis
   eines USB-Sticks kopieren. Die Ordnerstruktur beibehalten.
2. C64 Ultimate aus- und wieder einschalten. Im Dateibrowser
   WiC64_C64U_B3.cfw auswählen und "Run Update" wählen.
3. Mit F1 das Menü öffnen, "WiC64" wählen, unter "Connection" die
   Verbindung einstellen und "Start WiC64" oder "WiC64 Portal" wählen.
4. Wird die Installation der ESP-App angeboten, mit "Yes" bestätigen
   und warten, bis sie fertig gemeldet wird. Dabei nicht ausschalten.
   Danach WiC64 noch einmal starten. Die Frage kommt nur einmal. Wer
   sie mit "No" beantwortet hat, schaltet aus und ein, lädt die CFW
   neu und startet WiC64.

Ohne die ESP-App geht nur HTTP, für HTTPS wird sie gebraucht.
C64U_ESP_WIC64.ESP ist dieselbe App zum Aufspielen von Hand ("Flash
into ESP32" im Dateibrowser), falls das Angebot nicht erscheint.
Nach jedem Ausschalten muss die CFW neu geladen werden. Auch die
WiC64-Einstellungen gelten nur bis dahin. Die ESP-App bleibt.

Steht im Dateimenü "Reboot before update", läuft schon eine CFW:
erst aus- und wieder einschalten, dann laden.

Control Center
Den Ordner WiC64 auf dem Stick lassen, das Control Center wird von
dort geladen. Mit Kernals für Parallelkabel wie DolphinDOS meldet es
"NOT FOUND". Dann den normalen Kernal einstellen und neu starten.

Kernal, BASIC und Zeichensatz
B3 benutzt die ROMs, die dein C64 Ultimate beim Einschalten geladen
hat. Du musst nichts einrichten. Wer unter B3 einen eigenen Kernal
wählt und zurück zum eingebauten will, schaltet einmal aus und ein.

Zurück zur Original-App 1.14 im WLAN-Modul
1. B3 laden, falls sie nicht läuft. Im F1-Menü unter "WiC64"
   "Stop WiC64" wählen.
2. Im Dateibrowser C64U_ESP_STOCK_1.14.ESP auswählen, "Flash into
   ESP32" wählen und mit "Yes" bestätigen.
3. Nicht ausschalten, bis "ESP application installed. Module
   restarted." erscheint.
4. Aus- und wieder einschalten. Alles ist wieder wie vorher.

ENGLISH

B3 only runs with firmware 1.2.1. If you still have 1.1.0, use B2RM1.

This is a test version. It runs on the Ultimate 64 Elite II with
Commodore's firmware 1.2.1. We could not test it on a C64 Ultimate
because we do not own one. Feedback is welcome.

Use at your own risk. B3 itself only runs in memory and is gone after
switching off. The only permanent change is the app in the WLAN module
(ESP32), and only if you confirm it.

Installation
1. Extract the ZIP and copy everything, including the WiC64 folder, to
   the root of a USB drive. Keep the folder structure.
2. Switch the C64 Ultimate off and on again. In the file browser,
   select WiC64_C64U_B3.cfw and choose "Run Update".
3. Press F1 to open the menu, choose "WiC64", set the connection under
   "Connection" and choose "Start WiC64" or "WiC64 Portal".
4. If the installation of the ESP app is offered, confirm with "Yes"
   and wait until it reports completion. Do not switch off meanwhile.
   Then start WiC64 again. You are only asked once. If you answered
   "No", switch off and on, load the CFW again and start WiC64.

Without the ESP app only HTTP works, HTTPS needs it.
C64U_ESP_WIC64.ESP is the same app for installing by hand ("Flash into
ESP32" in the file browser) in case the offer does not appear.
The CFW has to be loaded again each time you switch the machine on.
The WiC64 settings are also lost when switching off. The ESP app stays.

If the file menu shows "Reboot before update", a CFW is already
running: switch off and on again first, then load it.

Control Center
Keep the WiC64 folder on the USB drive, the Control Center is loaded
from there. With parallel cable Kernals such as DolphinDOS it reports
"NOT FOUND". Select the normal Kernal and reboot in that case.

Kernal, BASIC and character set
B3 uses the ROMs your C64 Ultimate loaded when it was switched on.
There is nothing to set up. If you select your own Kernal while B3 is
running and want the built-in one back, switch off and on once.

Back to the original app 1.14 in the WLAN module
1. Load B3 if it is not running. In the F1 menu under "WiC64", choose
   "Stop WiC64".
2. In the file browser, select C64U_ESP_STOCK_1.14.ESP, choose "Flash
   into ESP32" and confirm with "Yes".
3. Do not switch off until "ESP application installed. Module
   restarted." appears.
4. Switch off and on again. Everything is back to the way it was.

Quellen / source: https://github.com/Retro-Modern/WiC64-Ultimate
Lizenz / license: GPL-3.0-or-later
