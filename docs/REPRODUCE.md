# Reproducing the vector color incompatibility

This is a locally reproducible issue on the tested Sharp MX-2651, not a
claim that every printer or firmware has the problem. Input contains no
private document or Windows data. Replace IP with the printer address.

```sh
cat > colors.ps <<'PS'
%!PS
<< /PageSize [595 842] >> setpagedevice
/Helvetica findfont 12 scalefont setfont
/box {
 /label exch def /y exch def /b exch def /g exch def /r exch def
 r g b setrgbcolor 50 y 120 40 rectfill
 0 setgray 190 y 15 add moveto label show
} def
0 0 0 740 (BLACK) box
1 0 0 670 (RED) box
0 1 0 600 (GREEN) box
0 0 1 530 (BLUE) box
0 1 1 460 (CYAN) box
1 0 1 390 (MAGENTA) box
1 1 0 320 (YELLOW) box
0.5 0.5 0.5 250 (GRAY 50%) box
0.8 0.8 0.8 180 (GRAY 80%) box
showpage
PS
gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pxlcolor -r600 -sOutputFile=vector.prn colors.ps
gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfimage24 -r600 -sOutputFile=raster.pdf colors.ps
gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pxlcolor -r600 -sOutputFile=raster.prn raster.pdf
nc -N -w 10 "$IP" 9100 < vector.prn
nc -N -w 10 "$IP" 9100 < raster.prn
```

Observed with Ghostscript 10.06.0: vector prints black, green, blue and
cyan as black; red, magenta and yellow disappear; grays are correct.
Raster prints in color. A Windows PCL6 stream printed correctly even with
Ghostscript PJL. Replacing Ghostscript PJL with Windows PJL did not help.
Changing the declared protocol or RGB array count encoding did not help.
The exact incompatible vector operator remains unknown. Include your
firmware and version details in a bug report; do not attach private jobs.
