// One More Acorn / 再存一颗
// Procedural cel animation, native 1600 x 900 stage. See README.md for usage.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <string>
#include <vector>
#include <utility>
using std::sin; using std::cos;
using u32=uint32_t;
// Small C ABI subset. Only the Cairo runtime library is required.
extern "C" {
struct ctx; struct surf; struct pat;
surf* cairo_image_surface_create(int,int,int);
unsigned char* cairo_image_surface_get_data(surf*);
int cairo_surface_write_to_png(surf*,const char*);
ctx* cairo_create(surf*);
void cairo_surface_destroy(surf*);void cairo_destroy(ctx*);
void cairo_surface_flush(surf*);void cairo_surface_mark_dirty(surf*);
void cairo_set_line_width(ctx*,double);void cairo_set_line_cap(ctx*,int);void cairo_set_line_join(ctx*,int);
void cairo_save(ctx*);void cairo_restore(ctx*);void cairo_translate(ctx*,double,double);void cairo_scale(ctx*,double,double);
void cairo_rotate(ctx*,double); void cairo_set_source_rgba(ctx*,double,double,double,double);
void cairo_set_source(ctx*,pat*);void cairo_set_source_surface(ctx*,surf*,double,double);
void cairo_paint(ctx*);void cairo_paint_with_alpha(ctx*,double); void cairo_clip(ctx*);void cairo_close_path(ctx*);
void cairo_new_path(ctx*);void cairo_move_to(ctx*,double,double);void cairo_line_to(ctx*,double,double);
void cairo_curve_to(ctx*,double,double,double,double,double,double);
void cairo_arc(ctx*,double,double,double,double,double);
void cairo_rectangle(ctx*,double,double,double,double);
void cairo_fill(ctx*);void cairo_fill_preserve(ctx*);void cairo_stroke(ctx*);
pat* cairo_pattern_create_linear(double,double,double,double);
pat* cairo_pattern_create_radial(double,double,double,double,double,double);
void cairo_pattern_destroy(pat*);void cairo_pattern_add_color_stop_rgba(pat*,double,double,double,double,double);
}
constexpr double pi=3.141592653589793, tau=2*pi;
double cl(double v,double a=0,double b=1){return std::clamp(v,a,b);}
double mix(double a,double b,double r){return a+(b-a)*r;}
double smooth(double x){x=cl(x);return x*x*(3-2*x);}
double tt;
double ramp(double a,double b){return smooth((tt-a)/(b-a));}
double ease(double a,double b,double from,double to){return mix(from,to,ramp(a,b));}
double ping(double a,double b,double c){return ramp(a,b)*(1-ramp(b,c));}
double bang(double a,double hz=16,double fall=5){
  double d=tt-a;return d<0?0:std::exp(-fall*d)*sin(hz*d);
}
u32 key=1234;
u32 rng(){key^=key<<13;key^=key>>17;key^=key<<5;return key;}
double randn(double l=0,double h=1){return mix(l,h,(rng()&0x00ffffffu)/16777216.);}
int pick(std::initializer_list<int> palette){return palette.begin()[rng()%palette.size()];}
constexpr int ink=0x482226, outline=0x693220, sunny=0xffcb67, cream=0xffedbd, paper=0xfffbde, gold=0xef9034;
ctx *g;
void push(double x=0,double y=0,double rot=0,double sx=1,double sy=1){
  cairo_save(g);cairo_translate(g,x,y);if(rot)cairo_rotate(g,rot);cairo_scale(g,sx,sy);
}
void pop(){cairo_restore(g);}
void rgb(int c,double a=1){cairo_set_source_rgba(g,(c>>16)/255.,(c>>8&255)/255.,(c&255)/255.,cl(a));}
void stop(pat*p,double t,int c,double a=1){cairo_pattern_add_color_stop_rgba(p,t,(c>>16)/255.,(c>>8&255)/255.,(c&255)/255.,cl(a));}
void source(pat*p){cairo_set_source(g,p);cairo_pattern_destroy(p);}
void gradient(double x,double y,double u,double v,int a,int b,int c){
  pat*p=cairo_pattern_create_linear(x,y,u,v);stop(p,0,a);stop(p,.54,b);stop(p,1,c);source(p);
}
void glow(double x,double y,double rx,double ry,int col,double alpha){
  push(x,y,0,rx,ry);pat*p=cairo_pattern_create_radial(0,0,0,0,0,1);
  stop(p,0,col,alpha);stop(p,.45,col,alpha*.47);stop(p,1,col,0);source(p);
  cairo_rectangle(g,-1,-1,2,2);cairo_fill(g);pop();
}
void M(double x,double y){cairo_move_to(g,x,y);}
void L(double x,double y){cairo_line_to(g,x,y);}
void C(double a,double b,double c,double d,double x,double y){cairo_curve_to(g,a,b,c,d,x,y);}
void Z(){cairo_close_path(g);}
void clip(){cairo_clip(g);}
void stroke(double size,int c=ink,double a=1){rgb(c,a);cairo_set_line_width(g,size);cairo_stroke(g);}
void fill(int c=-1,double w=0,int line=ink,double a=1){
 if(c>=0)rgb(c,a);
 if(w>0){cairo_fill_preserve(g);stroke(w,line,a);}else cairo_fill(g);
}
void oval(double x,double y,double rx,double ry,double ang=0){
  push(x,y,ang,rx,ry);M(1,0);cairo_arc(g,0,0,1,0,tau);Z();pop();
}
void E(double x,double y,double rx,double ry,int c,double w=0,int line=ink,double a=1,double ang=0){
  oval(x,y,rx,ry,ang);fill(c,w,line,a);
}
void rect(double x,double y,double w,double h,int c=-1,double a=1){
 cairo_rectangle(g,x,y,w,h);fill(c,0,ink,a);
}
void line(double x,double y,double u,double v,double w,int c,double a=1){M(x,y);L(u,v);stroke(w,c,a);}
void sparkle(double x,double y,double r,double angle=0,int col=paper){
 if(r<=0)return;
 push(x,y,angle,r,r);M(0,-1.35);C(.1,-.33,.14,-.13,.95,0);C(.15,.15,.1,.2,0,1.35);
 C(-.1,.25,-.2,.13,-.95,0);C(-.2,-.1,-.1,-.3,0,-1.35);fill(col);pop();
}
void leaf(double x,double y,double sz,double angle,int c,int vein=-1,double fat=1){
  push(x,y,angle,sz,sz*fat);
  M(-1,0);C(-.66,-.58,.42,-.56,1,0);C(.58,.34,-.28,.65,-1,0);fill(c);
  if(vein>=0){M(-1.22,0);C(-.7,0,-.25,.06,.66,0);stroke(.035,vein,.74);}
  pop();
}
void acorn(double x,double y,double z,double tilt,bool glint=false){
 push(x,y,tilt,z,z);
 M(-66,-22);C(-76,43,-43,68,-6,84);L(-2,90);L(3,90);L(7,83);C(60,66,72,26,64,-24);Z();
 gradient(-65,0,70,17,0xb15f27,0xf2a536,0x81361f);fill(-1,5,ink);
 M(-63,2);C(-24,13,20,12,61,5);C(54,35,38,62,18,70);C(45,55,64,42,65,-11);L(-63,-15);fill(0x762b20,0,ink,.52);
 M(-53,22);C(-59,-9,-40,4,-37,15);C(-35,24,-32,31,-25,43);C(-32,48,-49,38,-53,22);fill(0xffed9d,0,ink,.9);
 E(-14,54,4,3,0xffd474);
 M(-28,10);C(-26,36,-14,60,-6,69);M(28,14);C(24,37,17,58,9,69);stroke(2,0xbc5a23,.72);
 M(-9,-63);C(-9,-87,4,-94,19,-106);C(26,-111,35,-102,32,-96);C(17,-86,10,-74,10,-56);Z();fill(0x8c5734,4);
 M(-72,-24);C(-64,-90,38,-83,64,-44);C(78,-23,81,-9,63,-5);C(49,0,42,-4,31,-5);
 C(18,5,1,7,-10,0);C(-24,4,-43,5,-50,-1);C(-70,1,-79,-11,-72,-24);
 gradient(-34,-71,10,8,0xac6a40,0x955130,0x511e21);fill(-1,5);
 for(int j=0;j<3;j++)for(int i=-3+j%2;i<=3-j%2;i++){
   double xx=i*18.3+(j==1?5:0),yy=-14-j*16-xx*xx*.0025;if(j==2&&abs(i)>1)continue;
   M(xx-8,yy-4);C(xx-5,yy+5,xx+3,yy+8,xx+9,yy-4);stroke(2.5,0x522328,.8);
   M(xx-6,yy-4);L(xx-2,yy);stroke(2.7,0xe5a460,.68);
 }
 M(-60,-35);C(-51,-54,-26,-63,-11,-63);stroke(4,0xffc56a);
 M(61,-42);C(66,-34,68,-28,69,-26);stroke(3,0xf7a346);
 if(glint){sparkle(-43,14,16+.7*sin(9*tt),tt*.2);sparkle(44,-56,10,tt);}
 pop();
}
struct Ham {
 double x=800,y=485,z=1,tilt=0,lean=0,inflate=0,press=0,squash=0,ear=0;
 double blink=0,gazeX=0,gazeY=0,panic=0,worry=0,happy=0,open=0,mouthW=0;
 double pawX=72,pawY=186,pawLift=0,pawDrift=0,step=0,stepW=0,wind=0;
 double nutX=0,nutY=165,nutSize=0,nutAng=.1;
 bool tears=false;
};
void arm(double x,double y,double hand,double speed){
 // A reaching paw, curled pads and bent elbow.
 double bx=113,by=176;
 M(bx-21,by+6);C(bx-34,156,x-29,y+34,x-17,y-8);
 C(x-4,y-16,x+17,y-11,x+22,y+4);
 C(x+60,y+27,bx+65,by+43,bx+7,by+38);C(bx-11,by+33,bx-17,by+17,bx-21,by+6);
 gradient(x,y+4,bx,by+40,0xf4ad4a,0xe48b2d,0xb85426);fill(-1,5);
 push(x,y,hand);
 M(-25,-15);C(-30,-26,-12,-36,0,-27);C(12,-34,25,-24,26,-12);
 C(36,-5,34,11,27,19);C(11,38,-19,34,-27,20);C(-37,12,-36,-7,-25,-15);
 gradient(4,-32,2,32,0xffecd0,0xffc495,0xda7d5b);fill(-1,4);
 M(-24,-15);C(-22,-14,-22,-9,-22,-5);M(0,-27);L(1,-14);M(25,-12);L(21,-7);stroke(3,0xb4504a);
 M(-24,-17);C(-23,-23,-17,-26,-12,-26);stroke(4,paper);pop();
}
void ear(double flap){
 push(133,-125,flap);
 M(-54,-6);C(-61,-38,-36,-82,1,-86);C(54,-93,79,-43,60,-1);
 C(49,25,24,35,-11,38);Z();
 gradient(-7,-80,32,36,0xfdaf45,0xd77625,0x9f4228);fill(-1,6);
 M(-30,-11);C(-30,-56,4,-77,31,-54);C(60,-25,36,1,19,14);Z();
 gradient(0,-62,10,-10,0x934033,0xf38065,0xfca06b);fill(-1,3,0x7b362e);
 M(-33,-64);C(-15,-84,20,-93,45,-61);stroke(6,0xffed9a);
 M(50,-54);L(53,-47);stroke(5,0xffd775);
 pop();
}
void eye(const Ham &h,int d){
 push(72+h.gazeX*d,-5+h.gazeY,h.worry*.08-h.panic*.04);
 double blink=cl(h.blink); double hh=29+8*h.panic-6*h.worry;
 if(blink>.79){
  if(h.happy>.4){M(-23,3);C(-13,-17,13,-15,23,3);stroke(7,ink);}
  else{M(18,-15);L(-17,2);L(22,15);stroke(7,ink);}
 }else{
   push(0,0,0,1,1-.8*blink);
   double rw=19+7*h.panic;
   E(0,1,rw+4*h.panic,hh+4*h.panic,paper,3,ink);
   E(-1,0,rw-4*h.panic,hh-4*h.panic,0x2b181d);
   E(-1,hh*.69,rw*.65,hh*.22,0x824023);
   E(-d*6,-hh*.49,7.3+2*h.worry,8.2+2*h.worry,paper,0,ink,1,-.25);
   E(d*6,hh*.48,3.4,3.7,paper);pop();
 }
 double by=-49-20*h.panic+4*h.worry;
 M(-15,by+1-14*h.worry);C(0,by-9,15,by-2+4*h.worry,19,by+3+3*h.worry);stroke(4.8,0x783522);
 if(h.tears){M(-16,21);C(-9,18,11,19,19,22);C(15,34,-8,34,-16,21);fill(0xf7ffff,2.1,0x659b9c);E(20,31,5,6,0xfdffff,1.5,0x57969b);}
 pop();
}
void muzzle(const Ham &h){
 push(h.gazeX*.48,h.gazeY*.4);
 double s=cl(h.open);
 if(s>.01){
   push(0,49,0,.33+1.2*s+h.mouthW,.1+s);
   M(-23,4);C(-12,-5,13,-6,24,5);C(34,18,18,51,0,50);C(-21,52,-33,11,-23,4);
   fill(0x5f2122,4.4,ink);
   M(-18,31);C(-5,23,7,22,18,30);C(11,50,-10,54,-18,31);fill(0xff8d79);
   M(-9,2);L(-8,12);L(8,12);L(9,2);fill(paper);pop();
 }else if(h.worry>.65){
   M(-16,59);C(-10,47,8,47,15,60);stroke(4,ink);
 }else{
   M(-24,47);C(-21,58,-8,57,0,48);C(7,57,23,59,25,46);stroke(4.3,ink);
 }
 M(0,36);L(0,48);stroke(3.9,ink);
 M(-13,30);C(-15,22,14,21,14,29);C(15,35,4,42,0,42);C(-6,41,-13,36,-13,30);fill(0x6e2f2c,2.9,ink);
 E(-4,28,5,2,0xffbb8e);
 pop();
}
void scarf(const Ham &h){
 double s=sin(9*tt);
 // The fabric follows two separate traveling waves, with a stitched edge.
 push(-95,154,.18+h.wind*.6+.11*s);
 M(0,-11);C(-89,5,-99,-69+s*24,-201,-31+24*sin(9*tt-.8));L(-169,-12+s*14);L(-178,18+s*13);
 C(-104,-12+s*16,-85,81,0,46);Z();
 gradient(-184,-35,0,43,0x3dc7b2,0x198883,0x174953);fill(-1,4.6,0x352734);
 M(-170,-28+21*s);C(-97,-47+s*19,-95,6,-40,8);stroke(3,0x7fe7c1);
 M(-156,-37+17*s);L(-133,3+s*8);M(-142,-37+17*s);L(-120,4+s*8);stroke(4,0xffdf92);
 pop();
 M(-143,138);C(-83,118,95,117,134,137);C(146,159,144,182,132,192);
 C(82,203,28,199,-29,220);C(-68,218,-140,199,-144,170);Z();
 gradient(0,143,0,214,0x0c4242,0x147670,0x35b59e);fill(-1,5,0x392532);
 M(-91,176);C(-43,216,29,172,73,186);M(-93,184);C(-48,221,24,181,64,194);stroke(3,0x57c6ac);
 E(-126,167,31,33,0x36a58f,5,ink);
 M(-144,163);C(-139,145,-130,143,-117,143);stroke(4,0x94e7bd);
}
void facePath(double b,double p,double bound){
 double w=mix(188+123*b,bound,p*b);
 double y=64-12*p;
 M(-6,-169);C(-87,-176,-151,-122,-164,-52);
 C(-169,-38,-173,-35,-182,-33);L(-177,-25);L(-185,-21);L(-178,-12);
 C(-w+4,-6-86*b,-w-3,36-100*p,-w,y);
 C(-w,154+20*p,-145-38*b,162+24*b,-111,162+10*b);
 C(-73,172,56,176,111,162+10*b);
 C(145+38*b,162+24*b,w,154+20*p,w,y);
 C(w+3,36-100*p,w-4,-6-86*b,178,-12);
 L(185,-21);L(177,-25);L(182,-33);C(173,-35,169,-38,164,-52);
 C(151,-122,87,-176,33,-168);
 L(48,-183);C(24,-184,14,-181,5,-173);C(-3,-182,-26,-187,-32,-185);L(-6,-169);Z();
}
void grip(const Ham& h){
 for(int d:{-1,1}){push(0,0,0,d,1);
  arm(std::max(12.,h.pawX+d*h.pawDrift),h.pawY+d*h.pawLift,-.32+.003*h.pawY,h.stepW);pop();}
}
void fingers(const Ham &h){
 push(h.x,h.y,0,h.z,h.z);push(0,35*h.squash,h.tilt,1+.074*h.squash,1-.113*h.squash);
 grip(h);pop();pop();
}
void drawHam(const Ham &h,bool hands=true){
 double b=h.inflate,p=h.press;
 push(h.x,h.y,0,h.z,h.z);
 // Hind legs plant separately. Each step has its own contact window.
 for(int d:{-1,1}){
   push((78+20*d*h.step)*d,257-h.stepW*std::max(d*h.step,0.)*50,.26*h.step,d,1);
   E(0,0,50,23,0xdc865e,4.2,ink,1,-.11);
   M(23,7);L(30,18);M(36,4);L(41,10);stroke(3,0x7f3632);pop();
 }
 push(0,252,h.lean,.99+cl(h.squash)*.075,1-h.squash*.06);
 M(-117,-158);C(-159,-128,-172,-79,-133,-29);C(-82,18,89,21,132,-34);C(156,-75,130,-125,97,-160);Z();
 gradient(-151,-164,100,30,0xffcb56,0xe98132,0x972e1d);fill(-1,5.5);
 M(-82,-88);C(-94,-44,-75,-10,-50,-4);C(-13,8,21,9,51,-3);C(82,-30,81,-70,56,-107);fill(0xffdeb0);pop();
 push(0,35*h.squash,h.tilt,1+.074*h.squash,1-.113*h.squash);
 scarf(h);
 for(int d:{-1,1}){
   push(0,0,0,d,1);ear((.07+.15*sin(5*tt+1.2*d))*(.4+h.stepW)+.57*h.ear+.035*d*sin(7*tt));pop();
 }
 // Compress the cheeks to a jamb just inside the 446-unit clear opening.
 double bound=cl((222.+1.65*sin(13*tt))/(h.z*(1+.074*h.squash)),191.,305.);
 facePath(b,p,bound);gradient(-96,-164,78,163,0xffbf50,0xf68e32,0xc05a26);fill(-1,6.5);
 push();facePath(b,p,bound);clip();
 // Cel shadow and bouncing sunlight over the cheeks.
 M(-340,-13);C(-270,-51,-180,-51,-123,1);C(-115,8,-95,27,-63,24);C(-11,7,-37,-47,-5,-81);
 C(24,-65,9,3,49,20);C(114,42,111,-27,197,-27-20*b);C(242,-47,314,-60,356,24);
 L(353,224);L(-364,228);Z(); gradient(-56,-40,22,177,0xffe599,0xffedc2,0xe6aa70);fill();
 M(-325,30);C(-253,188,-92,118,-25,144);C(52,135,249,161,320,-13);
 L(341,232);L(-332,237);Z();fill(0xb76e4d,0,ink,.34);
 M(-175,-89);C(-115,-74,-70,-139,-52,-87);C(-48,-62,-85,-44,-116,-47);
 C(-163,-47,-167,-42,-181,-25);Z();fill(0xffbc4e,0,ink,.66);
 for(int d:{-1,1}){
   push(0,0,0,d,1);
   // Elliptical flecks follow the volume. The motion never deforms a bitmap.
   double cx=123+64*b-27*p,cy=52-14*b;
   if(p>.12){
     glow(bound,53,49,125,0x954723,.49*p);
     M(bound-22,65);C(bound-15,76,bound-9,79,bound-2,79);
     M(bound-18,84);C(bound-12,89,bound-7,92,bound-3,92);stroke(3.5,0xc6613f,.71*p);
   }
   glow(cx,cy,77+21*b,62+7*b,0xff7a4d,.61);
   E(cx,cy,39+17*b,19+12*b,0xff8063,0,ink,.47,-.12);
   for(int j=-1;j<=1;j++)line(cx-5+14*j,cy+5,cx+1+14*j,cy-6,3.2,0xdf674a,.84);
   for(int j=0;j<3;j++)E(cx-29-6*j,cy+29+(j%2)*7,2.3,2.1,0xbe6940);
   M(154,-46);C(146,-99,94,-148,48,-151);stroke(5,0xffd666);
   M(105,-89);L(112,-80);M(119,-85);L(124,-78);stroke(4,0xd76b25,.7);
   M(76,-128);L(86,-119);M(85,-126);L(94,-118);stroke(4,0xffdf84);
   M(150+61*b,115);C(104+35*b,140+15*b,71,121+25*b,56,115+16*b);stroke(3.8,0xb96138,.46);
   M(146+64*b,130);L(138+59*b,135);M(153+65*b,128);L(148+62*b,134);stroke(3,0xc47847,.58);
   if(b>.3){E(216+27*b-34*p,1,17,8,paper,0,ink,cl((b-.3)*1.3),.4);
   E(239+24*b-36*p,14,6,4,paper,0,ink,cl((b-.3)*1.3));}
   pop();
 }
 M(-157,-49);C(-127,-138,-68,-166,-18,-161);stroke(8,0xffeb96);
 pop();
 for(int d:{-1,1}){
   push(0,0,0,d,1);eye(h,d);
   double w=mix(181+112*b,bound-31,p*b);M(w-8,56);C(w+3,50,w+28,49,w+44,52);
   M(w-11,71);C(w+15,69,w+25,75,w+37,81);stroke(3,0x6d3926);
   pop();
 }
 muzzle(h);
 if(h.nutSize>.025)acorn(h.nutX,h.nutY,h.nutSize,h.nutAng);
 if(hands)grip(h);
 pop();pop();
}
void fern(double x,double y,double h,double tilt,int color,int lighter){
 push(x,y,tilt,h,h);
 M(0,0);C(-.03,-.44,-.15,-.62,.09,-1.01);stroke(.019,color);
 for(int i=0;i<10;i++){
   double a=i*.092,k=1-a*.61;
   double xx=.14*(a*a*2-a*1.58),yy=-.12-a;
   for(int d:{1,-1})leaf(xx+d*.1*k,yy-.09*k,.17*k,-1.44+d*.76,d<0?color:lighter,-1,.49);
 }pop();
}
void cloud(double x,double y,double r,int color,int warm,int dark){
 E(x,y,r,r*.67,color);
 for(int j=0;j<13;j++){
    double angle=tau*j/13;
    E(x+cos(angle)*r*.81,y+sin(angle)*r*.58,r*randn(.21,.49),r*randn(.16,.31),j>7?warm:color,0,ink,.83);
 }
 for(int i=0;i<55;i++){
   double xx=randn(-1.14,1.14), yy=randn(-.8,.83);
   if(xx*xx+yy*yy*1.44>1.33)continue;
   E(x+xx*r,y+yy*r,r*randn(.024,.19),r*randn(.018,.12),pick({color,warm,dark}),0,ink,.6,randn(-1,1));
 }
 for(int j=0;j<36;j++){
   double xx=randn(-1.27,1.27), yy=randn(-.86,.76);
   leaf(x+xx*r,y+yy*r,r*randn(.03,.12),randn(-2,1),yy<0?warm:dark);
 }
}
void bark(double x,double y,double a,double b,double wid,int mid,int hi,int shade){
 // Hand-cut bark strokes converge on a gently tapered branch.
 double len=std::hypot(a-x,b-y);
 push(x,y,std::atan2(a-x,y-b),wid,len);
 M(-.61,0);C(-.31,-.46,-.46,-.59,-.29,-1.03);L(.3,-1.04);C(.22,-.83,.29,-.33,.68,0);Z();
 gradient(-.41,-.43,.33,-.4,hi,mid,shade);fill();
 for(int j=0;j<19;j++){
    double p=randn(-.31,.29),q=randn(.07,.79),r=randn(.01,.24);
    M(p,-q);C(p+.074,-q-r*.3,p-.1,-q-.6*r,p-.06,-q-r);
    C(p-.052,-q-.65*r,p+.115,-q-r*.44,p,-q);fill(j%2?shade:hi,0,ink,.44);
 }
 pop();
}
void flower(double x,double y,double r,int c=0xffedac){
 push(x,y,randn(0,tau),r,r);
 int n=6;
 for(int j=0;j<n;j++)E(.63*cos(tau*j/n),.63*sin(tau*j/n),.57,.26,c,0,ink,.94,tau*j/n);
 E(0,0,.39,.39,0xe49c38);
 E(-.095,-.125,.19,.16,0xffe681);pop();
}
void grass(double y,double amount,bool front){
 int lo=front?0x112f34:0x497557, mid=front?0x265549:0x719051, hi=front?0x699856:0xd1c257;
 for(int i=0;i<amount;i++){
   double x=randn(-125,1700),k=cl(abs(x-775.)/580);
   if(!front && abs(x-766)<randn(33,256))continue;
   double yy=randn(y,y+199)-78*k,s=randn(16,73)*(front?1.55:.88),ang=randn(-.68,.68);
   for(int j=0;j<4;j++)leaf(x+(j-2)*s*.27,yy,s*randn(.6,1.19),-1.58+ang+(j-2)*.38,pick({lo,mid,hi,mid}),randn()<.2?hi:-1,randn(.2,.8));
   if(i%5==0)flower(x,yy-1.04*s,s*.31);
 }
}
void forest(){
 key=493850;
 gradient(0,-110,0,640,0x40a6ad,0x96d5c7,0xffde88);
 rect(-300,-250,2200,1540);
 // Distant ribbons of cloud and a pale sun.
 for(int i=0;i<70;i++){
  double x=randn(100,1700), y=randn(12,435),r=randn(20,180);
  E(x,y,r,r*randn(.03,.3),0xfff9c7,0,ink,.41);
 }
 glow(722,339,500,463,0xfff4ac,.89);
 E(725,311,98,98,0xffffcd,0,ink,.77);
 for(int i=0;i<15;i++){
  double x=i*144+randn(-130,44)-170;
  double y=510+randn(-62,88);
  cloud(x,y,randn(76,171),0x9fb980,0xe6d078,0x7fafa2);
 }
 for(int j=0;j<17;j++){
  double x=j*114-141+randn(-60,78);
  if(abs(715-x)<120)continue;
  double dx=randn(-155,119),y=randn(40,432);
  bark(x,661,x+dx,y,randn(16,74),0x9d9073,0xf0cc86,0x5e8381);
  bark(x+dx*.46,(y+665)*.5,x+dx+125,y-2,18,0x957655,0xdab07d,0x837264);
  cloud(x+dx,y,randn(88,217),0xffb747,0xffdf7e,0xda8742);
 }
 glow(692,533,698,428,0xffdf86,.85);
 M(-260,573);C(323,523,628,651,1037,580);L(1900,566);L(1910,1091);L(-256,1091);Z();
 gradient(0,583,0,998,0xc0b960,0x768744,0x164d49);fill();
 M(733,572);C(898,566,886,612,968,656);C(1127,821,618,700,1432,1044);L(146,1044);
 C(788,718,922,784,885,681);C(833,606,850,595,733,572);
 gradient(802,593,800,976,0xffde8c,0xf8bd66,0x9f653d);fill();
 for(int j=0;j<670;j++){
  double x=randn(0,1650), y=randn(587,960);
  E(x,y,randn(2,43),randn(.6,5),pick({0xffed9a,0x39614d,0xee8d36,0xfac355,0xd17b2e}),0,ink,randn(.14,.61),randn(-.1,.1));
 }
 // Middle trees have articulated boughs with sharp negative spaces.
 for(int side:{-1,1}){
   push(800,0,0,side,1);
   bark(493,642,540,-120,172,0x914938,0xf2a046,0x324f50);
   bark(497,467,261,182,74,0x7b4334,0xd38b4b,0x465057);
   bark(376,330,150,271,34,0x7b4334,0xd38b4b,0x44363c);
   bark(276,290,223,180,13,0x7b4334,0xb37345,0x44363c);
   bark(557,439,793,175,84,0x7b4334,0xc26d37,0x44363c);
   for(int j=0;j<9;j++){
    double x=randn(150,773),y=randn(-54,186);
    cloud(x,y,randn(105,255),0xe17028,0xfda337,0xbb3a27);
   }
   for(int j=0;j<5;j++)cloud(randn(450,819),randn(480,664),randn(80,160),0x466f51,0xaba43d,0x1f4c46);
   pop();
 }
 // Near-frame canopy and foreground woodland.
 for(int side:{-1,1}){
   push(800,0,0,side,1);
   bark(786,796,604,-122,271,0x414240,0x996040,0x27343c);
   bark(715,436,447,42,84,0x6f3e2f,0xe1832d,0x4f2f30);
   bark(554,202,262,148,44,0x6f3e2f,0xe1832d,0x4f2f30);
   for(int j=0;j<9;j++)cloud(randn(60,691),randn(-108,62),randn(85,202),0x993d24,0xeb6221,0x62372d);
   for(int j=0;j<15;j++)fern(randn(410,809),randn(646,818),randn(98,276),randn(-1,.7),pick({0x346455,0x194c48}),pick({0x679543,0x847d26}));
   pop();
 }
 grass(698,150,false);
 for(int j=0;j<300;j++){
   double x=randn(-111,1761),y=randn(718,1055);
   if(abs(x-804)<randn(240,455))continue;
   leaf(x,y,randn(12,52),randn(-.54,.54),pick({0xab4b25,0xd17c22,0xf87c22,0xe2b340,0x983522}),0xffb644,.58);
 }
 for(int j=0;j<95;j++){
   double x=randn(167,1422),y=randn(53,790);
   E(x,y,randn(4,29),randn(4,29),0xfff6be,0,ink,randn(.05,.31));
 }
 // Painted shafts of light and warm aerial perspective.
 for(int j=0;j<6;j++){
   double x=randn(514,808),w=randn(8,103);
   M(x,62);L(x+w,62);L(x+2*w+309,734);L(x+308,734);Z();fill(0xffec9f,0,ink,.125);
 }
 glow(689,229,279,358,0xffed9b,.65);
}
void airborne(int count,double layer=1){
 key=12918;
 for(int j=0;j<count;j++){
  double v=randn(24,89)*layer,h=randn(0,8);
  double x=std::fmod(2100+randn(-171,1726)+tt*v*.72+77*sin(tt*.7+h),2100.)-194;
  double y=std::fmod(randn(0,1140)+tt*v+29*sin(2*tt+h),1140.)-136;
  int c=pick({0xffb537,0xe97624,0xc74726,0xffdd62});
  double size=randn(4,22)*layer;
  leaf(x,y,size,.28*tt+h+sin(3*tt+h),c,0xffcb46,.4+.55*std::abs(sin(tt*2+h)));
 }
}
void pollen(){
 key=395414;
 for(int j=0;j<93;j++){
  double u=randn(0,9),r=randn(.9,4.4),x=randn(-80,1620)+54*sin(u+tt*.83)+tt*6;
  double y=randn(-40,1020)+14*cos(2*tt+u)-5*tt;
  E(x,y,r,r,0xfff8ad,0,ink,.51+.45*sin(2*tt+u));
  if(j%12==0)sparkle(x,y,7*std::max(0.,sin(tt*3+u)),.27*u);
 }
}
void foreground(double cutY=890){
 key=51719;
 for(int d:{-1,1}){
   push(800,cutY,0,d,1);
   for(int i=0;i<48;i++){
    double x=randn(177,860),y=randn(-.21,.11)*x;
    double angle=randn(-1.1,.9)+.17*sin(tt*2+.013*x);
    double h=randn(24,55)+.16*x;
    if(i%8==0)fern(x,y,h*1.5,angle,0x214237,0x497046);
    else leaf(x,y,h,-pi*.5+angle,pick({0x193e38,0x225646,0x102e36,0x315f43,0x1a423b}),0x789541,randn(.44,1.1));
    if(i%5==0)flower(x,y-h*.53,randn(15,26),0xffcb4c);
   }
   pop();
 }
}
void truss(double x,double y,double w,double h,double tilt,int hi,int mid,int shadow){
 push(x,y,tilt);
 double lo=-w*.5,up=-h*.5;
 gradient(lo,0,-lo,0,hi,mid,shadow);
 M(lo,up);L(-lo,up);L(-lo,-up);L(lo,-up);Z();fill(-1,5,0x251e25);
 for(int i=0;i<int(w*.21);i++){
  double xx=randn(lo+8,-lo-6),yy=randn(up,-up), hh=std::min(-up-yy,randn(64,457));
  M(xx,yy);C(xx-6,yy+hh*.23,xx+8,yy+hh*.65,xx-3,yy+hh);
  C(xx,yy+hh*.55,xx-4,yy+hh*.67,xx+2,yy);fill(i%4?shadow:hi,0,ink,.61);
 }
 for(int i=0;i<h/482;i++){
  double xx=randn(lo*.72,-lo*.72),yy=randn(up*.64,-up*.64);
  E(xx,yy,14,68,shadow,1.5,mid,.64,.08);
  E(xx,yy+4,9,54,mid,1.8,hi,.64,.08);
  E(xx,yy+2,6,24,shadow,1.5,shadow,.83,.08);
 }
 line(lo+3,up,lo+3,-up,4,hi,.89);pop();
}
void nail(double x,double y){
 E(x+2,y+4,11,12,0x251c26);E(x,y,11,11,0x806052,2.2,0x291c25);E(x-3,y-4,5,3,0xe29549);
}
void bottle(double x,double y,double z){
 push(x,y,0,z,z);
 for(int j=0;j<7;j++){
   double ang=randn(-.77,.87),length=randn(116,222);
   fern(0,-56,length,ang,0x667643,0xaf9a44);
   flower(length*sin(ang),-56-length*cos(ang),randn(11,26),pick({0xe1b255,0xd77a31,0xf0cc8c}));
 }
 M(-32,-114);L(32,-114);L(32,-86);C(68,-56,79,-26,42,-2);
 C(32,5,-35,5,-42,-2);C(-79,-26,-68,-56,-32,-86);Z();
 gradient(-54,-43,81,-64,0x3d7976,0x29515a,0x1a2438);fill(-1,4);
 E(0,-110,37,9,0x16363b,4,0x61796e);
 M(-34,-71);C(-52,-60,-56,-26,-37,-19);stroke(9,0x94a576,.78);
 M(-60,-42);C(-47,-25,47,-25,60,-42);stroke(3,0xd79850);
 M(-57,-32);C(-47,-17,47,-17,57,-32);stroke(3,0xd79850);pop();
}
void books(double x,double y,double z){
 push(x,y,0,z,z);
 for(int j=0;j<4;j++){
   double xx=randn(-20,25),yy=-24-44*j;int c=pick({0x8e412e,0xae6230,0x2b635c,0x6b3429});
   push(xx,yy,randn(-.037,.042));
   M(-86,-22);L(93,-22);C(107,-21,104,22,90,21);L(-86,21);
   C(-68,5,-75,-13,-86,-22);fill(0xbf8252,4,ink);
   for(int i=-3;i<=3;i++)line(-68,i*4,74,i*4,1.6,0x663c2f,.8);
   M(-86,-21);L(84,-21);C(110,-20,110,19,84,19);L(-89,19);stroke(7,c);
   M(49,-21);C(63,-4,60,9,49,20);L(83,19);C(105,9,98,-18,85,-24);Z();fill(c);
   line(74,-15,76,14,4,0xd89445);pop();
 }pop();
}
void lamp(double x,double y,double sway){
 push(x,y,sway);
 for(int i=0;i<8;i++){
  E(0,i*26,8,18,0x281e26,4,0x7e4a2e);E(0,i*26,3,9,0x382228);
 }
 E(0,226,29,34,0x39262a,5,0xc07438);
 M(-40,252);C(-67,306,-57,349,-32,358);L(32,358);C(57,349,67,306,40,252);Z();
 gradient(-23,282,35,352,0xfff1a1,0xffcc47,0xfb6a21);fill(-1,6,0x291d27);
 E(-10,304,19,41,0xfffac5,0,ink,.87,.1);
 M(-79,259);C(-66,235,-34,238,-28,208);L(28,208);C(34,238,66,235,79,259);Z();
 gradient(-79,256,80,218,0x332834,0x6a4834,0xb57538);fill(-1,5,0x291923);
 M(-66,254);L(61,254);stroke(4,0xf59c35);
 for(int d:{-1,1}){
  M(39*d,258);C(62*d,294,52*d,340,26*d,358);M(12*d,258);L(9*d,356);stroke(6,0x492a26);
 }
 M(-52,351);L(52,351);L(67,374);L(-66,374);Z();fill(0x5f3930,6,0x2a1d23);
 M(-46,358);L(52,358);stroke(4,0xfb8d30);
 E(0,378,29,8,0x2c2024);glow(0,308,210,196,0xff9f26,.49);pop();
}
void house(){
 key=8864;
 // Interior. Keep the center transparent so the moving forest reads through the arch.
 for(int d:{-1,1}){
  push(800,0,0,d,1);
  for(int j=0;j<8;j++)truss(980-118*j,414,121,1056,.01*j-0.04,0x654131,0x43282a,0x281e28);
  for(int j=0;j<3;j++)truss(565,40+j*34,78,1070,1.59,0x623628,0x512a23,0x371c1e);
  truss(508,463,96,937,-.026,0x915131,0x5c3024,0x372023);
  pop();
 }
 // Reveal the outside by clearing only the portal.
 // The C API operator is loaded directly to avoid a development-header dependency.
}
extern "C" void cairo_set_operator(ctx*,int);
void arch(double w,double top){
 M(800-w,842);L(800-w,390);C(800-w,top+84,800-w*.57,top,800,top);
 C(800+w*.57,top,800+w,top+82,800+w,390);L(800+w,842);
}
void threshold(){
 house();
 cairo_set_operator(g,0);
 arch(240,130);Z();fill(0);
 cairo_set_operator(g,2);
 // Timber trim. Nested strokes keep the opening physically fixed.
 arch(268,109);stroke(97,0x281820);
 arch(268,109);stroke(86,0x643124);
 arch(259,116);stroke(63,0x884329);
 arch(255,120);stroke(42,0xa54d26);
 arch(247,128);stroke(33,0xb8632e);
 arch(233,140);stroke(18,0xffa632);
 arch(227,146);stroke(7,0xffdd74);
 for(int j=0;j<15;j++){
  double a=randn(245,299);
  M(800-a,792);L(800-a,387);
  C(800-a,208,644,376-a,800,376-a);C(951,376-a,800+a,201,800+a,387);
  L(800+a,797);stroke(randn(1,3.7),j%3?0x813429:0xf18f35,.69);
 }
 for(int d:{-1,1}){
  push(800,0,0,d,1);
  for(int k=0;k<4;k++){
    double y=234+k*165;
    nail(268,y);
  }
  // Carved borders, inset panel and shelf.
  M(344,754);L(344,378);C(344,208,267,69,100,34);stroke(14,0x2c1c24);
  M(343,754);L(343,378);C(343,208,267,69,100,34);stroke(6,0x845032);
  M(338,608);L(908,599);L(931,824);L(342,810);Z();
  gradient(380,633,401,785,0x82452d,0x522827,0x2a1a22);fill(-1,4,0x221827);
  truss(627,594,51,577,1.555,0xba6a36,0x73351e,0x351b24);
  truss(386,719,34,195,-.04,0x854327,0x622921,0x2d1a23);nail(386,643);
  if(d==-1){books(558,565,1.1);acorn(431,516,.63,.75);}
  else{bottle(494,562,.99);books(788,566,.85);}
  for(int j=0;j<9;j++){
   double x=randn(252,866),y=randn(-20,86),len=randn(34,285);
   M(x,y);C(x-24,y+len*.41,x+45,y+len*.86,x+20,y+len);stroke(4.2,0x22372e);
   for(int k=0;k<int(len/19);k++){
     double yy=y+19*k,xx=x+6*sin(k)+k*2.1;
     int s=k%2==0?-1:1;
     leaf(xx+s*21,yy+18,randn(21,41),s*.87,pick({0x21423c,0x2d5342,0x5b6936,0x776621}),0x919340);
   }
  }
  glow(316,460,156,408,0xf97919,.23);
  pop();
 }
 // Floorboards radiate away from the door.
 gradient(700,802,760,1060,0x7c422a,0x4c2224,0x251b26);
 rect(-232,799,2100,390);
 M(555,800);L(1045,800);L(1741,1100);L(6,1100);Z();
 gradient(849,790,867,1090,0xffd16e,0xdb7932,0x733428);fill();
 for(int i=-7;i<=7;i++){
  double x=800+i*126;
  line(x,801,x+i*160,1150,4,0x3f2023,.73);
 }
 for(int i=0;i<155;i++){
  double x=randn(12,1601),y=randn(805,1055);
  E(x,y,randn(6,53),randn(.6,3.8),pick({0xce7852,0x3a1b24}),0,ink,.29);
 }
 M(536,762);L(1064,762);L(1098,797);L(495,797);Z();
 gradient(780,756,780,799,0xe8903b,0xffd977,0xab552e);fill(-1,4,0x49272a);
 M(493,797);L(1100,797);L(1100,816);L(493,816);Z();fill(0x8a3923,4,0x371823);
 line(499,796,1093,796,5,0xffde85);
 for(int j=0;j<18;j++){
   double xx=randn(571,1026);line(xx,randn(767,785),xx+randn(-43,46),randn(775,789),1.4,0x7c2d20,.45);
 }
 E(800,1002,549,121,0x2e1f27,5,0x231521);
 E(800,996,545,113,0x984329,5,0x3e1820);
 E(800,998,521,103,0xa84e29,6,0xf5b24d);
 E(800,998,467,88,0x57232a,5,0xf0a64e);
 glow(800,797,398,170,0xffb22c,.22);
}
void pantry(){
 key=984321;
 for(int d:{-1,1}){
   push(800,0,0,d,1);
   for(int i=0;i<8;i++){
     int n=8-i;
     for(int j=n;j>0;j--){
       double x=247+80*i+145*j-142+randn(-35,36);
       double y=1000-i*109+randn(-44,42);
       double z=randn(.86,1.47);
       E(x+14,y+20,90,66,0x1f1528,0,ink,.57);
       acorn(x,y,z,randn(-2,2));
     }
   }
   glow(810,759,530,490,0x290e24,.43);pop();
 }
}
ctx *canvas(surf*s){ctx*c=cairo_create(s);cairo_set_line_cap(c,1);cairo_set_line_join(c,1);return c;}
surf* bg=nullptr;surf* por=nullptr;surf* fd=nullptr;
void layer(surf*&cache,void(*draw)(),double quality=1.45){
 if(!cache){
  ctx*old=g;
  cache=cairo_image_surface_create(0,int(2032*quality),int(1260*quality));g=canvas(cache);
  cairo_scale(g,quality,quality);cairo_translate(g,216,180);draw();cairo_destroy(g);g=old;
 }
 push(-216,-180,0,1/quality,1/quality);cairo_set_source_surface(g,cache,0,0);cairo_paint(g);pop();
}
void back(){
 layer(bg,forest);
 airborne(43);pollen();
}
void door(double sway){
 layer(por,threshold);
 lamp(423,-11,.027*sin(2.4*tt)+sway);
}
void floorShadow(double x,double y,double r,double opacity){
 glow(x,y,343*r,41*r,0x472130,.91*opacity);
 E(x,y,136*r,13*r,0x3c1e28,0,ink,.48*opacity);
}
void camera(double x,double y,double zoom,double tilt=0){
 push(800,450,tilt,zoom,zoom);cairo_translate(g,-x,-y);
}
void sparkles(double x,double y,double r,double a){
 if(a<=0)return;
 for(int i=0;i<9;i++){
   double phase=i*2.4;
   sparkle(x+r*cos(phase),y+r*.78*sin(phase),(14+8*cos(i*2.9))*a,.2*phase,i%3?0xfffad6:0xffdf48);
 }
}
void burst(double x,double y,double r,double phase,int c=0xfffbd2){
 if(phase<=0||phase>=1)return;
 for(int j=0;j<14;j++){
   double a=j*2.399;
   push(x,y,a);
   M(r+16*phase,-3);L(r+124*phase+12*cos(7*j),0);L(r+16*phase,6);fill(c,0,ink,1-phase);
   pop();
 }
}
void puff(double x,double y,double r,double age){
 if(age<0||age>1)return;
 key=4451;
 for(int j=0;j<11;j++){
   double a=randn(0,tau),d=age*r*randn(.4,1.6);
   E(x+cos(a)*d,y+.41*sin(a)*d-age*29,randn(4,33)*(1-age),randn(8,30)*(1-age),0xffecb4,0,ink,.77*(1-age));
 }
}
void vibes(double t,double spread,double radius){
 double a=tt-t;
 if(a<0||a>.48)return;
 for(int d:{-1,1}){
   push(800,484,0,d,1);
   for(int i=-2;i<=2;i++){
    double u=.53*i,w=1-a/.48;
    push(spread,0,u);M(0,-5*w);L(radius*std::sqrt(a),0);L(0,7*w);
    fill(0xffec9d,0,ink,w);pop();
   }pop();
 }
}
double wink(double center,double r=.095){return ping(center-r,center,center+r);}
void walk(Ham &h,double phase,double lift,double strength=1){
 h.step=cos(phase);h.stepW=strength;
 double bounce=sin(phase)*sin(phase);
 h.y-=lift*std::pow(std::max(0.,(bounce-.025)/.975),.67)*strength;
 h.squash+=strength*(.48-bounce*.79);
 h.ear+=strength*.52*sin(phase*2+.36);
 h.lean=.104*h.step;h.tilt+=strength*.126*sin(phase+.75);
 h.pawLift=55*h.step*strength;
 h.pawDrift=13*h.step*strength;
 h.wind=.41*strength;
}
void stuff(Ham&h,double moment){
 double r=ramp(moment-.27,moment+.04),s=1-ramp(moment-.107,moment+.107);
 h.nutY=mix(176,63,r);
 h.nutX=3*(1-r)*sin(tt*8);h.nutAng=.18+.06*cos(tt*6)-.3*r;
 h.nutSize=s*1.03;h.pawX=64*s+23*(1-s);h.pawY=h.nutY+10;
 h.happy=1;h.open=ping(moment-.39,moment-.18,moment+.11);
 h.mouthW=ping(moment-.29,moment-.1,moment+.045)*1.82;
 h.blink=ramp(moment-.16,moment-.08)*(1-ramp(moment+.276,moment+.5));
 h.gazeY=6*(1-r);h.gazeX=-1.74*(1-r);
 double pop=ramp(moment+.06,moment+.3);
 h.inflate=pop+.16*bang(moment+.23,21,4.9);
 h.squash+=-.55*ping(moment-.17,moment,moment+.18)+bang(moment+.075,19,4.2);
 h.ear+=1.03*bang(moment+.115,18,5.3);
 double fall=ramp(moment+.03,moment+.36);
 h.pawY+=fall*(139+7*sin(11*tt));h.pawX+=fall*(62+7*cos(8*tt));
}
void discovery(){
 // 0 to 1.83. A landscape of one nut gives way to two enormous eyes.
 double r=ramp(.38,1.36),rise=ramp(.3,1.04);
 camera(800+30*(1-r)*sin(tt*3),mix(678,517,r),mix(2.31,1.54,r),.012*(1-r)*sin(tt*4));
 back();
 Ham h;
 h.x=800;h.z=1.2;h.y=425+44*(1-rise)+21*bang(.89);h.tilt=-.03+.079*sin(tt*4.9);
 h.squash=.25*sin(tt*9)*(1-r);
 // Behind the blades of grass until the first beat.
 double entrance=ramp(.48,1.04);
 if(entrance>.001){
   h.z=.08+1.12*entrance;h.y=300+entrance*139+16*bang(1.01);
   h.tilt*=1-ramp(1.16,1.62);
   h.panic=ping(.79,1.12,1.73); h.gazeY=9;h.blink=wink(1.338);
   h.squash=.42*ping(1.23,1.46,1.74);
   h.ear=bang(.91);h.open=.28*ping(.75,1.26,1.56);
   h.pawX=137-74*ramp(1.35,1.71);h.pawY=151+58*ping(1.16,1.47,1.78);
   h.pawLift=9*sin(10*tt)*(1-ramp(1.31,1.59));
 }
 double nutGround=678,nutZ=1.22;
 floorShadow(800,783,1.08,1);
 double pickup=ramp(1.61,1.849);
 if(entrance>.001){
   h.squash*=1-ramp(1.43,1.60);
   h.pawX=mix(h.pawX,61,ramp(1.526,1.693));
   h.pawY=mix(h.pawY,(nutGround-h.y)/h.z-20*pickup,ramp(1.4,1.62));
   h.tilt*=1-ramp(1.44,1.62);
   drawHam(h,false);
 }
 acorn(800,nutGround-24*pickup,nutZ,.144,true);
 if(entrance>.001)fingers(h);
 if(tt>1.635)burst(800,679,72,(tt-1.635)/.45);
 for(int d:{-1,1}){
   push(800,795,0,d,1);key=47346;
   for(int i=0;i<16;i++){
    double x=randn(185,461);
    double a=-.16+.84*r+.06*sin(tt*3+i*.2);
    double y=randn(-26,129);
    fern(x,y,randn(152,303),a,pick({0x31563c,0x274b44}),0x557c39);
   }pop();
 }
 sparkle(742,686,20*ping(0,.36,.72),tt);
 pop();
}
void feast(){
 // 1.83 to 4.33. Three anticipation beats, swallow and secondary ear motion.
 double pull=ramp(2.74,3.52),end=ping(3.89,4.18,4.39);
 camera(800,440+22*(1-pull),1.33-.27*pull+.055*end,-.019*bang(3.12));
 back();
 Ham h;h.z=1.23;h.y=447-28*ping(1.82,2.24,2.73)+19*ping(2.49,2.7,2.99)+4*sin(tt*7);
 h.ear=bang(1.83)*.6;
 h.tilt=-.16*ping(1.81,2.25,2.79)+.04*sin(tt*9)*pull;
 h.squash=.24*ping(2.49,2.66,2.93);
 stuff(h,3.015);
 h.nutY-=18*ping(1.86,2.27,2.66);
 h.pawY-=18*ping(1.86,2.27,2.66);
 h.blink+=wink(2.396)+ramp(3.66,3.76);
 h.tilt+=.13*end;
 h.open+=.35*ping(3.6,3.97,4.17);
 h.squash+=.54*end;
 floorShadow(800,781,1.4,1);drawHam(h);
 sparkles(801,448,424,ping(3.22,3.57,4.24));
 burst(800,453,331,(tt-3.213)/.45);
 airborne(7,1.7);foreground(901);pop();
}
double knock(){
 return bang(6.59,32,7)+bang(7.895,37,8)+1.2*bang(17.992,29,7);
}
double sway(){return .15*(bang(6.598,7.7,1.3)+bang(7.905,7.7,1.3)+1.41*bang(17.997,7.7,1.3));}
void impactFX(double time){
 double a=tt-time;
 if(a>.8||a<0)return;
 vibes(time,235,146);
 for(int d:{-1,1}){
   puff(800+226*d,488,103,a*1.92);
   for(int j=0;j<6;j++){
    double r=70+8*j;
    double tilt=d*(j*.68+tt*1.5);
    if(a<.58){
     double x=800+d*(233+sin(j*.6)*a*220),y=500+cos(j*.9)*a*285+55*a*a;
     leaf(x,y,(1-a*1.66)*r*.19,tilt,0xffcf4a);
    }
   }
 }
}
void doorway(double t){
 double a=tt-t;
 impactFX(t);
 if(a>=0&&a<.9){
   double phase=cl(a/.9);
   for(int j=0;j<4;j++){
    double x=800+sin(j*2.19+a*6)*183,y=232+cos(j*2.19+a*6)*23+27*phase;
    sparkle(x,y,19*(1-phase),a+j*.4,0xffed8b);
   }
 }
}
void approach(){
 // 4.33 to 8.375. A run into the doorway, rebound and a second attempt.
 double run=ramp(4.32,6.55),p=cl((tt-4.33)/2.27);
 double recoil=std::pow(ping(6.62,7.15,7.90),.75);
 double pitch=knock(),tilt=pitch*.018;
 camera(800+12*pitch,455+9*pitch,1.046+.116*run+.068*recoil,tilt);
 back();
 Ham h;
 h.z=.29+.39*(p*.45+p*p*.55)+.329*ramp(6.375,6.625)-.381*recoil;
 double groundY=626+147*p*p-98*recoil;
 h.y=groundY-280*h.z-87*ping(6.646,6.997,7.14)-87*ping(7.362,7.66,7.903);
 h.x=800+126*sin(5.1*p)*(1-p)+13*recoil;
 h.pawX=94;h.pawY=190;h.happy=1-ramp(6.37,6.48);h.open=.31*h.happy;
 h.blink=ping(4.34,4.7,5.24)+ping(5.72,6.0,6.12);
 h.inflate=1+.033*sin(10*tt);h.tilt=.08*sin(7*tt);
 walk(h,(tt-4.79)*pi/.6,55*h.z,1-ramp(6.36,6.63));
 // Settle the feet over the sill and build a small resistance squash.
 h.press=cl(ramp(6.39,6.61)-recoil+ramp(7.76,7.93));
 h.blink+=ramp(6.501,6.6)*(1-ramp(6.89,7.075))+ramp(7.48,7.82);
 h.squash+=.85*pitch+.73*ping(7.06,7.22,7.45);
 h.ear+=1.16*pitch+.82*h.press;
 h.panic=ramp(6.39,6.52);
 h.worry=ramp(7.09,7.38);
 h.open+=.42*ping(6.85,7.05,7.3);
 h.tilt+=.16*bang(6.59)+.11*bang(7.9);
 h.pawX+=56*ramp(6.52,6.89);h.pawY-=47*ramp(6.49,6.7);
 floorShadow(h.x,groundY,h.z,.81);drawHam(h);
 double groundAge=std::fmod(tt-4.2,.6);
 if(tt<6.59&&groundAge<.24)puff(h.x,groundY,94*h.z,groundAge/.25);
 door(sway());doorway(6.59);doorway(7.9);
 pop();
}
void squeeze(){
 // 8.375 to 11.25. Hands push the loaded cheeks. The nut exits under pressure.
 double effort=ramp(9.17,9.76),peak=ping(10.16,10.8,10.934);
 double release=ramp(10.845,11.15),j=bang(10.889,29,8);
 double tremble=effort*(1-release)*sin(tt*68);
 camera(800+5*j,489+11*j,1.833+.219*effort-.69*release,.02*j);
 back();
 Ham h;h.z=1.03-.38*release;h.y=488+36*release-114*ping(10.86,11.123,11.29);
 h.press=1-release;h.inflate=1-ramp(10.832,10.993);
 h.x=800+2*tremble+32*release;
 h.squash=.22+.075*tremble+.4*effort-.68*release+.21*peak;
 h.ear=.84*(1-release)+.29*sin(9*tt)+j;
 h.worry=.85+.15*ramp(8.51,8.74);
 h.pawX=151+33*ping(8.735,9.109,9.531)-29*effort-47*peak+65*release;
 h.pawY=146-70*ramp(8.75,9.224)+7*tremble+62*release;
 h.gazeX=-12*ping(8.59,8.792,8.916)+10*ping(8.899,9.04,9.27)-8*release;
 h.gazeY=4-9*release;
 h.tilt=.08*ping(8.381,8.73,9.011)-.108*ping(8.875,9.155,9.536)+.018*tremble;
 h.blink=(1-ramp(8.381,8.545))+ramp(9.189,9.33)*(1-ramp(10.87,10.95));
 h.panic=release;h.open=.35*peak+.94*ping(10.787,10.922,11.189);
 h.mouthW=1.33*ping(10.773,10.873,11.006);
 floorShadow(833,756,1,1);drawHam(h);
 if(tt>9.14&&tt<10.84){
   for(int d:{-1,1}){
     push(800,515,0,d,1);
     for(int k=0;k<3;k++){
       double x=180-21*k,y=-95+10*sin(tt*22+k*1.3);
       M(x-28,y);L(x-8,y-28);stroke(5,0xb64829,.78);
     }
     double drop=std::fmod((tt-9.14)*1.74+(d+1)*.22,1.);
     push(142+8*sin(drop*3),-134+88*drop,.14*d,.6+drop*.68,.6+drop*.68);
     M(0,-23);C(7,0,19,11,3,14);C(-14,17,-12,2,0,-23);fill(0xfff7da,2.4,0x90452f);pop();
     pop();
   }
 }
 if(tt>=10.845){
    double w=cl((tt-10.846)/.804);
    double y=mix(563,674,w)-1152*w*(1-w);
    double x=mix(800,671,w);
    acorn(x,y,.95*ramp(10.84,10.955),-w*6.9);
    burst(800,545,64,(tt-10.856)/.44);puff(787,533,122,(tt-10.848)/.41);
 }
 door(sway());pop();
}
void bounce(){
 // 11.25 to 13.46. Shot from ground level outside. The stem hits first.
 double spring=ping(11.249,11.43,11.685),look=ramp(11.33,11.93);
 double first=cl((tt-11.25)/.4), second=cl((tt-11.65)/.55),third=cl((tt-12.2)/.28);
 double roll=ramp(12.46,13.321);
 double x=778-49*first-67*second-24*third-82*roll;
 double ground=752;
 double tilt=-3.49-3.96*first-3.15*second-1.44*third-1.25*roll+.12*bang(13.11);
 double hop=377*(1-first*first)+131*4*second*(1-second)+38*4*third*(1-third);
 double y=ground-hop-82;
 double squash=.2*bang(11.635,38,12)+.14*bang(12.18,41,12)+.073*bang(12.45,34,10);
 camera(822-27*roll,532+9*bang(11.635)+4*bang(12.18),1.37+.089*roll,-.044+.036*roll);
 back();
 Ham h;
 h.x=1093-22*look+8*sin(tt*5);
 h.z=.91;h.y=463-93*spring+14*bang(11.53);
 h.tilt=-.12-.174*look+.113*bang(11.6);h.panic=1-ramp(12,12.6);
 h.worry=ramp(12.14,12.69);
 h.ear=.91*bang(11.58)+.06*sin(tt*5);
 h.blink=wink(11.62,.174)+wink(12.271,.12);
 h.gazeX=-8*look;h.gazeY=10*look-4;h.open=.34*(1-ramp(12.47,12.81));
 h.pawX=151-98*look;h.pawY=133+36*look+11*cos(tt*5);h.pawLift=-29+15*sin(tt*11);
 h.squash=.64*ping(11.46,11.587,11.818)+.15*sin(tt*6);
 floorShadow(h.x,722,.98,.82);drawHam(h);
 floorShadow(x,ground,cl(.59-hop*.0013,.2,.58),cl(1-hop*.002));
 push(x,y+74*squash,0,1+squash,1-squash);
 acorn(0,0,1.02,tilt);pop();
 puff(728,ground,133,(tt-11.65)/.49);puff(667,ground,71,(tt-12.20)/.35);
 sparkle(x+14,y-54,27*ping(12.94,13.139,13.31),tt*.4);
 foreground(913);pop();
}
void relapse(){
 // 13.46 to 18.16. An open path, the glance back, a pounce, and a bad decision.
 double decided=ping(13.63,14.023,14.604),desire=ramp(14.29,14.936);
 double pre=ping(14.502,14.82,14.972),flight=ping(14.82,15.004,15.176);
 double catchIt=ramp(14.795,15.199),stand=ramp(15.216,15.715);
 double secondRun=cl((tt-16.8)/1.198),p=secondRun;
 double pitch=knock();
 camera(800-29*desire*(1-ramp(15.352,16.2))+13*pitch,489+12*pitch,
   1.45+.39*desire-.31*stand-.24*p,.02*bang(15.17)+.017*pitch);
 back();Ham h;
 h.z=.59+.076*decided-.072*pre+.047*flight+.06*stand+.131*p+.233*ramp(17.769,18.044);
 double foot=685+22*decided+12*stand+74*p;
 h.x=865-31*decided-174*catchIt+109*stand+15*sin(3.9*p)*(1-p);
 h.y=foot-280*h.z-92*flight+21*pre;
 h.tilt=-.12+.19*decided-.06*desire-.36*flight+.32*bang(15.15);
 h.worry=1-.96*decided+.12*sin(tt*4);
 h.gazeX=-8+9*decided;h.gazeY=7-7*decided;
 h.ear=.1*sin(5*tt)+.6*flight-.5*pre+bang(15.17);
 h.squash=.43*pre-.28*flight+.88*ping(15.11,15.18,15.46);
 h.blink=wink(13.804,.127)+wink(14.439,.102)+ping(14.936,15.189,15.38);
 h.panic=.45*desire;h.tears=tt>14.506&&tt<14.864;
 h.pawX=70+31*pre+19*flight-15*catchIt;h.pawY=169+14*sin(tt*9)+48*flight;
 h.pawY=mix(h.pawY,188,ramp(15.02,15.17));
 h.pawX=mix(h.pawX,58,ramp(15.02,15.17));
 h.pawLift=-49*decided+15*flight;
 if(tt>=15.147){
  h.pawX=58;h.pawY=176+4*sin(tt*13);
  h.nutY=176;h.nutSize=.96;h.nutAng=-.64*(1-stand)+.14*stand;
  h.gazeX=0;h.gazeY=8;h.worry=.72*(1-ramp(15.66,16.07));
  h.panic=0;h.tilt+=.186*ping(15.442,15.77,16.052);
  if(tt>15.73){
   h.ear=.11*sin(tt*5);h.tilt+=.064*sin(tt*6);
   stuff(h,16.418);
   h.blink+=ramp(16.92,17.074)*(1-ramp(17.62,17.782))+ramp(17.812,17.973);
   h.happy=1-ramp(17.769,17.9);h.panic=ramp(17.72,17.812);
   h.open+=.32*ping(16.863,17.38,17.669);
   h.press=ramp(17.823,18.055);h.ear+=.65*h.press+1.2*pitch;h.squash+=.88*pitch;
   h.pawX+=56*ramp(17.71,17.94);h.pawY-=58*ramp(17.844,17.972);
   if(tt>16.75)walk(h,(tt-17.116)*pi/.421,54*h.z,ramp(16.75,16.99)*(1-ramp(17.856,18.015)));
  }
 }
 floorShadow(h.x,foot,h.z,.91);
 if(tt<15.147){
    floorShadow(701,670,.33,1);
    sparkle(689,601,21*ping(14.12,14.321,14.609),.61);
 }
 if(tt<15.147){
   drawHam(h,false);acorn(701,632,.55,-.73);fingers(h);
 }else drawHam(h);
 puff(723,684,127,(tt-15.158)/.47);
 sparkles(h.x,h.y,207,ping(15.363,15.735,16.168));
 burst(h.x,h.y,199,(tt-16.632)/.28);
 if(tt>17.104&&tt<17.93){
   double age=std::fmod(tt-17.1,.421);
   puff(h.x,foot,97*h.z,age/.29);
 }
 door(sway());doorway(17.994);pop();
}
void punchline(){
 // 18.16 to 20. Pull through the pantry. The house is already packed.
 double pull=ramp(18.287,19.342);
 double pulse=knock();
 camera(800+12*pulse,480+14*pulse,1.298-.406*pull,.016*pulse);
 back();
 Ham h;
 h.x=800; h.y=488+7*pull;h.z=1.014;
 h.inflate=1;h.press=1;h.ear=.67+.86*pulse-.38*ramp(18.587,19.024);
 h.squash=.7*pulse+.27*pull;h.tilt=.084*sin(tt*8)*(1-pull)-.09*pull;
 h.pawX=142-26*pull;h.pawY=141+31*pull;
 h.blink=1-ramp(18.396,18.55)+wink(19.246);
 h.worry=ramp(18.67,18.921);h.gazeX=-9*ping(18.44,18.804,19.003)+8*ping(18.892,19.132,19.577);
 h.panic=.89*(1-pull);h.gazeY=4*pull;h.tears=tt>19.587;
 h.open=.28*ping(19.129,19.487,19.718);
 floorShadow(800,768,1,.9);drawHam(h);
 door(sway());doorway(17.994);
 // A dislodged leaf swirls down and lands on the crest.
 double r=ramp(18.486,19.64);
 double x=mix(599,794,r)+sin(10*r)*60*(1-r),y=mix(147,336,r)-18*sin(3*pi*r);
 leaf(x,y,31,.41+r*4.9,0xe15124,0xffca4d);
 // Near-plane scale changes faster than the portal, revealing both stacks.
 if(pull>.004){
   double k=1+2.9*std::pow(1-pull,1.82);
   push(800,580,0,k,k);cairo_translate(g,-800,-580);layer(fd,pantry);pop();
 }
 sparkle(330,840,19*ping(19.41,19.719,19.98),.43);
 pop();
}
void scene(){
 if(tt<1.833)discovery();else if(tt<4.333)feast();else if(tt<8.375)approach();
 else if(tt<11.25)squeeze();else if(tt<13.458)bounce();else if(tt<18.166)relapse();else punchline();
}
// A fixed, seeded paper grain in camera space. No source photos or other images.
struct Tooth{int8_t value,shiftX,shiftY,blue;};
std::vector<Tooth> grain;
std::vector<u32> buff;
int W=1600,H=900;
double hashGrid(int x,int y){
 u32 v=u32(x)*747796405u+u32(y)*2891336453u;
 v=(v^v>>16)*2246822519u;v=(v^v>>13)*3266489917u;
 return double(v&65535)/32767.5-1.;
}
double wash(double x,double y){
 int a=std::floor(x),b=std::floor(y);double u=smooth(x-a),v=smooth(y-b);
 return mix(mix(hashGrid(a,b),hashGrid(a+1,b),u),mix(hashGrid(a,b+1),hashGrid(a+1,b+1),u),v);
}
void paperGrain(){
 key=542799;
 grain.resize(W*H);buff.resize(W*H);
 double k=1600./W;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  double a=x*k,b=y*k,rad=(a-800)*(a-800)/640000+(b-423)*(b-423)/390625;
  double cloud=wash(a/26,b/26),swirl=wash(a/9,b/9),tooth=wash(a/3.4,b/3.4),paper=randn(-1,1);
  double dx=.33*cloud+.57*swirl+.44*tooth+.33*paper,dy=.55*wash(a/11+72,b/13+11)+.59*randn(-1,1);
  double vignette=-24*rad*rad;
  int grainval=std::lround(5.9*cloud+3.6*swirl+4.1*tooth+9.2*paper+vignette+2.1);
  if(x<3||y<3||x>W-4||y>H-4)dx=dy=0;
  grain[y*W+x]={(int8_t)grainval,(int8_t)std::lround(dx*.82),(int8_t)std::lround(dy*.73),(int8_t)std::lround(3.7*swirl-.35*vignette)};
 }
}
inline int sat(int v){return std::min(255,std::max(0,v));}
void finish(surf*s){
 cairo_surface_flush(s);
 auto pixels=(u32*)cairo_image_surface_get_data(s);
 std::copy_n(pixels,W*H,buff.data());
 for(int i=0;i<W*H;i++){
  Tooth a=grain[i];u32 p=buff[i],q=buff[i+a.shiftX+int(a.shiftY)*W];
  int gap=a.value;
  int R=sat(((int((p>>16)&255)*3+int((q>>16)&255))>>2)+gap);
  int G=sat(((int((p>>8)&255)*3+int((q>>8)&255))>>2)+gap);
  int B=sat(((int(p&255)*3+int(q&255))>>2)+gap+a.blue);
  pixels[i]=0xff000000u|R<<16|G<<8|B;
 }
 cairo_surface_mark_dirty(s);
}
int main(int argc,char**argv){
 if(argc<2){std::fprintf(stderr,"Usage: orchard WIDTH FPS SECONDS > frames.bgra | orchard WIDTH --still TIME OUTPUT.png\n");return 2;}
 W=std::atoi(argv[1]);H=W*9/16;
 if(W<320||W>3840||W%32){std::fprintf(stderr,"Width must be divisible by 32, 320..3840\n");return 2;}
 bool still=argc==5&&std::string(argv[2])=="--still";
 if(!still&&argc!=4)return 2;
 int fps=still?24:std::atoi(argv[2]);double dt=std::atof(argv[3]);
 if(fps<=0||fps>60||!std::isfinite(dt)||dt<0||dt>20)return 2;
 auto s=cairo_image_surface_create(1,W,H);g=canvas(s);cairo_scale(g,W/1600.,W/1600.);paperGrain();
 int frames=still?1:int(std::round(dt*fps));
 if(frames<1)return 2;
 for(int i=0;i<frames;i++){
  tt=still?dt:double(i)/fps;
  rect(0,0,1600,900,0x472022);
  scene();finish(s);
  if(still){if(cairo_surface_write_to_png(s,argv[4])!=0)return 1;}
  else if(std::fwrite(cairo_image_surface_get_data(s),4,W*H,stdout)!=size_t(W*H))return 1;
 }
 cairo_destroy(g);cairo_surface_destroy(s);for(auto s:{bg,por,fd})if(s)cairo_surface_destroy(s);
 return 0;
}
