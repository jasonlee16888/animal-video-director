#!/usr/bin/env python3
"""First to Brake. A deterministic, frame-addressable pixel stage. No assets, fonts or network."""
import argparse
from math import pi, sin, cos, exp
from pathlib import Path
from tempfile import TemporaryDirectory
from random import Random
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageColor

W, H, FPS, DURATION = 384, 216, 24, 20
NEAREST = Image.Resampling.NEAREST
TAU = pi * 2
SNOW = '#edfff9'
DARK = '#101334'

def clamp(x, low=0, high=1):
    return max(low, min(high, x))

def smooth(a, b, t):
    u = clamp((t - a)/(b - a))
    return u*u*(3 - 2*u)

def mix(a, b, u):
    return a + (b-a)*u

def rgb(s):
    return ImageColor.getrgb(s)

def lerp(a, b, u):
    return tuple(round(mix(x,y,u)) for x,y in zip(rgb(a),rgb(b)))

def paste(dst, obj, x, y):
    dst.paste(obj, (round(x), round(y)), obj)

def sparkle(d, x, y, r=2, c=SNOW):
    x,y = round(x),round(y)
    d.line((x,y-r,x,y+r),c)
    d.line((x-r,y,x+r,y),c)
    if r>=3: d.rectangle((x-1,y-1,x+1,y+1),c)
    d.point((x,y),'#ffffff')

def box(d,x,y,w,h,c):
    d.rectangle((round(x),round(y),round(x+w-1),round(y+h-1)),c)

def snowflake(d,x,y,r):
    a=round(r*.68)
    for i in range(6):
        u=pi/6+i*pi/3
        xf,yf=round(x+r*cos(u)),round(y+r*sin(u))
        d.line((x,y,xf,yf),'#ffffff',2 if r>7 else 1)
        for j in (-1,1):
            bx,by=x+a*cos(u),y+a*sin(u)
            d.line((bx,by,bx+.34*r*cos(u+j),by+.34*r*sin(u+j)), '#e6fdff')
    d.rectangle((x-1,y-1,x+1,y+1),'#fffdf5')

# SKY. Ten-bit colours are graded before snapping them to compact dither ramps.
def ramp(val, control):
    keys, colours=zip(*control)
    cols=np.array([rgb(s) for s in colours])
    return np.stack([np.interp(val,keys,chan) for chan in cols.T],axis=-1)

