"""Render every final PDF page and a contact sheet for visual inspection."""
from pathlib import Path
import pypdfium2 as pdfium
from pypdf import PdfReader
from PIL import Image,ImageOps,ImageDraw
root=Path(__file__).resolve().parents[1];dest=root/'paper/render';dest.mkdir(exist_ok=True)
pdf=root/'paper/main.pdf';reader=PdfReader(pdf);doc=pdfium.PdfDocument(pdf)
thumbs=[]
for i,page in enumerate(doc):
    img=page.render(scale=1.65).to_pil();img.save(dest/f'page_{i+1:02}.png')
    thumb=img.copy();thumb.thumbnail((345,470));frame=Image.new('RGB',(365,500),'#dce2e7');frame.paste(thumb,((365-thumb.width)//2,20));ImageDraw.Draw(frame).text((12,481),f'Page {i+1}',fill='black');thumbs.append(frame)
cols=3;rows=(len(thumbs)+cols-1)//cols;sheet=Image.new('RGB',(cols*365,rows*500),'#c7cfd7')
for i,thumb in enumerate(thumbs):sheet.paste(thumb,((i%cols)*365,(i//cols)*500))
sheet.save(dest/'contact_sheet.png')
text='\n\n'.join(p.extract_text() for p in reader.pages);(dest/'extracted_text.txt').write_text(text,encoding='utf-8')
print('PAGES',len(reader.pages));print('MISSING_MARKERS',text.count('??'));print('MEDIA',[list(p.mediabox) for p in reader.pages[:1]])
