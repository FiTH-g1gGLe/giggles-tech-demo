from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np
U='/mnt/user-data/uploads/'
src={'box_front':'cb0a44e4','pkg_back':'75dfdb75','device_top':'391395b9','remote':'1aa77db4','hdmi':'3f732fe6','ir':'b65d94c2','psu':'75b88a27'}
def wb(name):
    o=np.array(Image.open(U+src[name]+'-image.jpg').convert('RGB')).astype(np.float32)
    a=np.array(Image.open('cut/'+name+'.png'))[...,3]
    bg=o[a<5]; lum=bg.mean(1); ref=bg[lum>np.percentile(lum,70)].mean(0)
    return ref.mean()/ref   # gains neutralising the bedsheet (lighting cast)
def fix(name):
    im=Image.open('cut/'+name+'.png').convert('RGBA')
    if name=='device_top':
        m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((362,740,1226,1560),100,fill=255)
        r,g,b,a=im.split(); lum=np.array(im.convert('L')); keep=np.where(lum<135,255,0).astype(np.uint8); keep=np.array(Image.fromarray(keep).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5))); a=Image.fromarray(np.minimum(np.minimum(np.array(a),np.array(m)),keep).astype(np.uint8)); im=Image.merge('RGBA',(r,g,b,a))
    arr=np.array(im).astype(np.float32); g=wb(name)
    rgb=np.clip(arr[...,:3]*g,0,255)
    # gentle levels on subject pixels
    sub=rgb[arr[...,3]>200]; lo=min(np.percentile(sub,0.5),12); hi=max(np.percentile(sub,99.5),238)
    hi=np.percentile(sub,98.5) if name in('box_front','pkg_back') else hi
    rgb=np.clip((rgb-lo)*255/max(hi-lo,1),0,255)
    out=Image.fromarray(np.dstack([rgb,arr[...,3]]).astype(np.uint8),'RGBA')
    out=out.crop(out.getbbox())
    rgb_=out.convert('RGB').filter(ImageFilter.UnsharpMask(2,60,2)); out=Image.merge('RGBA',(*rgb_.split(),out.split()[3]))
    out=ImageEnhance.Brightness(out).enhance(1.04) if name in('box_front','pkg_back') else out
    return out
def stage(obj,S=1600,fill=0.78,bg=(255,255,255)):
    o=obj.copy(); o.thumbnail((int(S*fill),int(S*fill)),Image.LANCZOS)
    c=Image.new('RGB',(S,S),bg); x=(S-o.width)//2; y=(S-o.height)//2
    sh=Image.new('L',(S,S),0); d=ImageDraw.Draw(sh)
    d.ellipse((x+o.width*0.08,y+o.height-o.height*0.04,x+o.width*0.92,y+o.height+o.height*0.06),fill=70)
    sh=sh.filter(ImageFilter.GaussianBlur(S*0.02))
    c.paste(Image.new('RGB',(S,S),(0,0,0)),(0,0),sh); c.paste(o,(x,y),o); return c
import os; os.makedirs('web',exist_ok=True)
F={}
for n in src:
    F[n]=fix(n); F[n].save(f'web/{n}-cutout.webp',quality=90,method=6)
    stage(F[n]).save(f'web/a14-green-{n}.webp',quality=86,method=6)
    stage(F[n]).save(f'web/a14-green-{n}.jpg',quality=90)
# in-the-box flat lay (approx real proportions, cm)
W,H=2400,1600; L=Image.new('RGB',(W,H),(255,255,255)); ppc=62
def put(name,cm,x,y,rot=0):
    o=F[name].rotate(rot,expand=True,resample=Image.BICUBIC) if rot else F[name]
    s=cm*ppc/max(o.size); o=o.resize((int(o.width*s),int(o.height*s)),Image.LANCZOS)
    sh=Image.new('L',(W,H),0); sh.paste(o.split()[3].point(lambda v:v*0.35),(x+8,y+14)); sh=sh.filter(ImageFilter.GaussianBlur(14))
    L.paste((0,0,0),(0,0,W,H),sh); L.paste(o,(x,y),o); return o.size
put('device_top',11,260,330)
put('remote',19,1040,180)
put('psu',8.5,1430,230)
put('hdmi',13,1760,170)
put('ir',12,1350,980)
L.save('web/a14-green-in-the-box.webp',quality=86,method=6); L.save('web/a14-green-in-the-box.jpg',quality=90)
print(sorted(os.listdir('web')))
