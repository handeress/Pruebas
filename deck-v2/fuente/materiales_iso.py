import asyncio,threading,functools,shutil,math,json
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from PIL import Image,ImageDraw,ImageFont
B='/home/claude/work/matr/'
s=open('/home/claude/deck-de-avistamiento/index.html').read()
CAM={'az':-0.62,'el':0.28,'dist':5.6,'t':[1.0,1.02,1.2]}
s=s.replace("var C={az:-0.70,el:0.42,dist:9.5,t:[1.0,0.4,1.25]}","var C=%s"%json.dumps(CAM).replace('"',''))
for a in ("dibujaTri(B.terreno);","dibujaLin(B.curvas,[0.47,0.50,0.38,0.9],M);","dibujaLin(B.curvas10,[0.30,0.33,0.22,1.0],M);","dibujaLin(B.lindero,[0.75,0.10,0.55,1.0],M);"):
    assert a in s; s=s.replace(a,"")
s=s.replace("clearColor(0,0,0,0)","clearColor(1,1,1,1)")
s=s.replace("if(g.lcnt){o.lcnt=g.lcnt;o.l=buf(dec(g.l,Float32Array));}","if(g.lcnt){var L0=dec(g.l,Float32Array),K=[];for(var q=0;q<L0.length;q+=6){var ok=true;for(var r=0;r<6;r+=3){if(L0[q+r]<-0.3||L0[q+r]>2.3||L0[q+r+2]<-0.3||L0[q+r+2]>2.8)ok=false;}if(ok)for(var r=0;r<6;r++)K.push(L0[q+r]);}o.lcnt=K.length/3;o.l=buf(new Float32Array(K));}")
open(B+'index.html','w').write(s)
class Q(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',8777),functools.partial(Q,directory=B));threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        pg=await b.new_page(viewport={"width":1000,"height":900},device_scale_factor=2)
        await pg.goto("http://localhost:8777/index.html",wait_until="networkidle");await pg.wait_for_timeout(2500)
        await pg.evaluate("document.getElementById('pista').style.display='none';document.querySelector('.controles').style.display='none';document.querySelector('.portada').style.background='#fff';var q=document.getElementById('ampliar');if(q)q.style.display='none'")
        cv=await pg.query_selector('#modelo')
        for o in ('0','1'):
            await pg.click('button[data-opc="%s"]'%o);await pg.wait_for_timeout(1500)
            await cv.screenshot(path=B+'r%s.png'%o)
        wh=await pg.evaluate("[document.getElementById('modelo').clientWidth,document.getElementById('modelo').clientHeight]")
        json.dump(wh,open(B+'wh.json','w'))
        await b.close()
asyncio.run(main())
W,H=json.load(open(B+'wh.json'))
def proj(P):
    ce=math.cos(CAM['el']);t=CAM['t'];e=[t[0]+CAM['dist']*ce*math.sin(CAM['az']),t[1]+CAM['dist']*math.sin(CAM['el']),t[2]-CAM['dist']*ce*math.cos(CAM['az'])]
    z=[e[i]-t[i] for i in range(3)];l=math.hypot(*z);z=[v/l for v in z];u=[0,1,0]
    x=[u[1]*z[2]-u[2]*z[1],u[2]*z[0]-u[0]*z[2],u[0]*z[1]-u[1]*z[0]];l=math.hypot(*x);x=[v/l for v in x]
    y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]]
    d=[P[i]-e[i] for i in range(3)];cx=sum(d[i]*x[i] for i in range(3));cy=sum(d[i]*y[i] for i in range(3));cz=sum(d[i]*z[i] for i in range(3))
    f=1/math.tan(0.31);a=W/H
    nx=cx*f/a/(-cz);ny=cy*f/(-cz)
    return ((nx+1)/2*W*2,(1-ny)/2*H*2)
