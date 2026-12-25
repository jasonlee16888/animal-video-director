"""One Spot, an original eight second silent ink cartoon.

Run python3 cat.py [output.mp4] on Linux with libcairo.so.2 and ffmpeg.
No external graphics, models or fonts. Frame rendering is deterministic.
Edit motion() for blocking, face() for expression, draw() for timing and FX.
Use python3 cat.py --study to inspect the key poses as a contact sheet.
All positions are in a 1280 x 720 stage. Times are seconds at 24 fps.
"""
import math, ctypes as ct, subprocess as sp, sys
from math import sin, cos, pi, exp
W,H,FPS=1280,720,24
PAPER=(1,.974,.916)
INK=(.041,.036,.032)
# A small set of Cairo calls via its stable public C interface.
L=ct.CDLL("libcairo.so.2")
P,D,I=ct.c_void_p,ct.c_double,ct.c_int
def bind(name,args,out=None):
    f=getattr(L,"cairo_"+name)
    f.argtypes=args
    f.restype=out
    return f
b=ct.create_string_buffer(W*H*4)
surface=bind('image_surface_create_for_data',[P,I,I,I,I],P)(b,1,W,H,4*W)
ctx=bind('create',[P],P)(surface)
def fn(name,n=0):
    f=bind(name,[P]+[D]*n)
    return lambda *a:f(ctx,*a)
save,restore,paint,fill,stroke,close,new=[fn(n) for n in ('save','restore','paint','fill','stroke','close_path','new_path')]
move,line,curve,arc=fn('move_to',2),fn('line_to',2),fn('curve_to',6),fn('arc',5)
shift,rot,scale,col,width=fn('translate',2),fn('rotate',1),fn('scale',2),fn('set_source_rgb',3),fn('set_line_width',1)
for name in ['set_line_cap','set_line_join']: bind(name,[P,I])(ctx,1)
def pose(x,y,a=0,sx=1,sy=1):
    save();shift(x,y);rot(a);scale(sx,sy)
def pen(c=INK,w=0):
    col(*c)
    if w: width(w);stroke()
    else: fill()
def oval(x,y,rx,ry=None,c=INK,a=0):
    if ry==None: ry=rx
    if min(rx,ry)<=0:return
    new();pose(x,y,a,rx,ry);arc(0,0,1,0,2*pi);restore();pen(c)
def path(start,*cmd,c=INK,w=0):
    new();move(*start)
    for op in cmd:
        (line if len(op)==2 else curve)(*op)
    pen(c,w)
def ring(x,y,rx,ry,a=0,edge=5):
    oval(x,y,rx,ry,a=a);oval(x,y,rx-edge,ry-edge,PAPER,a)
def tick(x,y,ang,r=38,w=7):
    pose(x,y,ang);path((0,0),(r*.75,-w*1.6,r*1.3,-w*.57,r,0),(r*.55,w*.5,0,0,0,0));restore()
def sat(v):return min(1,max(0,v))
def ease(v):v=sat(v);return v*v*(3-2*v)
def step(t,a,b):return ease((t-a)/(b-a))
def mix(a,b,f):return a+(b-a)*f
def track(t,keys):
    if t<=keys[0][0]:return keys[0][1:]
    for a,z in zip(keys,keys[1:]):
        if t<=z[0]:
            k=step(t,a[0],z[0])
            return tuple(mix(i,j,k) for i,j in zip(a[1:],z[1:]))
    return keys[-1][1:]
