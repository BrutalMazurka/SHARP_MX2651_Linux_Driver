# SHARP MX-2651 Raster PCL6 0.2.1 – český návod

Neoficiální ovladač pro CUPS 2.x. Verze 0.1.0 byla úspěšně vyzkoušena
na Kubuntu 26.04, Ubuntu 24.04 a Linux Mint 22. Nová verze obsahuje funkce,
které je zatím nutno ověřit na skutečné tiskárně. Starou frontu nemažte. Verze 0.2.1 opravuje konflikt barevných voleb
pozorovaný při testu R2. Pokud máte již nainstalovánu verzi 0.2.0, stačí
aktualizovat DEB; existující frontu SHARP_RASTER_V02 znovu nevytvářejte.

## Instalace
```sh
sudo apt install ./sharp-mx2651-raster-v02_0.2.1_all.deb
IP=192.168.1.100 # změňte na adresu tiskárny
sudo lpadmin -p SHARP_RASTER_V02 -E -v "socket://${IP}:9100" \
  -P /usr/share/ppd/sharp-raster-v02/Sharp-MX-2651-Raster-v02.ppd
lpoptions -p SHARP_RASTER_V02 -l
cupstestppd /usr/share/ppd/sharp-raster-v02/Sharp-MX-2651-Raster-v02.ppd
```
Port 9100 musí být dostupný; používejte důvěryhodnou síť (přenos není šifrován).
Balíček 0.2.1 se instaluje vedle 0.1.0, nikoli místo něj.

## Tisk
```sh
lp -d SHARP_RASTER_V02 -o ColorModel=RGB test.pdf
lp -d SHARP_RASTER_V02 -o ColorModel=Gray test.pdf
lp -d SHARP_RASTER_V02 -o ColorModel=Auto test.pdf
lp -d SHARP_RASTER_V02 -o InputSlot=Tray1 -o MediaType=Plain test.pdf
lp -d SHARP_RASTER_V02 -o InputSlot=Bypass -o MediaType=Auto test.pdf
lp -d SHARP_RASTER_V02 -o InputSlot=Manual -o Duplex=None test.pdf
lp -d SHARP_RASTER_V02 -o Resolution=300dpi test.pdf
lp -d SHARP_RASTER_V02 -o SharpQuality=Enhanced -o Resolution=600dpi test.pdf
```

- RGB = barevný rastrový tisk; Gray = vektorový monochromatický tisk.
- Auto = celý dokument se nejprve vykreslí do RGB a zkontroluje. Je-li
  nalezen byť jeden barevný pixel, vytiskne se celý dokument jako barevná
  úloha. Nejde o automatické přepínání po jednotlivých stránkách.
  Při chybě kontroly se zachovají barvy. Pro velké dokumenty vyberte
  explicitní režim: kontrola při 600 dpi zpracovává asi 104 MB RGB dat
  na stránku A4; data se průběžně čtou po blocích, nikoli ukládají na disk.
- Resolution = 300/600 dpi; SharpQuality = Standard/Enhanced. Enhanced
  použije dvojnásobné interní rozlišení se zmenšením na zvolené výstupní
  rozlišení; černobílý režim je v tomto případě také rastrový.
- InputSlot = Auto, Tray1, Tray2, Tray3, Bypass, Manual. Tray4/Tray5 pouze
  po kalibraci. Výchozí Auto zachovává chování verze 0.1.0.
- MediaType = Auto, Plain, Recycled, Letterhead, Preprinted, Prepunched,
  Colored, Heavy, Labels. Použijte skutečný typ papíru a zadejte jej
  i v nastavení zásobníku tiskárny. Štítky vyžadují ruční/boční podavač
  a jednostranný tisk, těžký papír rovněž jednostranný.
- IPP volby (např. print-color-mode, print-quality, media-source)
  přebíjejí odpovídající PPD volby, pokud jsou obě přítomné, s výjimkou
  barevného režimu. Při konfliktu výslovných barevných voleb má přednost
  černobílý tisk, potom Auto a až pak barevný tisk. Pokud je uvedena jen
  jedna volba, platí ona; výchozí nastavení PPD se použije bez obou voleb.
- Zatím tiskněte jednu kopii na úlohu. Více kopií není ověřeno.

## Zásobníky
Standardní PCL XL hodnoty: Tray1=4, Tray2=5, Tray3=7, Bypass=3, Manual=2.
Jde o předběžná mapování, nikoli o výsledky fyzického měření MX-2651.
Pokud se zvolí nesprávný zásobník, použijte Auto a pošlete referenční PRN
z Windows se stejně nastaveným PCL6 ovladačem a konkrétním zásobníkem.
Je-li zjištěna skutečná hodnota, lze ji vložit do rootem spravovaného
souboru /etc/sharp-mx2651-raster-v02/media-sources.json (0644).
Například {"bypass":19} použijte jen tehdy, pokud je tato hodnota potvrzena.
Bez kalibrace volitelné Tray4 a Tray5 záměrně odmítnou tisk.
Ruční výzva k vložení papíru závisí na firmwaru.

## Diagnostika
```sh
sudo cupsctl LogLevel=debug2
lp -d SHARP_RASTER_V02 -o ColorModel=RGB test.pdf
sudo journalctl -u cups --since "10 minutes ago"
sudo tail -n 200 /var/log/cups/error_log
sudo cupsctl --no-debug-logging
```
Před předáním logu odstraňte IP adresy, jména, hesla a citlivé názvy dokumentů.
Není nutné měnit firmware ani vymazávat funkční původní konfiguraci.

## Návrat k původní verzi
```sh
sudo lpadmin -x SHARP_RASTER_V02
sudo apt remove sharp-mx2651-raster-v02
```
Případné ručně vytvořené mapování v /etc zůstává. Starý balíček i fronta
SHARP_RASTER zůstávají zachovány.

## Zdrojový kód
```sh
python3 -m unittest discover -s tests -v
cupstestppd ppd/Sharp-MX-2651-Raster-v02.ppd
./packaging/build-deb.sh
```
Projekt obsahuje licenci MIT, anglickou dokumentaci, automatické testy a
konfiguraci GitHub Actions. Žádné soubory z Windows ani osobní data nejsou
součástí zdrojového balíčku.