class Fjord:
    def __init__(self,seed,twilight=False):
        self.seed=seed
        self.twilight=twilight
        rng=Random(seed)
        self.stars=[(rng.uniform(-20,W+20),rng.uniform(0,129),rng.random(),rng.random()) for _ in range(325)]
        self.flakes=[(rng.random(),rng.random(),rng.random(),rng.random()) for _ in range(100)]
        self.glints=[(rng.random(),rng.random(),rng.random()) for _ in range(230)]
        X,Y=np.meshgrid(np.arange(W),np.arange(H))
        self.X,self.Y=X,Y
        self.dither=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.-.5,(H//4,W//4))
        self.back=mountain_layer(seed+71,0)
        self.ridge=mountain_layer(seed+719,1)
        self.shore=mountain_layer(seed+217,2)
        self.ice=ice_layer(seed+12)

    def backdrop(self,t,cam,skyline,moonx,moony,zoom):
        X,Y=self.X,self.Y
        y=Y*(141/skyline)
        x=X+cam*.018
        u=t*.26
        if self.twilight:
            sky=[(0,'#251a5b'),(35,'#5942a3'),(85,'#b167ad'),(121,'#ff9883'),(141,'#ffda8a')]
            ribbon=[(0,'#ff94d4'),(.33,'#ffB0b1'),(.91,'#A66fff'),(1.55,'#5351c7')]
        else:
            sky=[(0,'#121737'),(19,'#1e2258'),(50,'#273379'),(95,'#3755a3'),(121,'#736bbb'),(141,'#f4aebc')]
            ribbon=[(0,'#2affb8'),(.25,'#29ecd9'),(.66,'#0cb5c6'),(1,'#5351c7'),(1.5,'#6352bb')]
        field=ramp(y,sky)
        # Two independent curtains, their foot is sharp and their upper edges scatter.
        for k in (1,0):
            end = (63 + 21*np.sin(x*.011+u*.8+.4+k*3.4)
                    + 8*np.sin(x*.031-u*.47+k*.4)
                    + 3*np.sin(x*.058+u*.46+k*.3) - .02*x - k*22
                    + 5*np.sin(x*.009+u*1.3)**5)
            warp=x+Y*.20+k*173+9*np.sin(u+x*.023)+5*np.sin(u*.95+x*.055)
            a=(end-y)/(35+k*12+13*np.sin(x*.021-1+u))
            rays=.79+.07*np.cos(1.8*warp)+.06*np.cos(.59*warp)+.065*np.sin(.21*warp)+.085*np.cos(.173*warp)
            alpha=np.exp(-np.abs(a)*np.where(a>=0,1.43,19))*rays
            alpha*=.74+.26*np.sin(warp*.017+u)
            c=ramp(a,ribbon)
            field+=((c-field*.48)*alpha[...,None])*(1-k*.33)
        radius=14*zoom**.35
        dist=((X-moonx)**2+(Y-moony)**2)**.5
        halo=np.exp(-.069*np.maximum(0,dist-radius))*.79
        field+=halo[...,None]*np.array([110.,78.,22.])
        colours=np.uint8(np.clip(np.floor(field/5 + self.dither[...,None]+.5)*5,0,255))
        canvas=Image.fromarray(colours)
        d=ImageDraw.Draw(canvas)
        for i,(sx,sy,s,f) in enumerate(self.stars):
            xx=round((sx-cam*.012)%(W+10))-5
            yy=round(sy*skyline/141)
            lum=sin(f*20+t*3)
            if s>.95 and lum>.22:
                sparkle(d,xx,yy,1+int(lum>.87),'#fffad2' if f>.5 else '#c5f8ff')
            elif s+lum*.2>.17:
                d.point((xx,yy),'#bff3fc' if lum+s>.27 else '#768fc9')
        r=round(radius)
        d.ellipse((moonx-r-1,moony-r-1,moonx+r+1,moony+r+1),'#ffa67d')
        d.ellipse((moonx-r,moony-r,moonx+r,moony+r),'#fff3c6')
        for i,(dx,dy,w,h) in enumerate([(-8,-7,7,3),(-9,-4,5,3),(-4,-9,4,2),(2,6,5,2),(-7,6,2,1),(5,-6,3,2)]):
            box(d,moonx+dx,moony+dy,w,h,'#ffdfac')
        d.arc((moonx-r,moony-r,moonx+r,moony+r),166,325,'#fffee9',2)
        # A distant broken cloud bank behind all three mountain layers.
        rng=Random(53)
        for i in range(42):
            cx=round((rng.randrange(520)-cam*.05-t*2)%520)-90
            cy=int(skyline+rng.randrange(-59,-13))
            if abs(moony-cy)<r+3 and cx<moonx+r and cx+75>moonx-r:continue
            col='#fbb8bd' if cy>skyline-26 else ('#c081b6' if self.twilight else '#846cc0')
            d.line((cx,cy,cx+rng.randrange(8,75),cy),col)
            if i%4==0:
                d.line((cx-7,cy+1,cx+20,cy+1),col)
        for layer,off in ((self.back,.10),(self.ridge,.20),(self.shore,.36)):
            phase=round(cam*off)%layer.width
            for b in (-phase,layer.width-phase):
                paste(canvas,layer,b,skyline-layer.height)
        return canvas

    def water(self,img,t,cam,y0,y1,mx):
        d=ImageDraw.Draw(img)
        span=max(1,y1-y0)
        for j in range(span):
            col=lerp('#2994bf','#203d82',j/span)
            d.line((0,y0+j,W,y0+j),col)
        d.line((0,y0,W,y0),'#89efe4')
        for i,(a,b,c) in enumerate(self.glints):
            xx=round((a*(W+40)-cam*.38*sin(b)*1.54+t*3.2)%(W+40))-20
            yy=y0+round(b*span)
            ln=round((3+b*10)*(.8+.35*sin(t*3+97*c)))
            if abs(xx-mx)<29*(b+.31)+5*sin(i*2.7):
                col=['#ffc791','#ffe0bb','#fd9bb3','#d174b7'][i%4]
            else:col=['#48bfcf','#3ca1c2','#36c1d8','#3d6092','#275590','#5dd5d8'][i%6]
            d.line((xx,yy,xx+ln,yy),col)
        rng=Random(33)
        for i in range(12):
            x=round((rng.randint(-50,500)-cam*.52+t*2.4)%540)-69
            y=y0+int((.14+.70*rng.random())*span)
            w=rng.randint(13,50)
            h=max(2,w//11)
            d.polygon([(x,y),(x+w*.42,y-h-1),(x+w,y-2),(x+w-4,y+1),(x+5,y+1)],'#5eb4da')
            d.polygon([(x,y),(x+w*.38,y-h-1),(x+w,y-2),(x+w*.6,y-1),(x+w*.50,y-2)],'#d0fffd')
            d.line((x+4,y+2,x+w-2,y+2),'#3a65a2')
            d.line((x+2,y+3,x+w//2,y+3),'#bfeefc')

    def stage(self,t,cam,ground,zoom,mx,my):
        shore=int(ground-23*zoom**.63)
        horizon=int(shore-31*zoom**.3)
        canvas=self.backdrop(t,cam,horizon,round(mx),round(my),zoom)
        self.water(canvas,t,cam,horizon,shore,mx)
        scaled=round(self.ice.width*zoom)
        phase=round(cam*zoom-W/2)%scaled
        for dx in range(-phase,W,scaled):
            # Sample the visible tile rather than enlarging the entire strip.
            left=max(0,-dx)
            right=min(W-dx,scaled)
            if right<=left:continue
            visible=self.ice.resize((right-left,self.ice.height),NEAREST,
                                    box=(left*self.ice.width/scaled,0,right*self.ice.width/scaled,self.ice.height))
            paste(canvas,visible,dx+left,shore-6)
        return canvas

    def snowfall(self,d,t,cam,front=False):
        for i,(a,b,c,s) in enumerate(self.flakes):
            if (s>.82)!=front:continue
            x=round((W*a+9*sin(4*a+t*c*2)-cam*(.22+.99*s)-t*(9+12*s))%(W+10))-4
            y=round((H*b+t*(5+s*20))%(H+8))-3
            if front and i%3==0:
                d.line((x,y,x+2,y-1),SNOW,2)
            elif (not front) and i%19==0:sparkle(d,x,y,1)
            else: d.point((x,y),'#fffdf3' if s>.36 else '#ace5f4')

def mountain_layer(seed,plane):
    rng=Random(seed)
    width,height=874,122
    canvas=Image.new('RGBA',(width,height))
    d=ImageDraw.Draw(canvas)
    pal=[
        ('#7467af','#625ca5','#ec9db6','#ffd0b0','#bf8dc3','#8774bd'),
        ('#424a97','#353c82','#7fbfd9','#ffe6bc','#62bedb','#5469ad'),
        ('#232d6a','#1b255f','#4484b4','#8cc5db','#3878a6','#343d83')
    ][plane]
    # Angular ridges are built as rock planes around a summit, each has its own snowcap.
    def mountain(px,hi,hr,hl):
        y=height-hi
        ax=px-hl
        bx=px+hr
        verts=[(ax,height),(px-hl*.61,y+hi*.47),(px-hl*.56,y+hi*.48),(px-hl*.25,y+hi*.2),
               (px-hl*.19,y+hi*.18),(px,y),(px+hr*.21,y+hi*.2),(px+hr*.25,y+hi*.16),
               (px+hr*.65,y+hi*.54),(px+hr*.71,y+hi*.56),(bx,height)]
        d.polygon(verts,pal[0])
        ridge=[(px,y),(px-2,y+.23*hi),(px-6,y+.26*hi),(px-9,y+.48*hi),(px-1,y+.57*hi),(px+3,height)]
        d.polygon([*ridge,(bx,height),*verts[:5:-1]],pal[1])
        d.polygon([*verts[1:6],(px-5,y+.27*hi),(px-9,y+.24*hi),(px-hl*.43,y+.66*hi),(px-hl*.37,y+.42*hi),(ax+hl*.13,height-6)],pal[2])
        d.polygon([*verts[2:6],(px-hl*.21,y+hi*.35),(px-hl*.20,y+hi*.24),(px-hl*.49,y+hi*.54)],pal[3])
        d.polygon([*verts[5:10],(px+hr*.39,y+.45*hi),(px+hr*.26,y+.29*hi),(px+hr*.19,y+.38*hi),(px+2,y+.17*hi)],pal[5])
        d.line(verts[3:9],pal[4])
        d.line(verts[1:6],pal[3])
        for f in range(14):
            tx=rng.uniform(-.71,.71)
            ty=abs(tx)+rng.uniform(.24,.62)
            fx=px+tx*(hl if tx<0 else hr)
            fy=hi*ty+y
            d.line((fx,fy,fx+tx*rng.randint(3,16),fy+rng.randint(2,8)),pal[rng.choice([0,1,5,5])])
    if plane==0:
        for x in range(-10,width+45,38):mountain(x,rng.randint(28,69),rng.randint(45,98),rng.randint(35,94))
    elif plane==1:
        for x in range(9,width+40,68):
            hi=int(20+41*(.5+.5*cos((x-35)*.017)))+rng.randint(-8,21)
            mountain(x,max(20,hi),rng.randint(43,92),rng.randint(59,96))
    else:
        for x in range(-12,width+50,47):mountain(x,rng.randint(7,37),rng.randint(38,70),rng.randint(32,76))
        for x in range(-4,width,5):
            box(d,x,height-rng.randint(1,4),rng.randint(3,13),4,'#4382b9')
    return canvas

def ice_layer(seed):
    rng=Random(seed)
    width=820
    canvas=Image.new('RGBA',(width,162))
    d=ImageDraw.Draw(canvas)
    for y in range(8,162):
        col=lerp('#8ae1ef','#b4e8ff',min(1,y/55)) if y<55 else lerp('#516bce','#142051',(y-55)/107)
        d.line((0,y,width,y),col)
    for i in range(142):
        x=rng.randint(-30,width)
        y=rng.randrange(4,9)
        w=rng.randrange(12,50)
        d.polygon([(x,11),(x+w*.25,y),(x+w*.5,y),(x+w,10)],rng.choice(['#d1ffff','#eaffff','#b9e6fa']))
    for i in range(360):
        x,y=rng.randrange(-30,width),rng.randrange(11,52)
        w=rng.randrange(3,42)
        c=rng.choice(['#8bd3f4','#9cdffc','#ace9fd','#e1ffff','#b1effa'])
        d.line((x,y,x+w,y),c)
        if i%8==0:d.line((x+w//2,y-1,x+w,y-1),c)
    for i in range(95):
        x,y=rng.randrange(-36,width),rng.randrange(44,56)
        w,h=rng.randrange(10,53),rng.randrange(6,35)
        d.polygon([(x,y),(x+w,y),(x+w*.45,y+h),(x+w*.16,y+h*.56)],rng.choice(['#2268a8','#584baa','#295eac','#408dd1']))
        d.polygon([(x,y),(x+w*.27,y),(x+w*.45,y+h)],'#39bada')
        d.polygon([(x-4,y),(x+w*.6,y-rng.randrange(2,9)),(x+w,y),(x+w*.45,y+3)],rng.choice(['#e4fffd','#86ddf7','#b2f3ff']))
    for i in range(72):
        x,y=rng.randrange(-36,width),rng.randrange(71,109)
        d.polygon([(x-5,163),(x,y),(x+12,y+15),(x+20,y-5),(x+48,163)],rng.choice(['#19285d','#1a2253','#25346e']))
    return canvas

# ACTORS. Draw in a pixel grid relative to the contact foot. Pose changes feet,
# torso, flippers, blink, beak, hat and scarf independently, never a single still.
def penguin(kind,phase=0,mode='run',amount=0,wind=0,eyes='normal',cry=0,tilt=0):
    chick=kind==2
    chief=kind==1
    tile=Image.new('RGBA',(104,100))
    d=ImageDraw.Draw(tile)
    x,y=49,82
    def poly(a,col=DARK):
        d.polygon([(round(x+u),round(y+v)) for u,v in a],col)
    def ell(a,b,c,e,col):d.ellipse((round(x+a),round(y+b),round(x+c),round(y+e)),col)
    def line(a,col=DARK):d.line([(round(x+u),round(y+v)) for u,v in a],col)
    def rect(a,b,c,e,col):d.rectangle((round(x+a),round(y+b),round(x+c),round(y+e)),col)
    if chick:
        navy,blue,lit,rim='#5370a0','#789bcb','#b6def2','#d1f8ff'
    else:
        navy,blue,lit,rim='#171f4a','#25326a','#3c5390','#719dd2'
    def wing(px,py,angle,size):
        def p(shape,col):
            pts=[(px+size*a*cos(angle)-b*sin(angle),py+size*a*sin(angle)+b*cos(angle)) for a,b in shape]
            poly(pts,col)
        p([(-3,1),(-2,-4),(6,-4),(12,-2),(18,2),(18,4),(14,5),(6,4),(0,3)],DARK)
        p([(-2,-2),(6,-3),(12,-1),(17,3),(10,3),(3,1)],blue)
        p([(-1,-2),(6,-3),(12,-1),(16,2),(7,0)],lit)
        p([(0,2),(3,0),(12,3),(5,3)],navy)
    if mode=='slide':
        for offset in (1,-1):
            ft=-14+3*offset+round(2*sin(phase*TAU+offset))
            poly([(-17,-5),(-26,ft-2),(-33,ft-3),(-36,ft-2),(-36,ft+3),(-29,ft+4),(-21,-4)])
            poly([(-20,-7),(-27,ft),(-34,ft-1),(-34,ft+2),(-28,ft+3),(-21,-5)],'#e56922')
            line([(-35,ft),(-30,ft)],'#ffcf39')
        ell(-25,-25,16,-1,DARK)
        ell(-24,-24,15,-2,lit)
        ell(-23,-20,16,-2,'#c9edf6')
        ell(-19,-16,15,-3,'#fff9ef')
        poly([(-24,-13),(-23,-18),(-19,-21),(-12,-23),(3,-23),(10,-17),(-12,-13)],blue)
        wing(-4,-12,pi+.26+.19*sin(phase*TAU),1.15)
        x+=13
        y+=13+round(sin(phase*TAU))
    else:
        # Grounded two-phase walk cycle. The stance foot moves back at gait speed.
        f0=phase%1
        foots=[]
        for side in [1,-1]:
            f=(f0+.5*(side==-1))%1
            if mode=='run' or (mode=='sneeze' and amount<0):
                fx=side*5+round(6-24*f if f<.5 else 24*f-18)
                fy=round(-4*max(0,-sin(TAU*f)))
            elif mode=='skid':fx,fy=side*5+round(7*amount),0
            elif mode=='fly':fx,fy=side*6-1,round(-1-3*sin(TAU*phase*2+side*1.7))
            else:fx,fy=side*5,0
            foots.append((fx,fy))
        for fx,fy in foots:
            poly([(fx-4,fy-8),(fx+2,fy-8),(fx+3,fy-5),(fx+7,fy-4),(fx+9,fy-2),(fx+9,fy-1),(fx+7,fy),(fx-5,fy),(fx-5,fy-3)])
            poly([(fx-3,fy-6),(fx+1,fy-6),(fx+3,fy-4),(fx+6,fy-3),(fx+7,fy-2),(fx+7,fy-1),(fx-4,fy-1),(fx-4,fy-2)],'#e4673a')
            poly([(fx+1,fy-5),(fx+4,fy-3),(fx+6,fy-2),(fx-2,fy-2)],'#ffb534')
            rect(fx+2,fy-3,fx+4,fy-3,'#ffe078')
        y+=round(-2*abs(sin(TAU*phase))) if mode=='run' else 0
        if mode=='skid':x-=round(4*amount);y+=round(4*amount)
        if mode=='sneeze':x+=round(4*amount);y+=round(3*max(0,amount))
        if mode=='fly':y-=1
        sw=sin(TAU*phase)
        if mode=='skid':a=.92-1.97*amount
        elif mode=='sneeze':a=.76-.9*amount
        elif mode=='fly':a=sw*.38-.44
        elif mode=='run':a=1.28+.56*sw
        elif mode=='cheer':a=1.3-2.58*amount
        else:a=1.18
        wing(11,-21,a,.93)
        # Tail feather
        poly([(-12,-12),(-21,-12),(-17,-7),(-10,-5)])
        poly([(-12,-11),(-19,-11),(-15,-8),(-11,-8)],blue)
        # Torso and snowy belly.
        ell(-16,-36,15,-3,DARK)
        ell(-15,-35,14,-4,navy)
        ell(-15,-33,10,-4,blue)
        poly([(-14,-14),(-15,-20),(-11,-29),(-6,-31),(-11,-22)],lit)
        ell(-9,-33,14,-4,'#81a8da')
        ell(-7,-32,14,-6,'#d1ecfc')
        ell(-5,-30,14,-8,'#fff8dc')
        ell(-2,-30,14,-10,'#fffdf3')
        line([(11,-25),(14,-21),(14,-17)],'#ffda98')
        if chick:
            for ax,ay in ((-5,-18),(-3,-12),(2,-10),(3,-15),(8,-14)):
                line([(ax,ay),(ax+1,ay+1),(ax+2,ay)],'#b2d1e7')
        if chief:
            # Offset waves along scarf tails. Individual ribbon pixels are reauthored
            # at each joint rather than stretching a bitmap.
            for back in (True,False):
                coords=[]
                span=25 if back else 31
                for n in range(span):
                    u=n/(span-1)
                    yy=-25+round((3 if back else 0)+u*(4*sin(wind*1.57-u*6+back*2)+(4 if back else -3)))
                    coords.append((-10-n,yy))
                h=4 if back else 5
                poly([(a,b-1) for a,b in coords]+[(a,b+h) for a,b in coords[::-1]])
                for n,(a,b) in enumerate(coords[:-1]):
                    rect(a,b,a,b+h-1,'#af2041' if back else '#ed3939')
                    if not back: rect(a,b,a,b,'#ff9153')
                    if n in [span-7,span-8]:rect(a,b,a,b+h-1,'#ffc260')
    # The head moves on a different arc from the body.
    oldx,oldy=x,y
    x+=2+round(tilt)
    if mode=='skid':x-=round(2*amount)
    if mode=='sneeze':x+=round(4*amount);y+=round(4*amount)
    if mode=='cheer':y-=round(3*amount)
    head='#182247' if not chick else '#2e3960'
    ell(-16,-47,15,-17,DARK)
    rect(-15,-35,14,-25,DARK)
    ell(-15,-46,14,-18,head)
    ell(-15,-46,13,-21,'#253361' if not chick else '#485c8b')
    ell(-14,-45,14,-20,head)
    line([(-15,-34),(-14,-38),(-11,-42),(-7,-45),(-2,-46)],'#5f93c7')
    line([(-10,-43),(-8,-44),(-6,-45),(-3,-45)],'#82e9ed')
    line([(5,-45),(10,-42),(13,-38),(14,-35)],'#ffba66')
    if not chief and not chick:
        poly([(-8,-26),(-10,-33),(-6,-36),(-1,-32),(-2,-23)],'#ffae36')
        line([(-8,-31),(-7,-34),(-6,-34)],'#ffe177')
    # Face mask.
    ell(-7,-37,10,-21,'#82b2d8')
    ell(0,-38,14,-22,'#fff5cf')
    ell(-6,-37,11,-22,'#fffdf4')
    ell(-3,-38,8,-29,'#fffdf4')
    ell(9,-37,14,-26,'#ffedc2')
    line([(-5,-34),(-6,-31),(-6,-28),(-4,-25)],'#ceeafa')
    # eye
    ex=3+int(eyes=='right')*2-int(eyes=='back')*3
    ey=-33+(1 if eyes=='down' else (-1 if eyes=='up' else 0))
    if eyes in ['shut','happy','squeeze']:
        if eyes=='happy':
            line([(ex-3,ey+2),(ex-1,ey),(ex+1,ey),(ex+3,ey+2)])
            line([(ex-2,ey+2),(ex,ey),(ex+2,ey+2)])
        elif eyes=='squeeze':
            line([(ex-3,ey-2),(ex+2,ey+1),(ex-3,ey+3)])
            line([(ex-3,ey-1),(ex+1,ey+1),(ex-3,ey+2)])
        else:rect(ex-2,ey+1,ex+2,ey+2,DARK)
    else:
        if eyes in ['surprise','back','up']:
            ell(ex-4,ey-3,ex+4,ey+5,'#ffffff')
        ell(ex-2,ey-2,ex+2,ey+3,DARK)
        rect(ex-1,ey-1,ex,ey,'#ffffff')
        rect(ex+1,ey+2,ex+1,ey+2,'#527ec9')
    rect(-4,-28,0,-27,'#ffad95')
    rect(-4,-28,-3,-28,'#ff8f8b')
    # Split beak. Plastic orange highlight on the top.
    b=round(4*cry)
    poly([(10,-31),(19,-32),(18,-29+b),(13,-27+b),(10,-28)])
    poly([(11,-29),(18,-30+b),(14,-28+b),(11,-28+b)],'#ff6338')
    poly([(10,-31),(13,-34),(18,-33),(21,-31),(21,-30),(11,-30)])
    poly([(11,-31),(13,-33),(17,-32),(19,-31)],'#ffad1d')
    line([(12,-32),(16,-32)],'#ffe267')
    rect(12,-31,18,-31,'#ffab20')
    if chick:
        # Honey-coloured knitted pom hat.
        hy=round(-1.4*sin(wind))
        ell(-15,-55,12,-36,DARK)
        ell(-14,-54,11,-37,'#dd5630')
        ell(-11,-54,11,-38,'#f59b25')
        poly([(-10,-51),(-5,-54),(4,-54),(10,-49),(10,-44),(5,-45),(-2,-46)],'#ffd747')
        for k in range(-11,11,4):line([(k,-46),(k+2,-51)],'#e88429')
        rect(-17,-46,14,-40,DARK)
        rect(-16,-45,13,-41,'#ffad24')
        rect(-10,-45,13,-44,'#ffdc58')
        for k in range(-14,13,3): rect(k,-44,k,-41,'#e87521')
        rect(7,-44,10,-42,'#fff0b3')
        ell(-11,-61+hy,-1,-51+hy,DARK)
        ell(-10,-60+hy,-2,-52+hy,'#f79928')
        ell(-9,-60+hy,-2,-54+hy,'#fff5b3')
    x,y=oldx,oldy
    if chief:
        poly([(-14,-28),(-10,-27),(0,-25),(14,-26),(15,-20),(8,-18),(-5,-18),(-15,-21)])
        poly([(-13,-26),(-2,-24),(13,-25),(14,-21),(6,-19),(-5,-19),(-14,-22)],'#b22240')
        poly([(-12,-26),(-1,-24),(13,-25),(13,-22),(7,-21),(-7,-22)],'#ff4836')
        line([(-2,-24),(6,-24),(12,-25)],'#ffae50')
        ell(-16,-27,-9,-20,DARK)
        ell(-15,-26,-10,-21,'#e22432')
        rect(-14,-25,-11,-24,'#ff6743')
    if mode=='slide':return tile
    if mode=='run':a=1.07+.66*sw
    elif mode=='fly':a=-.53-.27*sin(TAU*phase)
    wing(-9,-20,pi-a,1)
    return tile

def place(dst,obj,px,py,scale,rotation=0,flip=False):
    if flip:obj=obj.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    dx=55 if flip else 49
    if abs(rotation)>1:
        obj=obj.rotate(rotation,resample=NEAREST,center=(dx,60))
    w,h=round(obj.width*scale),round(obj.height*scale)
    obj=obj.resize((w,h),NEAREST)
    paste(dst,obj,px-dx*scale,py-82*scale)

# KINEMATICS. The jamming front travels towards decreasing world X.
# Ground speed is integrated, so the flock never switches lanes or teleports.
RUN=82.0
STOP=5.6
TOSS=13.7
LAND=16.7

class Relay:
    def __init__(self,count):
        self.count=count
        self.hit=[STOP, *[6.25+i*(11.35-6.25)/(count-2) for i in range(count-1)]]
        self.slopes=[RUN*(s-STOP)+36*i for i,s in enumerate(self.hit)]
        self.ramp=self.x(count-1,11.65)-37
        self.finish=self.x(0,LAND)+88

    def x(self,i,t):
        dt=t-self.hit[i]
        # The braking phase is 0.16 s, then one second of complete stillness.
        if dt<0:return RUN*t-self.slopes[i]
        f=min(dt,.16)
        return RUN*self.hit[i]-self.slopes[i]+RUN*(f-f*f/.32)+max(dt-1.18,0)*13.

    def chick(self,t):
        u=(t-TOSS)/(LAND-TOSS)
        if u<0:
            dt=t-TOSS
            x=self.ramp+162.*dt+16.*dt*dt
            height=20.*max(0,(x-self.ramp+50)/50.)**1.82
            return x,height
        if u<=1:return mix(self.ramp,self.finish,u), (1-u)*20+(528+max(0,self.count-12)*9)*u*(1-u)
        return self.finish+11*(1-exp(-10*(t-LAND))),0

    def camera(self,t):
        # Constant screen direction, distinct framing for each action beat.
        lead=self.x(0,t)
        cx,alt=self.chick(t)
        if t<3.4:
            u=smooth(0,3.4,t)
            z=mix(1.67,1.02,u)
            x=lead+(192-mix(145,302,u))/z
            y=171-12*u
            mx,my=341-t*7,38
        elif t<6.20:
            z=2.72+.57*smooth(4.4,5.49,t)-.46*smooth(5.54,5.64,t)
            x=lead+13-4*smooth(3.4,4.6,t)
            y=191+9*smooth(4.4,5.45,t)
            mx,my=336-7*t,35
        elif t<11.5:
            # Track the brake wave, which travels against the walking direction.
            ix=(t-6.25)*(self.count-2)/(11.35-6.25)+1
            if t<8.58:
                z=1.81-.55*smooth(6.20,8.58,t)
                x=RUN*STOP-36*ix-9
                y=176
                mx,my=313+(t-6.2)*6,47
            else:
                z=.83-.15*smooth(8.58,11.5,t)
                x=RUN*STOP-36*ix+14+87*smooth(9.3,11.5,t)
                y=159
                mx,my=269+(t-8.58)*7,46
        elif t<TOSS:
            z=2.00-.50*smooth(12.5,13.7,t)
            x=cx+(192-mix(72,170,smooth(11.5,13.7,t)))/z
            y=176
            mx,my=318-(t-11.5)*27,53
        elif t<16.28:
            u=smooth(13.7,16.3,t)
            z=.91-.23*sin(u*pi)
            x=cx+(192-mix(68,290,u))/z
            y=173
            mx,my=301-48*u,52
        else:
            u=smooth(16.3,17,t)
            z=1.36+.45*smooth(16.28,16.7,t)+.35*smooth(17.6,19.3,t)
            x=self.finish+(192-mix(236,230,u))/z
            y=179
            mx,my=332-(t-16.3)*3,37
        # Brief, decaying recoil only on hard contact.
        for contact,power in ((STOP,5),(LAND,7),(TOSS,2)):
            q=t-contact
            if 0<q<.35:
                y+=power*sin(q*43)*exp(-10*q)
                x+=power*cos(q*57)*exp(-9*q)/z
        return x,round(y),z,round(mx),round(my)

def ice_shadow(d,x,y,z,w=1):
    for dy,wd,h,c in [(1,23,3,'#79b9e9'),(0,17,2,'#5c87c8'),(0,13,1,'#424e92')]:
        wd*=z*w
        h*=z*w
        d.ellipse((x-wd,y+dy-h,x+wd,y+dy+h),c)

def puff(d,x,y,z,age,seed,count=26,sign=1,power=1,duration=.59):
    if age<0 or age>duration:return
    rng=Random(seed)
    f=age/duration
    for i in range(count):
        a=rng.uniform(.1,1.85)*sign
        m=rng.uniform(.21,1.4)*power
        dx=m*(sin(a)*27*f)+rng.uniform(-5,5)
        dy=-(1-f)*f*54*m+rng.uniform(-3,1)
        px=x+dx*z
        py=y+dy*z
        r=max(0,round(z*rng.uniform(.26,3.1)*(1-f)*power))
        if r>=2:
            d.ellipse((px-r,py-r,px+r,py+r),'#d2faff')
            d.ellipse((px-r,py-r,px+r-1,py+r-1),SNOW)
        elif r and i%4==0:sparkle(d,px,py,r+1)
        elif r:d.rectangle((px-r,py-r,px+r,py+r),'#ffffff')
        elif i%2==0:d.point((px,py),'#ecffff')

def impact(d,x,y,z,q,seed,orange=False):
    if q<0 or q>.3:return
    base=['#fffce6','#fff7c2','#ffb137','#ff6352'] if orange else [SNOW,'#f7fdff','#9cfcff','#7de1ff']
    rng=Random(seed)
    for i in range(4):
        a=i*.68-2.5+rng.random()*.32
        u=q/.3
        w=4+13*u
        length=6*(1-u)
        x0,y0=x+cos(a)*z*w,y+sin(a)*z*w
        x1,y1=x+cos(a)*z*(w+length),y+sin(a)*z*(w+length)
        d.line((x0,y0,x1,y1),base[i],max(1,round(2.4*z*(1-u))))

def mound(d,x,y,z,size,mirror=False):
    # A ridge of loose powder appears behind the braking mass.
    if size<=0:return
    def verts(points):
        return [(round(x+a*z*(-1 if mirror else 1)),round(y+b*z*size)) for a,b in points]
    d.polygon(verts([(-56,0),(-28,-7),(-18,-11),(-8,-18),(-2,-21),(5,-20),(17,-9),(22,-8),(35,1),(17,4),(-39,3)]),'#4799c7')
    d.polygon(verts([(-56,-1),(-36,-5),(-19,-12),(-10,-18),(-3,-21),(5,-21),(17,-10),(24,-8),(34,0),(6,2),(-34,2)]),'#bceeff')
    d.polygon(verts([(-56,-1),(-27,-9),(-20,-14),(-10,-18),(-3,-22),(6,-21),(14,-13),(18,-11),(11,-10),(3,-11),(-9,-7),(-16,-7),(-23,-4),(-41,0)]),SNOW)
    d.line(verts([(-45,-4),(-26,-10),(-20,-14),(-6,-21),(4,-22)]),'#ffffff',max(1,round(z)))
    for k in range(13):
        u=-35+k*5
        v=round(sin(k*7)*3-2)
        p=verts([(u,v)])[0]
        d.line((p[0],p[1],p[0]+(k%4+1)*z,p[1]),['#75cdf5',SNOW,'#ffffff'][k%3])

def breath(d,x,y,t,z):
    for n in range(24):
        a=t-n*.004
        if a<0 or a>.36:continue
        b=a/.36
        px=x+z*(4+b*(38+15*sin(n)))
        py=y+z*(1+b*(9+16*cos(n)))
        r=round(z*(1-b)*(1.1+.6*(1+sin(7*n))))
        if r>0:d.ellipse((px-r,py-r,px+r,py+r),SNOW)
        elif n%3==0:d.point((px,py),SNOW)

def trail(d,x,y,t,z):
    if t<TOSS or t>LAND:return
    u=(t-TOSS)/(LAND-TOSS)
    for n in range(27):
        q=t-TOSS-.037*n
        if q<0:continue
        a=u-.011*n
        dx=x-(4+n*3.)*z
        dy=y+sin(n*8-t*11)*z*(2+n*.43)+(1-2*a)*n*1.5*z
        if n%4==0:
            sparkle(d,dx,dy,max(1,round((3-n*.08)*z)),('#ffda6d','#fffff0')[int(n%8==0)])
        else:d.point((dx,dy),SNOW)

def render(f,land,actors):
    t=f/FPS
    # Pose accents hold for two frames, foot-plant compensation runs at 24 fps.
    p=(f//2)*2/FPS
    cam,gy,z,mx,my=actors.camera(t)
    def X(x):return round((x-cam)*z+W/2)
    canvas=land.stage(t,cam,gy,z,mx,my)
    d=ImageDraw.Draw(canvas)
    land.snowfall(d,t,cam)
    for i in range(15):
        if sin(i*4.37+t*7)>.81:
            sparkle(d,((i*85-cam)*z)%W,gy+round((i%3-1)*9*z**.43),1+(i%2),'#ffffff')
    if .35<t<1.55:
        # A quiet meteor echoes the direction of the skaters.
        a=(t-.35)/1.20
        x0=77+a*196
        y0=9+a*46
        for i in range(round(14*sin(a*pi))):
            d.line((x0-i*3,y0-i*.71,x0-i*3-2,y0-i*.71),lerp('#fffdd5','#5f71ae',i/14))
        sparkle(d,x0,y0,round(2*sin(a*pi)),'#fffecc')
    # Polar powder catches the back light in the close tracking shot.
    if 11.58<t<13.72:
        for i in range(10):
            xs=(int(91*i-392*t))%420-18
            yy=80+(31*i)%127
            d.line((xs,yy,xs+6+(i*3)%21,yy),'#d4f7fb')
    if t>=11.25:
        mound(d,X(actors.ramp),gy,z,smooth(11.27,11.61,t))
    ax,high=actors.chick(t)
    for j in range(actors.count):
        wx=actors.x(j,t)
        sx=X(wx)
        if sx< -55*z or sx>W+45*z:continue
        sz=z*(1 if j==0 else [.99,.95,1.04,1.00,.92][j%5])
        sy=gy+round([0,1,-1,0,-1][j%5]*z)
        ice_shadow(d,sx,sy,sz)
        dt=p-actors.hit[j]
        mode='run'
        amount,cry,tilt=0,0,0
        phase=(wx/24+.31*j)%1
        face='shut' if (p+j*.773+.52)%3.6<.085 else 'normal'
        angle=0
        if dt>1.18:
            if t>TOSS and abs(wx-ax)<94:face='up';cry=.74
            if t>=LAND and j==0:face='surprise';cry=.8
        elif dt>=-.18:
            amount=smooth(-.18,.04,dt)*(1-smooth(.11,.44,dt))
            mode='skid'
            face='squeeze' if .04<dt<.36 else 'surprise'
            cry=.66*amount
            if dt>.38:mode='stand'
            if .37<dt<.66:tilt=1
        if j==0 and STOP-.88<=t<STOP+.6:
            # Inhale, compress, burst. The eye closes before the head pitches.
            mode='sneeze'
            amount=-.73*smooth(-.85,-.14,dt)+1.78*smooth(-.08,.07,dt)-1.05*smooth(.11,.46,dt)
            face='squeeze' if -.35<=dt<.29 else ('right' if dt<=-.3 else 'shut')
            cry=.86*smooth(-.95,-.14,dt)*(1-smooth(.18,.36,dt))
        elif j==0 and 3.69<t<4.75:face='up'
        if dt<-.18 or dt>1.18:
            # Each planted foot gets one small, backwards powder kick.
            v=RUN if dt<0 else 13.
            n=int((wx/24+.31*j)*2)
            lc=(n/2.-.31*j)*24
            age=(wx-lc)/v
            puff(d,X(lc)-8*sz,sy,sz,age,j*4+n,9,-1,.51,.27)
        if -.02<=dt<=.65:
            puff(d,X(actors.x(j,actors.hit[j]) + 11),sy,sz,dt,j*7+1,25,1,1.35)
            puff(d,sx-7*sz,sy,sz,dt,j*11,10,-1,.77)
        obj=penguin(1 if j==0 else 0,phase,mode,amount,p*7,face,cry,tilt)
        place(canvas,obj,sx,sy,sz,angle)
        if j==0 and 3.4<t<STOP:
            u=smooth(3.44,4.65,t)
            a=sx+sz*(17+amount*8)+(1-u)*69+sin(t*10)*(1-u)*11
            b=sy-sz*(35-amount*4)-(1-u)*102
            sparkle(d,a,b,round(sz*3.3),'#9cfafb')
            snowflake(d,round(a),round(b),max(2,round(sz*2.55)))
            if 4.66<t<4.85:
                sparkle(d,a+13,b-6,5)
        if j==0 and STOP<=t<STOP+.53:
            breath(d,sx+25*sz,sy-27*sz,t-STOP,sz)
            impact(d,sx+6*sz,sy-48*sz,sz,t-STOP,811,True)
        if j>0:
            impact(d,sx+12*sz,sy-45*sz,sz,t-actors.hit[j],j,True)
            if 0<dt<.35:
                puff(d,sx+11*sz,sy,sz,dt,70+j,11,1,1.06,.35)
    if t>=11.5:
        sx,sy=X(ax),gy-round(z*high)
        sz=z*.78
        age=t-LAND
        ice_shadow(d,sx,gy,sz,1-.57*clamp(high/110.))
        if t<TOSS:
            puff(d,sx-26*sz,sy-2*sz,sz,(t*.99)%.40,353,32,-1,1.02,.43)
            puff(d,sx-24*sz,sy-1*sz,sz,(t*.99+.22)%.40,930,12,-1,.92,.47)
            obj=penguin(2,p*2.25,'slide',0,11*p,'right' if t<13.26 else 'surprise',0 if t<13.27 else 1)
            place(canvas,obj,sx,sy,sz,21*smooth(13.36,13.7,t))
        elif t<LAND:
            u=(t-TOSS)/(LAND-TOSS)
            trail(d,sx,sy-26*sz,t,z)
            puff(d,X(actors.ramp),gy-21*z,z,t-TOSS,658,40,-1,2.06,.78)
            eyes='surprise' if u<.25 else ('happy' if u<.76 else 'squeeze')
            obj=penguin(2,p*2.11,'fly',1,p*13,eyes,.88)
            angle=21-36*u-360*smooth(.25,.72,u)
            place(canvas,obj,sx,sy,sz,angle)
        else:
            mound(d,sx,gy,z,smooth(-.03,.16,age),True)
            up=smooth(1.32,1.55,age)
            if age<.32:
                # The chest reaches the surface before the head sinks in powder.
                sink=smooth(0,.26,age)
                clipped=Image.new('RGBA',canvas.size)
                obj=penguin(2,p*1.84,'fly',1,p*12,'squeeze',.66)
                place(clipped,obj,sx,gy+round(sink*51*sz),sz,-15-21*sink)
                cap=round(gy-z*13*sink)
                top=clipped.crop((0,0,W,cap))
                paste(canvas,top,0,0)
            if age>1.31:
                cheer=smooth(2.17,2.41,age)
                hop=clamp((age-2.24)/.46)
                rise=4*hop*(1-hop)*18
                happy=age>2.2
                look='happy' if happy else ('back' if age<2 else 'shut')
                obj=penguin(2,p*1.84,'cheer',cheer,6*p,look,1 if 2.33<age<2.67 else 0)
                # Occlude the lower body behind the crest when the chick reappears.
                clipped=Image.new('RGBA',canvas.size)
                place(clipped,obj,sx,gy+round(((1-up)*43-rise)*sz),sz)
                cap=round(gy-z*9)
                if cap>0:
                    top=clipped.crop((0,0,W,cap))
                    paste(canvas,top,0,0)
                    # Small irregular snow crests overlap the chest.
                    for k in range(-3,4):
                        rx=sx+5*k*sz
                        ry=cap+sz*(1.15-.60*cos(k*3.8))
                        d.ellipse((rx-4*sz,ry-3*sz,rx+4*sz,ry+2*sz),'#d4f8ff')
                        d.ellipse((rx-3*sz,ry-3*sz,rx+3*sz,ry),SNOW)
                if age>2.27:
                    impact(d,sx+11*sz,gy-54*sz-rise*sz,sz,age-2.27,3,True)
            for j in range(2):
                puff(d,sx+(j*2-1)*sz*11,gy-7*sz,sz,age,786+j,52,j*2-1,2.71,1.12)
                puff(d,sx+(j*2-1)*sz*8,gy-18*z,sz,age-1.35,562+j,19,j*2-1,1.04,.63)
            if .24<age<1.37:
                # Only the pom-pom protrudes before the eyes pop up.
                hy=gy+round((-20-4*abs(sin(11*age)))*z)
                hx=sx-7*sz
                d.ellipse((hx-4*sz,hy-4*sz,hx+4*sz,hy+4*sz),DARK)
                d.ellipse((hx-3*sz,hy-3*sz,hx+3*sz,hy+3*sz),'#ffbd25')
                d.ellipse((hx-2*sz,hy-3*sz,hx+2*sz,hy+sz),'#fff1ab')
    land.snowfall(d,t,cam,True)
    return canvas

def main():
    cli=argparse.ArgumentParser(description='Render the penguin relay as a silent, 24 fps AVC video.')
    cli.add_argument('--out',type=Path,required=True,help='new .mp4 file')
    cli.add_argument('--start',type=float,default=0,help='first frame in seconds')
    cli.add_argument('--end',type=float,default=DURATION,help='exclusive end in seconds')
    cli.add_argument('--scale',type=int,choices=range(1,11),default=5,help='integer display scale')
    cli.add_argument('--seed',type=int,default=31,help='environment seed')
    cli.add_argument('--twilight',action='store_true',help='use a pink twilight instead of a green aurora')
    cli.add_argument('--count',type=int,choices=range(8,15),default=12,help='number of adults')
    args=cli.parse_args()
    if not 0<=args.start<args.end<=DURATION:
        cli.error('range must satisfy 0 <= start < end <= 20')
    first,last=round(args.start*FPS),round(args.end*FPS)
    if last<=first:cli.error('empty frame range')
    out=args.out.resolve()
    if out.suffix.lower()!='.mp4':cli.error('output must end with .mp4')
    if out.exists():cli.error('choose a new output path to preserve existing work')
    out.parent.mkdir(parents=True,exist_ok=True)
    stage=Fjord(args.seed,args.twilight)
    relay=Relay(args.count)
    # Nearest-neighbour replication keeps the original 384 x 216 grid intact.
    # Encode once in BT.709. No soundtrack is synthesized here.
    command=['ffmpeg','-loglevel','error','-n','-filter_threads','1',
             '-f','rawvideo','-framerate',str(FPS),'-video_size',f'{W}x{H}',
             '-pixel_format','rgb24','-i','pipe:0',
             '-vf',f'scale={W*args.scale}:{H*args.scale}:flags=neighbor:out_color_matrix=bt709',
             '-c:v','libx264','-threads','2','-preset','veryfast','-crf','17',
             '-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
             '-movflags','+faststart','-an',str(out)]
    with TemporaryDirectory(prefix='.relay-',dir=out.parent) as work:
        stagefile=Path(work)/'take.mp4'
        command[-1]=str(stagefile)
        with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
            for frame in range(first,last):
                proc.stdin.write(render(frame,stage,relay).tobytes())
            proc.stdin.close()
            if proc.wait():raise RuntimeError('FFmpeg encoding failed')
        if out.exists():raise FileExistsError(out)
        stagefile.rename(out)
    print(f'{out}  {last-first} frames  {(last-first)/FPS:.3f}s  {W*args.scale}x{H*args.scale}')

if __name__=='__main__':
    main()