def pulse(t,a,b):return sin(pi*sat((t-a)/(b-a)))
def face(x,y,a,sx,sy,yaw,lookx,looky,cross,blink,startle):
    # Skull, long ear points and hand cut cheek tufts.
    pose(x,y,a,sx,sy)
    path((-124,-40),(-139,-84,-145,-150,-136,-155),(-128,-163,-70,-125,-54,-101),
         (-24,-112,25,-111,54,-102),(86,-128,126,-165,136,-155),(144,-150,140,-95,128,-43),
         (145,-20,145,5,159,18),(142,18),(153,38),(133,35),
         (124,89,44,101,5,103),(-52,104,-123,84,-135,36),(-153,40),(-141,18),(-158,22),(-144,6,-145,-23,-124,-40))
    for s in [-1,1]:
        pose(0,0,0,s,1)
        path((81,-94),(95,-104,113,-126,126,-133),(129,-116,128,-92,121,-68),(115,-81),(113,-73),(102,-89),(98,-83),c=PAPER)
        restore()
    # The white bib rises into a narrow blaze, giving the spot a clear landing.
    shift(yaw,0)
    path((-92,69),(-100,48,-80,33,-57,30),(-24,24,-21,-9,0,-27),
         (20,-10,25,20,57,29),(82,30,96,52,87,68),(76,95,-67,108,-92,69),c=PAPER)
    for s in (-1,1):
        pose(s*57,-17,0,s,1)
        h=(43+startle*3)*(1-blink)
        if h>4:
            oval(0,0,39,h,PAPER)
            # Constrain the pupils independently to converge on the nose.
            dx=mix(lookx*s,-18,cross)
            dy=mix(looky,12,cross)
            save();scale(1,h/44)
            oval(dx,dy,15,21)
            oval(dx-5*s,dy-10,5,5,PAPER)
            restore()
        else: path((-29,4),(-6,-6,10,-6,29,5),c=PAPER,w=5)
        # White expressive brows, just two quick strokes.
        pose(0,-60-startle*6,-.05+startle*.35)
        path((-20,2),(-8,-11,12,-10,22,1),(11,-3,4,-3,-20,2),c=PAPER)
        restore();restore()
    # The nose and smile remain visible below the added round spot.
    path((-12,43),(-16,36,15,36,13,42),(10,47,3,53,0,53),(-5,52,-8,48,-12,43))
    path((0,49),(0,60),w=3)
    for s in (-1,1):
        pose(0,0,0,s,1)
        path((0,59),(6,69,19,72,27,59),(22,77,7,74,-1,63))
        for j in (0,1,2):
            pose(55,47+8*j,(j-1)*.21)
            # Alternate ink over paper and paper on the black fur.
            path((1,0),(43,-5,100,-7,147,-1),(99,-4,36,1,0,2))
            path((32,0),(52,-4,82,-4,94,-4),(83,-3,60,-2,32,2),c=PAPER)
            restore()
        restore()
    if startle>.4: oval(0,73,5,7*startle)
    restore()
def bow(x,y,a,sy):
    pose(x,y,a,1,sy)
    for s in [-1,1]:
        pose(0,0,0,s,1)
        path((0,-8),(67,-41,63,-33,57,31),(38,27,15,20,0,10),c=PAPER)
        path((6,-4),(57,-31,55,-21,51,23),(28,17,19,14,6,7))
        path((11,-1),(34,-6),(15,3),c=PAPER)
        restore()
    oval(0,0,14,14,PAPER);oval(0,0,10);restore()
def paw(x,y,a=0,s=1):
    pose(x,y,a,s,1)
    path((-34,8),(-41,-23,-17,-35,9,-34),(29,-34,43,-22,43,0),(43,15,-30,19,-34,8))
    path((-28,3),(-29,-16,-14,-29,6,-28),(28,-27,36,-16,37,0),(38,8,-29,11,-28,3),c=PAPER)
    for i in [6,21]:path((i,8),(i+1,-3,i+2,-7,i+6,-11),(i+4,-4,i+6,0,i+5,8))
    restore()
def arm(root,end,bend,size=60):
    x,y=root;u,v=end
    path((x,y),(x+bend,y+(v-y)*.64,u-bend*.3,v-49,u,v-max(20,size*.43)),w=size)
