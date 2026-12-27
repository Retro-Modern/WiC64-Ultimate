# Gebaut mit dem eigenen Assembler (tools/asm816.py), 64tass wird nicht
# gebraucht. tools/sidbau.py setzt die Quellen dafuer um.
PYTHON ?= python3
SIDBAU = $(PYTHON) tools/sidbau.py
TARGETDIR = target
# 1 gives the C64 Ultimate banner text
COMMODORE ?= 0

QUELLEN = $(wildcard *.asm player/*.asm player/advanced/*.asm) tools/sidbau.py tools/asm816.py
OBJECTS = $(TARGETDIR)/sidcrt.bin $(TARGETDIR)/muscrt.bin $(TARGETDIR)/musplayer.bin

all: ${TARGETDIR} ${OBJECTS}

# Immer neu: am Zeitstempel sieht make nicht, mit welchem COMMODORE eine
# vorhandene Datei gebaut ist.
.PHONY: all clean immer
immer:

$(TARGETDIR)/%.bin: %.asm $(QUELLEN) immer | $(TARGETDIR)
	$(SIDBAU) $< -o $@ -D COMMODORE=$(COMMODORE)

${TARGETDIR}:
	mkdir -p $@

clean:
	rm -rf $(TARGETDIR)
