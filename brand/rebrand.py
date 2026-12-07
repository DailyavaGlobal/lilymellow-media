import sys; sys.path.insert(0,"/home/claude/brand")
import meta, make_images as mi, thumbs2 as T, brand as B
from PIL import Image, ImageDraw, ImageFont
NEW = {"shush":"Shhh for babies","rain":"Rain sounds for sleep","heart":"Slow heartbeat","ocean":"Ocean sounds for sleep",
       "brook":"Gentle stream","crickets":"Cricket night sounds","tent":"Rain on a tent",
       "med_warm":"Sleep meditation","med_dusk":"Deep meditation","med_glow":"Relaxing meditation"}
def dimmed(im, f):
    r,g,b,a=im.split(); return Image.merge("RGBA",(r.point(lambda v:int(v*f)),g.point(lambda v:int(v*f)),b.point(lambda v:int(v*f)),a))
def frame(key,t):
    w,h=1920,1080
    img=mi.sky(w,h,t["top"],t["bottom"],seed=hash(key)%1000,dim=0.55)
    img=mi.moon(img,int(w*0.72),int(h*0.28),70,t["moon"],dim=0.6)
    img=mi.accent(img,t["accent"],dim=0.6).convert("RGBA")
    wm=dimmed(B.wordmark(34),0.5)
    img.alpha_composite(wm,(w-wm.size[0]-48,h-wm.size[1]-40))
    img.convert("RGB").save(f"img/frame_{key}.png")
# thumbnail text with brand fonts
def text_block(img, key, t1, idx):
    W,H=img.size
    light_bg=(sum(T.BG[key][0])+sum(T.BG[key][1]))/6>170
    ov=Image.new("L",(W,H),0); od=ImageDraw.Draw(ov)
    for x in range(0,760): od.line([(x,0),(x,H)],fill=int(150*(1-x/760)**1.3))
    tint=Image.new("RGB",(W,H),(255,248,245) if light_bg else (8,8,20)); img.paste(tint,(0,0),ov)
    d=ImageDraw.Draw(img)
    fg=(40,30,50) if light_bg else (255,250,240); sh=(255,255,255) if light_bg else (0,0,0)
    words=t1.split(); mid=(len(words)+1)//2
    lines=[" ".join(words[:mid])," ".join(words[mid:])] if len(words)>=2 else [t1]
    size=112
    while size>50:
        f=B.font(B.NU,size,"ExtraBold")
        if max(d.textbbox((0,0),l,font=f)[2] for l in lines)<=580: break
        size-=4
    y=120 if idx%3==0 else (230 if idx%3==1 else 330)
    for l in lines:
        d.text((64,y+4),l,font=f,fill=sh); d.text((60,y),l,font=f,fill=fg); y+=int(size*1.12)
    f2=B.font(B.NU,34,"SemiBold"); d.text((62,y+14),"1 hour  ·  fades out gently",font=f2,fill=fg)
    wm=B.wordmark(30,col=(fg if not light_bg else (60,50,80)))
    img2=img.convert("RGBA"); img2.alpha_composite(wm,(W-wm.size[0]-36,H-wm.size[1]-28))
    return img2.convert("RGB")
if __name__=="__main__":
    allv=meta.V+meta.V2
    for idx,v in enumerate(allv):
        key,sound,title,phrase,ch,tags,t1,pal,acc=v
        top,bottom,mo=meta.P[pal]
        frame(key,{"top":top,"bottom":bottom,"moon":mo,"accent":acc})
        t1=NEW.get(key,t1)
        img=T.grad(*T.BG[key]); img=T.SCENES[key](img)
        img=text_block(img,key,t1,idx); img.save(f"img/thumb3_{key}.png")
    print("ok")
