# Isométrico sin textos + puntos de las flechas (normalizados) para la sección "Cómo se construye"
import json,math,numpy as np
from PIL import Image
B='/home/claude/work/matr/'
exec(open('/home/claude/work/materiales_iso.py').read().split("class Q(")[0].replace("open(B+'index.html','w').write(s)",""))
W,H=json.load(open(B+'wh.json'))
exec("def proj"+open('/home/claude/work/materiales_iso.py').read().split("def proj")[1])
base=[('Piso en teca',(1.3,1.30,1.6)),
      ('Pilote en eucalipto',(0.05,0.55,0.28)),
      ('Vigas en pino quemado',(1.0,1.18,0.0)),
      ('Brazos en pino quemado',(0.55,0.80,0.35)),
      ('Pernos galvanizados',(0.05,1.18,0.255))]
bar=[('Parales de baranda en pino',(1.95,1.95,-0.04)),
     ('Pasamanos en teca',(1.4,2.11,0.01)),
     ('Varilla corrugada',(1.4,1.557,-0.04))]
out={}
for o,items in (('0',base),('1',base+bar)):
    im=Image.open(B+'r%s.png'%o).convert('RGB');a=np.array(im).astype(int)
    g=(a[:,:,2]>182)&(a[:,:,0]-a[:,:,2]<40)&(a.min(2)>175);a[g]=255;im=Image.fromarray(a.astype('uint8'));nz=np.where((a<245).any(2))
    y0,y1,x0,x1=nz[0].min(),nz[0].max(),nz[1].min(),nz[1].max();p=30
    x0-=p;y0-=p;x1+=p;y1+=p;cw,ch=x1-x0,y1-y0
    c=Image.new('RGB',(cw,ch),'white');c.paste(im,(-x0,-y0));k=900/cw;c=c.resize((900,round(ch*k)),Image.LANCZOS)
    n='iso_sin.jpg' if o=='0' else 'iso_baranda.jpg';c.save('img/'+n,quality=86)
    out[o]={'img':'img/'+n,'w':900,'h':c.size[1],'p':[[t,round((proj(P)[0]-x0)/cw,4),round((proj(P)[1]-y0)/ch,4)] for t,P in items]}
    print(n,c.size)
json.dump(out,open('fuente/datos/iso_html.json','w'),ensure_ascii=False);print(json.dumps(out,ensure_ascii=False))
