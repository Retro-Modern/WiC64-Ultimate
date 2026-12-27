# WiC64 C64U B3 – sources / Quellen

WiC64 2.4.4 / PORT64 1.1.4 for the Commodore C64 Ultimate with **firmware 1.2.1**.

## English

- `native/`: firmware sources. Base: commit `ef84bdd5` of
  [jusii/prkl_ultimate](https://github.com/jusii/prkl_ultimate) (state of
  firmware 1.2.1, based on Gideon's
  [1541ultimate](https://github.com/GideonZ/1541ultimate)), plus the WiC64
  changes from `../u64e2`.
- `esp/wic64`: app for the ESP32-S3 WLAN module (HTTPS), `esp/restore`: the
  original app 1.14. Both are built with ESP-IDF v5.3.1 as described in
  `../u64e2/README.md`.
- No KERNAL, BASIC or character ROM is included. B3 uses the ROMs the installed
  firmware loaded at power-on.
- The 6502 parts are built with the assembler in
  `native/software/6502/sidcrt/tools/`; 64tass is not needed.

Build with [xPack RISC-V GCC 11.3.0-1](https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases/tag/v11.3.0-1):

```sh
python3 build.py --toolchain /path/xpack-riscv-none-elf-gcc-11.3.0-1 \
    --work-dir build-work --esp-app C64U_ESP_WIC64.ESP
```

`C64U_ESP_WIC64.ESP` is part of the release package, or build it yourself with
`python3 esp/build.py wic64`. With the packaged file the result is identical to the
released CFW (sha256 `f3cc2a9e…f455`, built on macOS arm64).

## Deutsch

Firmware für den C64 Ultimate mit Firmware 1.2.1: Grundlage ist der oben genannte
Stand der Firmware 1.2.1, dazu die WiC64-Änderungen aus `../u64e2`. KERNAL, BASIC und
Zeichen-ROM liegen nicht bei, B3 benutzt die beim Einschalten geladenen. Gebaut wird
mit dem Befehl oben; die ESP-App liegt im Paket oder entsteht mit
`python3 esp/build.py wic64` (ESP-IDF v5.3.1, siehe `../u64e2/README.md`).

Lizenztexte und Herkunft: `NOTICES.txt`, `licenses/`.
