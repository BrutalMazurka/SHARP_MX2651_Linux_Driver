from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,A3,A5,landscape
from pathlib import Path
import argparse
parser = argparse.ArgumentParser(description="Generate synthetic hardware test PDFs (requires reportlab)")
parser.add_argument("output", nargs="?", default="hardware-fixtures")
p = Path(parser.parse_args().output)
p.mkdir(parents=True, exist_ok=True)
def make(name, size, count, color_pages):
    c=canvas.Canvas(str(p/name),pagesize=size,pageCompression=1,invariant=1)
    w,h=size
    for i in range(1,count+1):
        c.setFillGray(0);c.setStrokeGray(0)
        c.setLineWidth(.7);c.rect(28,28,w-56,h-56)
        c.setFont('Helvetica-Bold',18);c.drawCentredString(w/2,h-65,'TOP / HORNI OKRAJ')
        c.setFont('Helvetica',12);c.drawCentredString(w/2,h-88,f'{name} | page {i} / {count}')
        c.drawCentredString(w/2,h-105,f'{w*25.4/72:.0f} x {h*25.4/72:.0f} mm')
        c.line(45,h-120,w-45,h-120)
        colors=[('BLACK',(0,0,0)),('RED',(1,0,0)),('GREEN',(0,1,0)),('BLUE',(0,0,1)),('CYAN',(0,1,1)),('MAGENTA',(1,0,1)),('YELLOW',(1,1,0))] if i in color_pages else [('GRAY 20%',(.2,)*3),('GRAY 50%',(.5,)*3),('GRAY 80%',(.8,)*3)]
        y=h-160; bw=min(90,(w-120)/2)
        for label,(r,g,b) in colors:
            if i in color_pages:c.setFillColorRGB(r,g,b)
            else:c.setFillGray(r)
            c.rect(48,y-12,bw,18,stroke=1,fill=1)
            c.setFillGray(0);c.setFont('Helvetica',10);c.drawString(58+bw,y-6,label)
            y-=28
        c.setFillGray(0);c.setFont('Helvetica',12)
        c.drawCentredString(w/2,54,'BOTTOM / DOLNI OKRAJ')
        c.showPage()
    c.save()
make('mono-A4.pdf',A4,1,set())
make('color-A4.pdf',A4,1,{1})
make('duplex-A4.pdf',A4,2,{2})
make('mixed-10pages-A4.pdf',A4,10,{2,5,10})
make('size-A3.pdf',A3,1,{1})
make('size-A5.pdf',A5,1,{1})
make('landscape-A4.pdf',landscape(A4),1,{1})
