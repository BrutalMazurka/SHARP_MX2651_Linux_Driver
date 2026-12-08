# Praktický testovací návod

## Příprava
Vygenerujte testovací dokumenty: `python3 tests/hardware/generate.py hardware-fixtures` (vyžaduje reportlab); poté vstupte do adresáře `hardware-fixtures`. Příkazy používají jednu kopii,
standardní kvalitu a normální papír. Pokud se objeví požadavek na chybějící
nebo nesprávný papír, úlohu zrušte; nepotvrzujte náhradu jiným formátem.
`Q=SHARP_RASTER_V02`

## C1–C4: ověření barevného režimu
```sh
Q=SHARP_RASTER_V02
lp -d "$Q" -o ColorModel=RGB -o print-color-mode=color -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 color-A4.pdf
lp -d "$Q" -o ColorModel=Gray -o print-color-mode=monochrome -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 color-A4.pdf
lp -d "$Q" -o ColorModel=Auto -o print-color-mode=auto -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 mono-A4.pdf
lp -d "$Q" -o ColorModel=Auto -o print-color-mode=auto -o Duplex=None -o PageSize=A4 -o InputSlot=Tray1 color-A4.pdf
```
C1 má být barevný, C2 monochromatický, C3 šedý s volbou mono v logu,
C4 barevný s volbou color. Použití shodných IPP a PPD voleb izoluje
základní renderování od případného konfliktu nastavení klienta.

Pro C3 a C4 sledujte log filtru (samotný šedý vzhled nepotvrzuje volbu mono). Pokud log neobsahuje INFO, lze dočasně zapnout diagnostiku CUPS; po testu obnovte původní nastavení.

```sh
sudo grep -E 'Color selection|Conflicting color options|Automatic color mode selected' /var/log/cups/error_log | tail -30
```

## R11 – Duplex

Každý příkaz má vytvořit jeden list se dvěma očíslovanými stranami.

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o ColorModel=RGB -o print-color-mode=color -o MediaType=Plain -o Duplex=DuplexNoTumble -o sides=two-sided-long-edge duplex-A4.pdf
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o ColorModel=RGB -o print-color-mode=color -o MediaType=Plain -o Duplex=DuplexTumble -o sides=two-sided-short-edge duplex-A4.pdf
```

První list se čte převrácením po dlouhé hraně (jako kniha), druhý po
krátké hraně (jako kalendář). Horní nápis má být při tom vždy nahoře.

## R12 – rozměry a orientace

```sh
lp -d "$Q" -o PageSize=A3 -o InputSlot=Tray2 -o Duplex=None -o sides=one-sided size-A3.pdf
# Vložte správný A5 papír do bočního zásobníku a nastavte jeho formát na tiskárně.
lp -d "$Q" -o PageSize=A5 -o InputSlot=Bypass -o Duplex=None -o sides=one-sided size-A5.pdf
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o Duplex=None -o sides=one-sided landscape-A4.pdf
```

Pokud A5 nemáte, přeskočte jej. Kontrolujte správný formát a orientaci;
rámeček musí být kompletní, bez ořezu. Landscape PDF je již orientováno
na šířku, proto nepřidávejte další volbu landscape.

## R13 – více stran a automatický režim

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o Duplex=None -o sides=one-sided -o ColorModel=Auto -o print-color-mode=auto -o Resolution=300dpi mixed-10pages-A4.pdf
```

Všech 10 stran musí být ve správném pořadí; 2, 5, 10 mají barevné boxy,
ostatní jen šedé. Celá úloha používá barevnou větev.

## R14 – ochrana proti nepodporovanému zásobníku

Provádějte pouze pokud nemáte vlastní mapování Tray4.

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray4 -o media-source=tray-4 mono-A4.pdf
lpstat -p "$Q"
lpstat -o "$Q"
sudo tail -n 60 /var/log/cups/error_log
```

Očekává se chybový stav filtru, žádný výtisk. Pokud úloha zůstane čekat,
zrušte ji příkazem cancel s jejím ID. Pokud je fronta pozastavena,
po zrušení úlohy ji obnovte: `sudo cupsenable "$Q"`.

## R15 – zrušení dlouhé úlohy

```sh
lp -d "$Q" -o PageSize=A4 -o InputSlot=Tray1 -o ColorModel=RGB -o print-color-mode=color -o Resolution=600dpi -o SharpQuality=Enhanced mixed-10pages-A4.pdf
# Ihned po odeslání použijte skutečné ID vypsané lp, např.:
# cancel SHARP_RASTER_V02-123
lpstat -o "$Q"
```

Pokud se úloha stihne odeslat do tiskárny, může se vytisknout: tento
test má ověřit zrušení během rasterizace, ne po přenosu do tiskárny.
Poté ověřte běžný další tisk. Před sdílením logu odstraňte osobní údaje.
