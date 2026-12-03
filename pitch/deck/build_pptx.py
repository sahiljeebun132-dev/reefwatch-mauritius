import json,sys,os
from pptx import Presentation
from pptx.util import Emu
d=os.path.dirname(os.path.abspath(__file__))
out=sys.argv[1]
notes=json.load(open(os.path.join(d,'notes.json')))
p=Presentation(); p.slide_width=Emu(12192000); p.slide_height=Emu(6858000)
for i,n in enumerate(notes,1):
    s=p.slides.add_slide(p.slide_layouts[6])
    s.shapes.add_picture(os.path.join(d,'out',f'slide{i}.jpg'),0,0,p.slide_width,p.slide_height)
    s.notes_slide.notes_text_frame.text=n
p.save(out); print('saved',out)
from PIL import Image
ims=[Image.open(os.path.join(d,'out',f'slide{i}.jpg')) for i in range(1,len(notes)+1)]
pdf=os.path.splitext(out)[0]+'.pdf'
ims[0].save(pdf,save_all=True,append_images=ims[1:],resolution=144); print('saved',pdf)