def motion(t):
    # time, head x/y, hip x/y, head angle, head squash, reach of forepaws
    keys=[
       (0,464,336,253,411,-.07,1,0),
       (.38,471,343,253,411,.02,1,0),
       (1.1,505,396,250,393,.082,1,0),
       (1.3,510,404,244,374,.073,.98,0),
       (2.4,497,423,241,348,.063,.92,0),
       (2.5,470,435,229,372,.055,.88,0),
       (2.78,618,347,362,371,.09,1.03,.66),
       (3.0,672,444,451,429,.092,.80,1),
       (3.16,680,398,461,402,-.02,1,1),
       (3.31,678,370,456,399,-.13,1.02,1),
       (3.61,652,443,444,435,.06,.8,1),
       (3.77,711,307,505,410,-.19,1.06,1.25),
       (4.20,850,176,648,221,-.05,.99,1.57),
       (4.33,888,179,661,186,.09,.98,1.7),
       (4.59,946,287,730,256,.17,1.02,1.97),
       (4.75,923,448,720,440,.075,.75,2),
       (4.92,919,389,705,399,.022,1.01,2),
       (5.13,919,409,701,416,.022,.94,2),
       (5.46,906,389,703,420,.068,.98,2),
       (5.94,857,308,747,434,.12,1,2),
       (6.13,856,295,748,435,.0,1,2),
       (6.25,850,279,744,438,-.03,1.06,2),
       (6.47,850,309,744,441,.00,.98,2),
       (6.68,850,300,744,441,.00,1,2),
       (7.56,850,300,744,441,.00,1,2),
       (7.82,850,304,744,441,-.09,1,2)]
    x,y,h,k,a,sy,R=track(t,keys)
    wig=sin((t-1.22)*pi*3.7)*pulse(t,1.18,2.48)
    h+=32*wig;k-=14*abs(wig)
    y+=4*wig
    return x,y,h,k,a,sy,R,wig
def tail(t,h,k,wig,air):
    # A changing curl, reshaped while airborne. Tip lags the hips.
    d=sin(t*4)+1.45*wig
    tx=h-94+d*36-160*air
    ty=k-160+12*cos(t*4)+100*air
    c1=(h-174-65*air,k+54-50*wig,h-210-110*air,k-207+130*air,tx,ty)
    path((h-15,k),c1,w=38)
    oval(tx,ty,19)
    path((tx,ty),(tx+22,ty+3,tx+15,ty+32,tx+3,ty+36),w=38)
    oval(tx+6,ty+30,12,17,PAPER,.47)
    path((tx-5,ty+22),(tx+3,ty+19,tx+13,ty+25,tx+17,ty+36),(tx+14,ty+22,tx+7,ty+13,tx+2,ty+14),c=PAPER)
