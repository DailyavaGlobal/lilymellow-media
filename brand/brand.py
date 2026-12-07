import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
FR="/home/claude/fonts/Fraunces.ttf"; NU="/home/claude/fonts/Nunito.ttf"
NAVY=(16,20,44); INDIGO=(34,38,78); CREAM=(243,231,207); LAV=(184,179,217); AMBER=(232,185,138)
def font(path,size,var):
    f=ImageFont.truetype(path,size); f.set_variation_by_name(var); return f
def grad(w,h,top,bot):
    g=Image.new("RGB",(1,h))
    for y in range(h):
        t=y/(h-1); g.putpixel((0,y),tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3)))
    return g.resize((w,h))
def stars(img,n,seed,area=None,maxa=200):
    d=ImageDraw.Draw(img); r=random.Random(seed); w,h=img.size; x0,y0,x1,y1=area or (0,0,w,h)
    for _ in range(n):
        x,y=r.randrange(x0,x1),r.randrange(y0,y1); s=r.choice([1,1,1,2]); a=r.randint(90,maxa)
        d.ellipse([x-s,y-s,x+s,y+s],fill=(a,a,min(255,a+15)))
def crescent(size,col=CREAM,glow=True):
    """moon mark on transparent bg, crisp crescent + tiny star"""
    S=size*4; m=Image.new("L",(S,S),0); d=ImageDraw.Draw(m)
    r=S*0.36; cx=cy=S/2
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=255)
    d.ellipse([cx-r*0.45,cy-r*1.12,cx+r*1.55,cy+r*0.88],fill=0)
    # small 4-point star
    sx,sy,sr=cx+r*0.62,cy-r*0.38,r*0.2
    d.polygon([(sx,sy-sr),(sx+sr*0.28,sy-sr*0.28),(sx+sr,sy),(sx+sr*0.28,sy+sr*0.28),(sx,sy+sr),(sx-sr*0.28,sy+sr*0.28),(sx-sr,sy),(sx-sr*0.28,sy-sr*0.28)],fill=255)
    m=m.resize((size,size),Image.LANCZOS)
    out=Image.new("RGBA",(size,size),col+(0,)); out.putalpha(m)
    if glow:
        g=Image.new("RGBA",(size,size),col+(0,)); gm=m.filter(ImageFilter.GaussianBlur(size*0.06)).point(lambda v:int(v*0.55)); g.putalpha(gm)
        out=Image.alpha_composite(g,out)
    return out
def wordmark(text_size,col=CREAM,mark=True):
    f=font(FR,text_size,"SemiBold")
    tmp=ImageDraw.Draw(Image.new("RGB",(1,1)))
    b=tmp.textbbox((0,0),"Lily Mellow",font=f)
    tw,th=b[2]-b[0],b[3]-b[1]
    ms=int(text_size*1.25) if mark else 0; gap=int(text_size*0.3) if mark else 0
    W=ms+gap+tw+8; H=max(ms,th)+int(text_size*0.3)
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    if mark: im.alpha_composite(crescent(ms,col),(0,(H-ms)//2))
    d.text((ms+gap-b[0],(H-th)//2-b[1]),"Lily Mellow",font=f,fill=col+(255,))
    return im
if __name__=="__main__":
    # avatar 800
    A=800; av=grad(A,A,INDIGO,NAVY).convert("RGBA")
    stars(av,60,3,maxa=170)
    av.alpha_composite(crescent(560),(120,110))
    av.convert("RGB").save("avatar.png")
    # banner 2560x1440, safe area 1546x423 centered
    W,H=2560,1440; bn=grad(W,H,(12,15,36),(40,42,86)).convert("RGBA"); stars(bn,900,5,maxa=180)
    # soft hills
    d=ImageDraw.Draw(bn)
    for i,(off,c) in enumerate([(0.80,(28,30,62)),(0.88,(20,22,48))]):
        pts=[(0,H)]+[(x,H*off+math.sin(x/W*math.pi*(2+i)+i)*H*0.03) for x in range(0,W+20,20)]+[(W,H)]
        d.polygon(pts,fill=c+(255,))
    wm=wordmark(150)
    sx=(W-wm.size[0])//2; sy=H//2-wm.size[1]+10
    bn.alpha_composite(wm,(sx,sy))
    f=font(NU,54,"Medium"); tag="Sleep sounds for babies and calm music for bedtime"
    b=d.textbbox((0,0),tag,font=f); d=ImageDraw.Draw(bn)
    d.text(((W-(b[2]-b[0]))//2,H//2+40),tag,font=f,fill=LAV+(255,))
    f2=font(NU,40,"SemiBold"); t2="1 hour  ·  dark screen  ·  gentle fade-out"
    b=d.textbbox((0,0),t2,font=f2); d.text(((W-(b[2]-b[0]))//2,H//2+120),t2,font=f2,fill=AMBER+(255,))
    bn.convert("RGB").save("banner.png", quality=92)
    # watermark 150
    wmk=Image.new("RGBA",(150,150),(0,0,0,0)); wmk.alpha_composite(crescent(150,glow=False)); wmk.save("watermark.png")
    # check banner safe area overlay
    chk=bn.copy(); dd=ImageDraw.Draw(chk); dd.rectangle([(W-1546)//2,(H-423)//2,(W+1546)//2,(H+423)//2],outline=(255,0,0,255),width=4)
    chk.convert("RGB").resize((1280,720)).save("banner_check.png")
    print("ok")
