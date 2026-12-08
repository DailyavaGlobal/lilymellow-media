import math, random
from PIL import Image, ImageDraw, ImageFilter
from brand import font, crescent, stars, FR, NU

W,H=2560,1440
SW,SH=1546,423
GOLD=(214,184,132); CHAMP=(236,220,190); MIST=(150,150,196); CREAM=(243,231,207)

def radial(w,h,cx,cy,r,col,alpha):
    m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=alpha)
    m=m.filter(ImageFilter.GaussianBlur(r*0.45))
    lay=Image.new("RGBA",(w,h),col+(0,)); lay.putalpha(m); return lay

# base: deep midnight vertical gradient
base=Image.new("RGB",(1,H))
for y in range(H):
    t=y/(H-1)
    top=(7,9,24); mid=(18,20,48); bot=(10,11,28)
    if t<0.55: a=t/0.55; c=tuple(int(top[i]*(1-a)+mid[i]*a) for i in range(3))
    else: a=(t-0.55)/0.45; c=tuple(int(mid[i]*(1-a)+bot[i]*a) for i in range(3))
    base.putpixel((0,y),c)
bn=base.resize((W,H)).convert("RGBA")

# soft glows
bn.alpha_composite(radial(W,H,W//2,H//2,620,(70,66,130),120))
bn.alpha_composite(radial(W,H,W//2-560,H//2-40,260,(232,200,150),55))

# fine stars, denser outside the text block
stars(bn,700,11,maxa=150)
r=random.Random(4); d=ImageDraw.Draw(bn)
for _ in range(40):
    x,y=r.randrange(0,W),r.randrange(0,H)
    if abs(x-W/2)<SW/2 and abs(y-H/2)<SH/2: continue
    s=r.choice([2,3]); d.ellipse([x-s,y-s,x+s,y+s],fill=(255,244,220,200))

# low mist bands
for i,(off,alpha) in enumerate([(0.74,70),(0.82,90),(0.9,120)]):
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    pts=[(0,H)]+[(x,H*off+math.sin(x/W*math.pi*(1.6+i*0.7)+i*1.3)*H*0.025) for x in range(0,W+20,20)]+[(W,H)]
    ld.polygon(pts,fill=(12,13,32,alpha+100))
    bn.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))

d=ImageDraw.Draw(bn)
cx,cy=W//2,H//2

# moon mark left in safe area, wordmark right of it
moon=crescent(250,CHAMP)
wf=font(FR,150,"SemiBold")
txt="Lily Mellow"
b=d.textbbox((0,0),txt,font=wf); tw,th=b[2]-b[0],b[3]-b[1]
gap=40
total=250+gap+tw
x0=cx-total//2
ytop=cy-178
bn.alpha_composite(moon,(x0,ytop-30))
d.text((x0+250+gap-b[0],ytop+10-b[1]),txt,font=wf,fill=CREAM+(255,))

# gold hairline with diamond
ly=cy+30; half=330
d.line([(cx-half,ly),(cx-18,ly)],fill=GOLD+(210,),width=2)
d.line([(cx+18,ly),(cx+half,ly)],fill=GOLD+(210,),width=2)
d.polygon([(cx,ly-9),(cx+9,ly),(cx,ly+9),(cx-9,ly)],fill=GOLD+(255,))

# tagline, tracked
def tracked(text,f,y,col,track):
    widths=[d.textlength(ch,font=f) for ch in text]
    total=sum(widths)+track*(len(text)-1)
    x=cx-total/2
    for ch,w in zip(text,widths):
        d.text((x,y),ch,font=f,fill=col); x+=w+track

tracked("Sleep sounds and calm music for deep rest",font(NU,50,"Medium"),cy+62,CHAMP+(255,),2)
tracked("rain  ·  brown noise  ·  ocean  ·  meditation  ·  lullabies",font(NU,34,"SemiBold"),cy+140,GOLD+(255,),4)

bn.convert("RGB").save("banner.png",quality=94)
chk=bn.copy(); dd=ImageDraw.Draw(chk)
dd.rectangle([(W-SW)//2,(H-SH)//2,(W+SW)//2,(H+SH)//2],outline=(255,0,0,255),width=4)
chk.convert("RGB").resize((1280,720)).save("banner_check.png")
bn.crop(((W-SW)//2,(H-SH)//2,(W+SW)//2,(H+SH)//2)).convert("RGB").save("banner_safe.png")
print("ok")