def draw(t):
    col(*PAPER);paint()
    x,y,h,k,a,sy,R,wig=motion(t)
    air=pulse(t,3.63,4.75)
    first=pulse(t,2.51,2.99)
    sit=step(t,5.35,6.09)
    lift=step(t,5.46,5.96)
    stare=step(t,6.23,6.56)
    camera=step(t,5.21,6.5)
    # Camera follows the second jump, then pushes in for the reaction.
    pose(640,360+air*49,0,1+camera*.81,1+camera*.81)
    shift(-640-210*camera,-360+61*camera)
    # These tapered strokes also supply a stationary reference for the feet.
    path((29,556),(350,552,968,552,1255,556),(911,559,345,558,29,556))
    path((64,562),(182,557,231,558,311,560),(237,560,115,563,64,562))
    path((945,561),(1052,558,1154,558,1216,561),(1094,561,1010,563,945,561))
    oval((x+h)/2,554,243-76*air,7-4*air)
    # The first spring misses. The second pins the spot.
    dx,dy=track(t,[(0,1058,529),(.41,928,529),(.8,803,529),(1.2,739,529),(2.82,739,529),(3.10,1044,529),(5.97,1044,529)])
    hop=pulse(t,0,.41)*76+pulse(t,.41,.8)*48+pulse(t,.8,1.2)*23+pulse(t,2.82,3.1)*46
    dy-=hop
    miss=pulse(t,2.80,3.13)
    if 2.86<t<3.1:
        for i in [-1,0,1]:tick(dx-34,dy+12*i,pi,65*miss,3)
    if t<4.76 or 5.50<t<5.94:
        oval(dx,dy,24+24*miss,24-8*miss)
        if hop>0:oval(dx,554,17-hop*.10,3)
    # Rear foot stays planted through both anticipations.
    bx,by=track(t,[(0,244,542),(2.54,244,542),(2.8,270,517),(3,438,542),(3.76,438,542),(4.18,507,313),(4.44,626,226),(4.75,697,542),(5.5,697,542),(6,730,542)])
    # Front paws have distinct paths, with the leading paw covering the spot.
    px,py=track(t,[(0,522,542),(2.52,522,542),(2.79,728,427),(2.99,741,542),(3.64,741,542),(3.83,792,374),(4.14,925,308),(4.4,1016,291),(4.75,1044,542),(5.47,1044,542),(5.97,1033,405),(6.16,1033,408),(6.35,1024,419),(7.38,1024,417),(7.84,1024,431)])
    qx,qy=track(t,[(0,409,542),(2.54,409,542),(2.74,483,461),(3,602,542),(3.73,602,542),(4.17,826,359),(4.39,888,294),(4.75,864,542),(5.5,864,542),(6.1,818,542)])
    # Curls, silhouettes, negative spaces and bib.
    tail(t,h,k,wig,air)
    arm((h,k),(bx,by),-33,76)
    root=(x-63,min(459,y+48))
    arm((x-43,y+48),(qx,qy),-27,61)
    arm((x+31,y+41),(px,py),38+sit*36,65)
    radius=113+wig*7-air*21
    oval(h,k,116+wig*7,radius)
    path((h,k),(h+45,k-28,x-147,y+55,*root),w=180-34*air)
    oval(x-43,min(453,y+49),109,103)
    if air<.25:
        path((h-26,k+78),(h+12,k+19,h+89,k+42,h+82,k+99),(h+68,k+44,h+13,k+28,h-26,k+78),c=PAPER)
    paw(bx,by,-.57*air)
    paw(qx,qy,.25*air)
    # The white shirtfront tapers as the cat folds down to pounce.
    length=min(56+sit*69,539-y-89)
    path((x-80,y+67),(x-39,y+104+length*.45,x-56,y+length+87,x-3,y+length+94),
         (x+41,y+81+length*.7,x+38,y+111,x+71,y+71),c=PAPER)
    paw(px,py,.18*air-.55*lift)
    yaw=22*(1-sit)
    lookx=15-5*step(t,.3,1.36)+6*step(t,2.87,3.07)-9*step(t,4.15,4.78)+10*lift
    looky=10+4*step(t,.28,1.15)-7*step(t,2.89,3.1)+7*step(t,4,4.6)
    blink=max(pulse(t,2.92,3.09),pulse(t,4.67,4.87),pulse(t,6.08,6.25),pulse(t,7.37,7.58))
    surprise=pulse(t,3.04,3.61)+step(t,6.08,6.22)
    sx=1/(sy**.64)
    face(x,y,a,sx,sy,yaw,lookx,looky,stare,blink,surprise)
    bow(x+yaw-9,y+106*sy,a*.72,.9-.28*step(y,390,432))
    # Spot pops from beneath the raised paw to the bridge of the nose.
    if t>=5.94:
        p=sat((t-5.94)/.215)
        nx=x-sin(a)*15*sy;ny=y+cos(a)*15*sy
        dx=mix(1044,nx,p);dy=mix(529,ny,p)-90*sin(pi*p)
        if .1<p<.93:
            for i in [-1,1]:tick(dx+22,dy+17+i*12,.65,41,2)
        oval(dx,dy,24-p*6,24-p*6)
    # Short brush bursts at contact and a pair of drawn double takes.
    for hit,cx in [(3,741),(4.75,1044)]:
        f=pulse(t,hit-.04,hit+.22)
        if f>0:
            for j in range(3):
                ang=-.18-j*.49
                tick(cx+cos(ang)*52,534+sin(ang)*45,ang,49*f,7*f)
    f=pulse(t,3.14,3.52)+pulse(t,6.16,6.46)
    if f>.01:
        for j in range(3):tick(x+146+j*3,y-102+j*24,-.81+j*.4,38*f,6*f)
    restore()
def render():
    study='--study' in sys.argv
    ts=([0,1.1,1.83,2.47,2.8,3.03,3.33,3.79,4.2,4.5,4.75,5.2,5.73,6.0,6.23,7.8] if study else [i/FPS for i in range(8*FPS)])
    out=sys.argv[1] if len(sys.argv)>1 else 'preview.mp4'
    flags=(['-vf','scale=416:234,tile=4x4','-frames:v','1','study.png'] if study else ['-an','-vcodec','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',out])
    ff=sp.Popen(['ffmpeg','-loglevel','error','-n','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-']+flags,stdin=sp.PIPE)
    for t in ts:
        draw(t)
        ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():raise RuntimeError('ffmpeg export failed')
if __name__=='__main__':render()
