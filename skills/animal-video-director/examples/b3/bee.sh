#!/usr/bin/env bash
# The Sneeze Express. An original eight-second cel animation, drawn from geometry.
# Run bash bee.sh [preview.mp4] on little-endian Linux with Bash, g++, libcairo.so.2
# and ffmpeg (libx264). No source images, font files or network access required.
# Times below are seconds. Change the choreography in scene(), bee() and daisy().
set -euo pipefail
movie=${1:-preview.mp4}
work=$(mktemp -d ./bee-build.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
g++ -O3 -std=c++17 -x c++ - -o "$work/bee" -l:libcairo.so.2 <<'CPP'
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <algorithm>
using namespace std;
// The small Cairo ABI used here does not need development headers.
extern "C" {
struct C; struct S; struct P;
S* cairo_image_surface_create(int,int,int); C* cairo_create(S*);
unsigned char* cairo_image_surface_get_data(S*);
void cairo_destroy(C*); void cairo_surface_destroy(S*); void cairo_surface_flush(S*);
void cairo_save(C*); void cairo_restore(C*); void cairo_translate(C*,double,double);
void cairo_rotate(C*,double); void cairo_scale(C*,double,double);
void cairo_set_source_rgba(C*,double,double,double,double);
void cairo_move_to(C*,double,double); void cairo_line_to(C*,double,double);
void cairo_curve_to(C*,double,double,double,double,double,double);
void cairo_arc(C*,double,double,double,double,double); void cairo_close_path(C*);
void cairo_fill(C*); void cairo_fill_preserve(C*); void cairo_stroke(C*);void cairo_clip(C*);
void cairo_paint(C*);void cairo_set_line_width(C*,double);
void cairo_set_line_cap(C*,int); void cairo_set_line_join(C*,int);
P* cairo_pattern_create_linear(double,double,double,double);
P* cairo_pattern_create_radial(double,double,double,double,double,double);
void cairo_pattern_add_color_stop_rgba(P*,double,double,double,double,double);
void cairo_set_source(C*,P*);void cairo_pattern_destroy(P*);
}
constexpr int W=1280,H=720,ink=0x31202a,coal=0x332635,red=0xe53e29,lemon=0xffcf39,
    ivory=0xfff7da,milk=0xfffdf0,sea=0x21524c;
constexpr double pi=3.14159265;
C*g;double t,pan;
double sat(double x){return clamp(x,0.,1.);}
double ease(double a,double b){double q=sat((t-a)/(b-a));return q*q*(3-2*q);}
double beat(double a,double b,double c){return ease(a,b)*(1-ease(b,c));}
double spring(double at,double k=17,double loss=4){
    double d=t-at;return d<0?0:exp(-d*loss)*sin(k*d);}
double cycle(double x,double n){return x-floor(x/n)*n;}
void go(double x=0,double y=0,double r=0,double sx=1,double sy=1){
    cairo_save(g);cairo_translate(g,x,y);cairo_rotate(g,r);cairo_scale(g,sx,sy);}
void back(){cairo_restore(g);}
void rgb(int c,double a=1){cairo_set_source_rgba(g,(c>>16)/255.,(c>>8&255)/255.,(c&255)/255.,sat(a));}
void stop(P*p,double k,int c,double a=1){cairo_pattern_add_color_stop_rgba(p,k,(c>>16)/255.,(c>>8&255)/255.,(c&255)/255.,a);}
void use(P*p){cairo_set_source(g,p);cairo_pattern_destroy(p);}
void wash(int a,int b,double top,double bot){P*p=cairo_pattern_create_linear(0,top,0,bot);stop(p,0,a);stop(p,1,b);use(p);}
void glow(double x,double y,double r,int c,double alpha){auto p=cairo_pattern_create_radial(x,y,0,x,y,r);stop(p,0,c,alpha);stop(p,1,c,0);use(p);cairo_paint(g);}
void m(double x,double y){cairo_move_to(g,x,y);}void l(double x,double y){cairo_line_to(g,x,y);}
void b(double x,double y,double u,double v,double s,double z){cairo_curve_to(g,x,y,u,v,s,z);}
void line(int c,double w=4,double a=1){rgb(c,a);cairo_set_line_width(g,w);cairo_stroke(g);}
void celFill(int c,double w=0,int stroke=ink,double a=1){
    cairo_close_path(g);rgb(c,a);if(w){cairo_fill_preserve(g);line(stroke,w);}else cairo_fill(g);}
void ring(double x,double y,double r,double s,double angle=0){
    go(x,y,angle,r,s);m(1,0);cairo_arc(g,0,0,1,0,2*pi);back();cairo_close_path(g);}
void oval(double x,double y,double w,double h,int c,double z=0,int edge=ink,double r=0,double a=1){
    ring(x,y,w,h,r);celFill(c,z,edge,a);}
void dot(double x,double y,double r,int c,double w=0,int edge=ink){oval(x,y,r,r,c,w,edge);}
void spark(double x,double y,double r,int c){
    go(x,y);for(int i=0;i<10;i++){double a=i*pi/5-pi/2,s=i%2?.48*r:r;
        if(i)l(cos(a)*s,sin(a)*s);else m(0,-s);}celFill(c,r*.095,0x713726);back();}
void curl(double x,double y,double size){
    go(x,y,0,size,size);
    m(-145,0);b(-185,-4,-120,-16,-95,-14);b(-114,-44,-63,-57,-44,-40);
    b(-59,-119,47,-106,39,-50);b(68,-80,101,-52,84,-28);b(120,-36,128,-9,100,-8);
    b(227,5,87,11,50,9);b(-12,15,-100,10,-145,0);celFill(0xfff5d4,0,ink,.92);
    m(-100,-11);b(-32,-2,-5,-30,20,-18);b(37,-7,41,-8,80,-7);b(42,5,-12,9,-100,-11);celFill(0xf0d4b5,0,ink,.62);
    m(-29,-61);b(-5,-90,22,-60,5,-46);b(0,-42,-8,-43,-10,-48);line(0xf5dfbe,3);back();}
void scenery(){
    wash(0x358fae,0xffecac,0,541);cairo_paint(g);
    double sun=1060-pan*.035;
    go(sun,116);
    for(int i=0;i<22;i++){go(0,0,i*2*pi/22);m(0,0);l(1100,-79);l(1100,79);celFill(0xffed9b,0,ink,.083);back();}
    glow(0,0,370,0xffdc79,.82);dot(0,0,57,0xffe388);dot(-2,-3,51,0xfff3b6);back();
    for(int i=0;i<6;i++)curl(cycle(278*i+200-pan*.12-t*13,1668)-190,118+95*(i%3)+20*sin(i*87.),.65+(i%4)*.14);
    // Three independently scrolling ridges and small scalloped orchards.
    for(int j=0;j<3;j++){
        int colors[]={0x77b5a3,0x579f87,0x357e73};
        double step=410-j*65;
        go(-cycle(pan*(.19+j*.17),step*2),0);
        for(int i=-1;i<10;i++){
            double x=i*step,y=492+64*j+27*cos(i*pi);
            m(x-step*.81,790);b(x-step*.68,y-150,x+step*.62,y-141,x+step*.72,785);
            wash(colors[j],0xb8cf7c,y-68,y+148);cairo_fill(g);
            for(int k=0;k<3;k++){double X=x+18*k,Y=y-46;
                oval(X,Y,10,19+9*sin(k*34.+j),colors[j],0,ink,.29*k-.15);}
            m(x-step*.44,y+98);b(x-step*.04,y-24,x+step*.31,y+58,x+step*.5,y+134);
            b(x+30,y+33,x-step*.25,y+88,x-step*.44,y+98);celFill(0xffeb84,0,ink,.25);
        }back();}
    for(int i=0;i<22;i++){
        double x=cycle(i*76-pan*.62,1672)-170,y=561+24*sin(i*1.71);
        oval(x,y,76,67,0x387b60);oval(x-4,y-5,70,61,0x639947);
        for(int k=0;k<3;k++)oval(x-36+21*k,y-30+7*sin(i+k),5,11,0x9eb954,0,ink,k-.7);
    }
    m(-1,597);for(int i=-1;i<=W+18;i+=18)l(i,569+14*sin((i+pan*.77)*.009)+9*cos((i+pan*.77)*.018));
    l(W+20,H);l(-1,H);wash(0xccdc65,0x589446,560,720);cairo_fill(g);
    for(int i=0;i<110;i++){
        double x=cycle(i*107.3-pan*(.8+.045*(i%5)),1390)-50,y=592+cycle(i*71.3,126);
        oval(x,y,11+9*sin(i*44.),3,i%2?0x8fb84a:0xe3de62,0,ink,-.12);
        if(i%4==1){m(x,y);l(x-4,y-19);line(0x55823d,2);
            oval(x-5,y-19,5,8,i%3?0xffbd3d:0xf17d4b,0,ink,-.42);}}
    // Wind streaks are tapered, with a few airborne leaves in front of the distant hills.
    for(int i=0;i<21;i++){
        double x=cycle(i*579.71-t*(430+107*(i%5))-pan,1650)-240;
        double y=77+cycle(i*71.73,511)+27*sin(4*t+i);
        go(x,y,-.08*cos(i+t*3));m(0,0);b(44,-5,119,-4,181,2);b(127,0,45,1,0,0);celFill(milk,0,ink,.42);
        if(i%3==1)oval(157,-1,11,5,i%2?0xffe4a7:0xff9770,0,ink,7*t+i);
        back();}
}
void foreground(){
    for(int i=0;i<31;i++){
        double x=cycle(i*119.4-pan*1.54,1470)-75;
        go(x,754+21*cos(97*i),-.42+.13*sin(t*4+i));
        for(int j=-1;j<=1;j++)oval(10*j,-26,13,52+26*sin(i*24.+j),j?0x33744b:0x215e46,0,ink,.51*j);
        if(i%3==0){m(1,0);b(24,-73,-18,-92,2,-131);line(0x286043,6);
            for(int j=-1;j<=1;j++)oval(j*13,-128,14,25,j?0xf08157:0xffb15e,0,ink,.64*j);}
        back();}
}
// Scarf geometry follows a travelling wave rooted at the neck.
void streamer(double len,double off,double phase){
    auto wave=[&](double u){return -32+u*off+(8+u*18)*sin(u*11-21*t+phase)*u;};
    auto band=[&](double a,double e,int color,double edge){
        for(int i=0;i<=26;i++){double u=a+(e-a)*i/26;
            if(!i)m(-len*u,wave(u)-11-u*4);else l(-len*u,wave(u)-11-u*4);}
        for(int i=26;i>=0;i--){double u=a+(e-a)*i/26;l(-len*u,wave(u)+11+u*4);}
        celFill(color,edge);};
    band(0,1,red,4);for(double u=.28;u<.95;u+=.145)band(u,u+.045,0xffdb85,0);
}
void hand(double x,double y,double ang){
    go(x,y,ang);oval(-11,2,8,20,0xe4d2b9,3);oval(6,0,19,19,ivory,3.4);
    oval(2,-13,13,8,milk,3,ink,-.45);for(int n=0;n<2;n++){m(16,n*7-5);l(24,n*7-5);line(0x865452,2);}
    back();}
void bee(double X,double Y,double rot,double sx,double sy){
    double hit=beat(4.09,4.19,4.57),sniff=beat(4.68,4.86,5.05)+beat(5.06,5.38,5.67),
           achoo=beat(5.63,5.76,6.04),daze=ease(6.49,6.7);
    go(X,Y,rot,sx*1.09,sy*1.09);
    // Two glassy wings pivot about the thorax on ones.
    for(int i=1;i>=0;i--){
        double f=sin(t*2*pi*9.4+i*.78);
        go(-38,-43,-.35-.46*i+(.48-.19*daze)*f,1-i*.14,1-i*.17);
        m(0,0);b(-19,-28,-114,-110,-63,-142);b(-6,-185,30,-101,0,0);celFill(0xdcffff,4,0x302f42,.86);
        m(-4,-8);b(-26,-65,-73,-101,-38,-134);b(-54,-93,-17,-65,-4,-8);celFill(0x8ac9d5);
        oval(-44,-119,10,21,milk,0,ink,.43,.87);back();}
    // Rubber-hose legs with little upturned brown boots.
    for(int i=0;i<2;i++){
        go(-49+i*39,45+i*9,-.25+.22*sin(17*t+i*1.9)-.87*daze);
        m(0,0);b(-19,54,-54,44,-95,25);line(ink,10);
        go(-95,25,-.16);oval(7,-3,13,11,0xf69944,3);
        m(0,-6);b(-15,-15,-17,-37,-35,-26);b(-49,-8,-28,19,3,8);celFill(0x92392c,4);
        m(-36,-18);b(-28,-36,-23,-26,-20,-25);line(0xffb366,4);back();back();}
    // Stripes are clipped to the egg-shaped abdomen.
    m(-126,-21);l(-170,3);l(-126,16);celFill(coal,4);
    go(-53,4,-.09);ring(0,0,87,74);celFill(lemon,5);
    go();ring(0,0,86,73);cairo_clip(g);
    for(int k=0;k<3;k++){
        double x=-118+64*k;m(x,-90);b(x-44,-40,x-43,47,x-3,93);l(x+36,94);
        b(x-4,41,x-3,-38,x+39,-92);celFill(coal);}
    oval(-8,80,89,44,0xa82f23,0,ink,-.15,.27);back();back();
    streamer(243,-24,0);streamer(207,21,2);oval(0,29,30,63,red,4,ink,.44);
    // Front fist pumps forward into the wind.
    double arm=12*sin(15*t)-30*sniff+24*daze;
    m(-34,38);b(-60,89,-5,109,40,79+arm);line(ink,13);
    hand(46,78+arm,-.5+arm*.021);
    go(64,-16,-.07+.11*sniff+.07*sin(t*6));
    for(int i=0;i<2;i++){
        double u=i*42-65+9*cos(12*t+2*i);
        m(i*36-30,-65);b(i*36-45,-112,u+25,-133,u,-128);line(ink,5.5);
        dot(u,-128,10,ink);dot(u-2,-131,3,ivory);}
    // Honey face, caramel shadow and red flight goggles.
    ring(0,1,92,91);celFill(0xffb733,5);
    oval(5,-6,84,82,0xffd64e);
    m(-88,-23);l(-29,-30);l(-28,0);l(-91,6);celFill(0xb43622,4);
    oval(-78,-8,8,15,0xf7a34f,3);
    double shut=max({hit,achoo,beat(.92,1.,1.1),beat(2.47,2.53,2.61),beat(5.19,5.39,5.69)});
    for(int i=1;i>=0;i--){
        go(-17+73*i,-22-i*3,.04-.1*i,i?.83:1,1);
        oval(0,0,45,51,0xad2d25,4.8);oval(0,-2,44,47,red);
        oval(0,-1,35,39,ivory,3.7);m(-32,-33);b(-26,-43,-10,-46,-4,-45);line(0xffab7c,4);
        if(shut>.52){m(-23,-6);l(18,1);l(-19,10);line(ink,6);}
        else{
            double dx=14-5*sniff+5*sin(23*t)*daze,dy=3+5*sin(t*6)+4*sniff+8*cos(23*t)*daze;
            if(t>2.6&&t<4.22){dx=13;dy=5;}
            oval(dx,dy,15,24,ink);oval(dx-3,dy-10,5,8,milk);dot(dx+6,dy+6,3,milk);}
        m(-22,-22);b(-16,-30,-10,-31,-3,-31);line(0xffffff,5,.82);back();}
    for(int i=0;i<2;i++){
        go(-16+i*69,-73-10*sniff-7*daze,(i?-.21:.28)*(1-2*ease(2.67,2.95)));
        m(-22,0);b(-15,-7,11,-8,20,0);line(ink,7);back();}
    oval(-27,35,20,11,0xfe8350,0,ink,-.22);
    for(int i=0;i<3;i++)dot(-37+9*i,36-3*(i%2),2.5,0xb94127);
    if(t<2.7){
        m(8,35);b(18,39,42,44,61,30);b(59,61,20,64,8,35);celFill(milk,3.8);
        m(34,40);l(37,54);line(ink,2);
    }else if(t<4.16){
        m(3,29);b(25,43,44,38,62,30);b(52,77,25,75,3,29);celFill(ink,3);
        oval(36,55,11,6,0xf66758);
    }else{
        oval(38,50,10+7*sniff+17*achoo,7+12*sniff+17*achoo,ink,2);
        oval(38,53+5*sniff+9*achoo,6+6*sniff+9*achoo,3+4*sniff+5*achoo,0xf56557);}
    double nose=1+.26*sniff;
    oval(68,17,19*nose,13*nose,t>4.14?0xde4634:ink,3.5);oval(72,12,7,3,ivory);
    if(t>4.19)for(int i=0;i<11;i++){
        double a=i*2.4;dot(18+cos(a)*40,25+14*sin(a),2+i%3,0xffeb87,1,0xd48622);}
    back();back();
    if(t>6.61)for(int i=0;i<4;i++){
        double a=t*5+i*pi/2;go(X+106*cos(a),Y-188+19*sin(a),a);spark(0,0,15+3*sin(a),lemon);back();}
}
void daisy(double fx,double fy,double base,double angle){
    for(int j=0;j<3;j++){m(base,790);b(base+5,535,fx+114,fy+135,fx,fy);line(j==0?0x25372a:j==1?0x498134:0x87ae38,j==0?29:j==1?21:7);}
    for(int i=0;i<2;i++){
        go(base-4,619+i*26,angle*.15,i?-1:1,1);
        m(0,0);b(-25,-119,-130,-126,-170,-117);b(-119,-83,-112,-4,0,0);celFill(0x55a345,5,0x284635);
        m(-4,-6);b(-77,-78,-111,-92,-134,-103);line(0xb3d75d,5);back();}
    go(fx,fy,angle,.93,1);
    for(int j=0;j<12;j++){
        go(0,0,j*pi/6+.036*sin(j*61+t*5));
        m(0,-29);b(-82,-89,-30,-164,9,-151);b(55,-150,56,-78,0,-29);celFill(0xffefc8,4.4,0x4b3427);
        m(-6,-44);b(-38,-89,-32,-145,5,-146);b(37,-144,43,-98,-6,-44);celFill(milk);
        back();}
    dot(-8,0,67,0xf59b21,5);dot(-14,-8,59,0xffc62e);
    for(int i=0;i<42;i++){double a=i*2.4,r=sqrt(i)*8.1;dot(-12+r*cos(a),r*sin(a),3.5,i%3?0xffe05b:0xe98e13);}
    oval(-37,-32,17,7,0xffed85,0,ink,-.64);back();}
void scene(){
    pan=540*min(2.65,t);if(t>2.65){double d=min(t-2.65,.85);pan+=540*d*(1-d/1.7);}
    scenery();
    double reach=ease(2.6,3.87),impact=beat(3.83,4.17,4.57),blast=ease(5.69,6.24),
        inhale=beat(4.69,4.86,5.05)+beat(5.13,5.42,5.68),coil=beat(4.1,4.18,4.5),
        sneeze=beat(5.62,5.76,6.03),tilt=spring(4.46,13,3)+spring(5.82,12,2.6);
    double base=1050+(1660-pan)*1.25;
    double fx=base-121+97*beat(3.04,3.8,4.13)-224*impact+82*tilt+116*beat(5.73,5.98,6.37);
    double fy=363+9*sin(4*t)+12*impact;
    double x=342+78*sin(4*t)*(1-reach)+123*ease(1.,2.7)+98*reach-36*coil-30*inhale
        +33*sneeze-277*blast+129*ease(6.38,7.6);
    double y=338+sin(t*7)*11+57*sin(t*5)*(1-reach)+46*reach-31*inhale-114*beat(5.76,6.08,6.54)+49*spring(6.42,9,2);
    double angle=-.09+.12*sin(5*t)*(1-reach)-.27*inhale+.31*sneeze-2*pi*ease(5.79,6.59)+.32*spring(6.54,13,3);
    daisy(fx,fy,base,-.03+.28*impact+.27*tilt+.06*sin(3*t));
    bee(x,y,angle,1-.2*coil-.13*inhale+.21*sneeze,1+.13*coil+.14*inhale-.19*sneeze);
    // Pollen spray and sneeze, each with its own impulse and deceleration.
    for(int j=0;j<2;j++){
        double age=t-(j?5.74:4.14);if(age<0||age>.91)continue;
        for(int i=0;i<85;i++){
            double a=i*2.4,vel=92+fmod(i*143.,362.),travel=vel*(1-exp(-3.1*age))*.69;
            double px=(j?695:653)+travel*(j?1.1+.57*cos(a):-.37+cos(a));
            double py=(j?397:354)+travel*sin(a)*(j?.53:.84)+age*age*103;
            double size=(j?6:10)*(1-age/.91)*(.43+.57*sin(i*11.)*sin(i*11.));
            oval(px,py,size*(j?1.8:1),size,j?ivory:i%2?0xffed89:0xffca36,0,ink,.55*sin(a),.93-age);}
        if(!j&&age<.34)for(int i=0;i<11;i++){
            double a=2*pi*i/11;go(647,352,a);m(97+age*250,0);l(134+age*250,-7);l(137+age*250,7);celFill(0xffefa0,0,ink,1-age*3);back();}
    }
    foreground();
}
int main(){
    for(int f=0;f<192;f++){
        t=f/24.;S*s=cairo_image_surface_create(1,W,H);g=cairo_create(s);
        cairo_set_line_cap(g,1);cairo_set_line_join(g,1);
        scene();cairo_surface_flush(s);
        auto*buf=cairo_image_surface_get_data(s);
        // Fine emulsion grain and slight corner falloff.
        unsigned seed=1381+f%5;
        for(int i=0;i<W*H;i++){
            seed=1664525*seed+1013904223;
            int x=i%W-W/2,y=i/W-H/2;
            int d=int(seed>>28)-6-((x*x+3*y*y)>>16);
            for(int k=0;k<3;k++)buf[i*4+k]=clamp(int(buf[i*4+k])+d,0,255);}
        if(fwrite(buf,1,W*H*4,stdout)!=W*H*4)return 1;
        cairo_destroy(g);cairo_surface_destroy(s);
    }
}
CPP
"$work/bee" | ffmpeg -v error -n -f rawvideo -pixel_format bgra -video_size 1280x720 -framerate 24 -i pipe:0 \
    -an -c:v libx264 -preset veryfast -threads 4 -crf 20 -pix_fmt yuv420p -movflags +faststart "$movie"
