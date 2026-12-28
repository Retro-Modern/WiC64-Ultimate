# WiC64 U64E2 B6 – sources / Quellen

WiC64 2.4.4 / PORT64 1.1.4 for the Ultimate 64 Elite II with **firmware 3.16**.
For firmware 3.15 / 3.15a use B5RM3 (`../u64e2`).

## English

- `native/`: firmware sources. Base: commit `a7c16e895` of Gideon's
  [1541ultimate](https://github.com/GideonZ/1541ultimate) (firmware 3.16), plus the
  WiC64 changes from `../u64e2`.
- `esp/wic64`: app for the ESP32-S3 WLAN module (HTTPS), based on the app of firmware
  3.16; `esp/restore`: the original app 1.36. Both are built with ESP-IDF v5.3.1 as
  described in `../u64e2/README.md`.
- No KERNAL, BASIC or character ROM is included. B6 uses the ROMs configured on the
  Ultimate.
- The 6502 parts are built with the assembler in
  `native/software/6502/sidcrt/tools/`; 64tass is not needed.

Build with [xPack RISC-V GCC 11.3.0-1](https://github.com/xpack-dev-tools/riscv-none-elf-gcc-xpack/releases/tag/v11.3.0-1):

```sh
python3 build.py --toolchain /path/xpack-riscv-none-elf-gcc-11.3.0-1 \
    --work-dir build-work --esp-app U64E2_ESP_WIC64.ESP
```

`U64E2_ESP_WIC64.ESP` is part of the release package, or build it yourself with
`python3 esp/build.py wic64`.

## Deutsch

Firmware für den Ultimate 64 Elite II mit Firmware 3.16: Grundlage ist der oben genannte
Stand der Firmware 3.16, dazu die WiC64-Änderungen aus `../u64e2`. KERNAL, BASIC und
Zeichen-ROM liegen nicht bei, B6 benutzt die auf dem Ultimate eingestellten. Gebaut wird
mit dem Befehl oben; die ESP-App liegt im Paket oder entsteht mit
`python3 esp/build.py wic64` (ESP-IDF v5.3.1, siehe `../u64e2/README.md`).

Lizenztexte und Herkunft: `NOTICES.txt`, `licenses/`.
