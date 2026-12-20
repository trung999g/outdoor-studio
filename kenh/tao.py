from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os
S='stories/'
def load(p):
    return Image.open(S+p).convert('RGB')
def fit(im,w,h):
    r=max(w/im.width,h/im.height);im=im.resize((int(im.width*r)+1,int(im.height*r)+1))
    x=(im.width-w)//2;y=(im.height-h)//2;return im.crop((x,y,x+w,y+h))
W,H=2560,1440
ban=Image.new('RGB',(W,H))
srcs=['gieng-lang/images/bc-gieng.png','ben-pha/images/bc-benpha.png','gieng-lang/images/bc-sanglang.png']
w=W//3
for i,p in enumerate(srcs):
    ban.paste(fit(load(p),w+2,H),(i*w,0))
ban=ImageEnhance.Brightness(ban).enhance(0.55)
# vignette
v=Image.new('L',(W,H),0);d=ImageDraw.Draw(v);d.ellipse((-400,-300,W+400,H+300),fill=255);v=v.filter(ImageFilter.GaussianBlur(250))
dark=Image.new('RGB',(W,H),(5,5,10));ban=Image.composite(ban,dark,v)
d=ImageDraw.Draw(ban)
def font(sz,bold=True):return ImageFont.truetype('C:/Windows/Fonts/'+('arialbd.ttf' if bold else 'arial.ttf'),sz)
def ctext(y,t,f,fill,glow=None):
    b=d.textbbox((0,0),t,font=f);x=(W-(b[2]-b[0]))//2
    if glow:
        for dx in(-3,0,3):
            for dy in(-3,0,3):d.text((x+dx,y+dy),t,font=f,fill=glow)
    d.text((x,y),t,font=f,fill=fill)
ctext(600,'CHUYẾN THUYỀN ÂM PHỦ',font(108),(235,225,205),(0,0,0))
ctext(740,'Truyện ma Việt · Hình ảnh AI · Tập mới mỗi ngày',font(44,False),(200,70,60),(0,0,0))
ban.save('kenh/banner.jpg',quality=92)
av=fit(load('ben-pha/images/bc-bosong.png'),800,800);av=ImageEnhance.Brightness(av).enhance(0.6)
d=ImageDraw.Draw(av)
f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',120)
for t,y in(('THUYỀN',250),('ÂM PHỦ',400)):
    b=d.textbbox((0,0),t,font=f);x=(800-(b[2]-b[0]))//2
    for dx in(-3,3):
        for dy in(-3,3):d.text((x+dx,y+dy),t,font=f,fill=(0,0,0))
    d.text((x,y),t,font=f,fill=(235,225,205))
av.save('kenh/avatar.png')
