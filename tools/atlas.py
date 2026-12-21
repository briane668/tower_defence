import os;os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'parts'))
from PIL import Image,ImageOps;import numpy as np,json,colorsys
P={
'archer':{'F':.12,'mirror':True,'parts':{
 'head':{'pv':[150,375]},
 'torso':{'pv':[150,380],'neck':[148,25],'sf':[150,95],'sb':[55,105]},
 'uarm':{'pv':[85,40],'end':[115,300]},'farm':{'pv':[30,80],'end':[290,85]},
 'thigh':{'pv':[95,40],'end':[110,330]},'shin':{'pv':[75,30],'end':[80,335]}}},
'zombie':{'F':.1,'parts':{
 'head':{'pv':[200,440]},
 'torso':{'pv':[175,480],'neck':[170,20],'sf':[230,110],'sb':[90,110]},
 'uarm':{'pv':[100,40],'end':[85,360]},'farm':{'pv':[80,30],'end':[150,500]},
 'thigh':{'pv':[110,40],'end':[100,440]},'shin':{'pv':[100,30],'end':[110,500]}}},
'orc':{'F':.11,'parts':{
 'head':{'pv':[200,470]},
 'torso':{'pv':[160,360],'neck':[170,20],'sf':[230,80],'sb':[90,80]},
 'uarm':{'pv':[120,60],'end':[110,410]},'farm':{'pv':[130,30],'end':[120,430]},
 'thigh':{'pv':[100,40],'end':[100,360]},'shin':{'pv':[100,30],'end':[90,450]},
 'club':{'pv':[80,110],'end':[470,110]}}},
'warg':{'F':.1,'parts':{
 'body':{'pv':[480,230],'hip':[230,250],'sh':[760,250],'neck':[870,190],'tailp':[70,170],'seat':[430,80]},
 'head':{'pv':[150,260]},'tail':{'pv':[310,30]},
 'bu':{'pv':[200,50],'end':[150,420]},'bl':{'pv':[110,25],'end':[110,290]},
 'fu':{'pv':[170,50],'end':[170,370]},'fl':{'pv':[80,25],'end':[80,300]}}},
'skel':{'F':.13,'parts':{
 'head':{'pv':[115,360]},
 'torso':{'pv':[165,440],'neck':[175,20],'sf':[235,95],'sb':[95,95]},
 'uarm':{'pv':[110,40],'end':[70,290]},'farm':{'pv':[35,40],'end':[320,290]},
 'thigh':{'pv':[70,40],'end':[80,400]},'shin':{'pv':[90,40],'end':[90,400]},
 'sword':{'pv':[120,110],'end':[590,105]}}},
'necro':{'F':.15,'parts':{
 'head':{'pv':[150,270]},
 'torso':{'pv':[125,290],'neck':[150,25],'sf':[150,75],'sb':[80,75]},
 'uarm':{'pv':[110,30],'end':[50,240]},'farm':{'pv':[30,40],'end':[320,110]},
 'thigh':{'pv':[60,30],'end':[60,315]},'shin':{'pv':[60,30],'end':[60,280]},
 'staff':{'pv':[95,330],'end':[85,40]},'book':{'pv':[195,160]}}},
'ogre':{'F':.12,'parts':{
 'head':{'pv':[65,190]},
 'torso':{'pv':[230,420],'neck':[215,20],'sf':[380,120],'sb':[90,150]},
 'uarm':{'pv':[195,70],'end':[130,330]},'farm':{'pv':[65,60],'end':[240,420]},
 'thigh':{'pv':[150,40],'end':[100,340]},'shin':{'pv':[90,35],'end':[85,300]},
 'club':{'pv':[80,190],'end':[960,160]}}},
}
def shift(im,hue,sf):
    if hue==0 and sf>=.95:return im
    a=np.asarray(im).astype(float)/255;rgb=a[...,:3]
    mx=rgb.max(-1);mn=rgb.min(-1);s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0);dm=np.maximum(mx-mn,1e-6)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    h=np.where(mx==r,((g-b)/dm)%6,np.where(mx==g,(b-r)/dm+2,(r-g)/dm+4))*60
    red=((h<18)|(h>338))&(s>.3)&(a[...,3]>0)
    out=a.copy()
    for y,x in zip(*np.nonzero(red)):
        hh,ll,ss=colorsys.rgb_to_hls(*rgb[y,x]);out[y,x,:3]=colorsys.hls_to_rgb(((hh*360+hue)%360)/360,ll,ss*sf)
    return Image.fromarray((out*255).astype(np.uint8),'RGBA')
def small(im,F):
    w,h=im.size;return im.convert('RGBa').resize((max(1,round(w*F)),max(1,round(h*F))),Image.LANCZOS).convert('RGBA')
pieces={};meta={}
VARS={'p':(215,.6),'c0':(0,1),'c1':(95,.45),'c2':(36,.62),'c3':(285,.45),'c4':(180,.5)}
for ch,cfg in P.items():
    F=cfg['F']
    for pn,pts in cfg['parts'].items():
        im=Image.open(f'{ch}_{pn}.png').convert('RGBA');w,h=im.size
        pts=dict(pts)
        if cfg.get('mirror'):
            im=ImageOps.mirror(im);pts={k:[w-1-v[0],v[1]] for k,v in pts.items()}
        base={'F':F,'w':w,'h':h,**pts}
        if ch=='archer' and pn in('torso','uarm','thigh'):
            for v,(hu,sf) in VARS.items():
                key=f'{ch}_{pn}_{v}';pieces[key]=small(shift(im,hu,sf),F);meta[key]=dict(base)
        else:
            key=f'{ch}_{pn}';pieces[key]=small(im,F);meta[key]=dict(base)
for i in range(12):
    im=Image.open(f'bones_f{i}.png').convert('RGBA');w,h=im.size;key=f'bone{i}';pieces[key]=small(im,.07);meta[key]={'F':.07,'w':w,'h':h,'pv':[w//2,h//2]}
for i in range(8):
    im=Image.open(f'blood_b{i}.png').convert('RGBA');w,h=im.size;key=f'blood{i}';pieces[key]=small(im,.22);meta[key]={'F':.22,'w':w,'h':h}
OLD=Image.open('sprites_old.png').convert('RGBA');om=json.load(open('old_meta.json'))
for k,v in om.items():
    r=v['r'];pieces[k]=OLD.crop((r[0],r[1],r[0]+r[2],r[1]+r[3]));meta[k]={kk:vv for kk,vv in v.items() if kk!='r'}
W=512;x=y=rowh=0;pos={}
for k in sorted(pieces,key=lambda k:-pieces[k].size[1]):
    pw,ph=pieces[k].size
    if x+pw+2>W:x=0;y+=rowh+2;rowh=0
    pos[k]=(x,y);x+=pw+2;rowh=max(rowh,ph)
at=Image.new('RGBA',(W,y+rowh))
for k,(px,py) in pos.items():
    at.paste(pieces[k],(px,py));meta[k]['r']=[px,py,*pieces[k].size]
at.save('../../sprites.png')
json.dump(meta,open('../../sprites.json','w'),separators=(',',':'))
print(at.size,len(meta))
