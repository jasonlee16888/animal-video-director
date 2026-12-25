// The Best Seat | a procedural miniature theater
// Dependencies: a C++17 compiler only. No asset downloads or shader runtime.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <string>
using namespace std;
using F=float;
constexpr F pi=3.14159265f;
inline F sat(F a){return min(1.f,max(0.f,a));}
inline F smooth(F x){return x*x*(3-2*x);}
inline F s(F a,F b,F t){return smooth(sat((t-a)/(b-a)));}
inline F sq(F x){return x*x;}
inline F bell(F x){return expf(-x*x);}
inline F window(F a,F b,F c,F d,F t){return s(a,b,t)*s(d,c,t);}
struct V{
 F x=0,y=0,z=0;
 V()=default;
 V(F a,F b,F c):x(a),y(b),z(c){}
 V operator+(V b)const{return V(x+b.x,y+b.y,z+b.z);}
 V operator-(V b)const{return V(x-b.x,y-b.y,z-b.z);}
 V operator-()const{return V(-x,-y,-z);}
 V operator*(F b)const{return V(x*b,y*b,z*b);}
 V operator/(F b)const{return *this*(1/b);}
 V operator*(V b)const{return V(x*b.x,y*b.y,z*b.z);}
 V &operator+=(V b){return *this=*this+b;}
};
inline V operator*(F b,V a){return a*b;}
template<class T>T mix(T a,T b,F x){return a+(b-a)*x;}
inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
inline F len(V a){return sqrtf(dot(a,a));}
inline V unit(V a){return a/sqrtf(dot(a,a)+1e-15f);}
const V X(1,0,0),Y(0,1,0),Z(0,0,1),white(1,1,1);
struct Axis{
 V x=X,y=Y,z=Z;
 V operator*(V p)const{return x*p.x+y*p.y+z*p.z;}
 Axis operator*(Axis b)const{return {*this*b.x,*this*b.y,*this*b.z};}
};
Axis pitch(F a){return {X,{0,cosf(a),sinf(a)},{0,-sinf(a),cosf(a)}};}
Axis yaw(F a){return {{cosf(a),0,-sinf(a)},Y,{sinf(a),0,cosf(a)}};}
Axis roll(F a){return {{cosf(a),sinf(a),0},{-sinf(a),cosf(a),0},Z};}
inline uint32_t scramble(uint32_t h){h^=h>>16;h*=0x7feb352d;h^=h>>15;h*=0x846ca68b;h^=h>>16;return h;}
inline F randf(uint32_t &seed){return (seed=1664525u*seed+1013904223u)*2.3283064365e-10f;}
inline F rh(int x,int y){return scramble(219843u*x+98453101u*y)*2.3283064365e-10f;}
inline F noise(F x,F y){
 int a=floorf(x),b=floorf(y);x=smooth(x-a);y=smooth(y-b);
 return mix(mix(rh(a,b),rh(a+1,b),x),mix(rh(a,b+1),rh(a+1,b+1),x),y);
}
int W,H;
F t,fl,focus,aperture;
V eye,rightv,up,fw;
struct Pix {V c;F d=1e5f;};
vector<Pix> buf;
void camera(V pos,V look,F fov,F focal,F stop){
 eye=pos;fw=unit(look-pos);rightv=unit(cross(Y,fw));up=cross(fw,rightv);
 fl=.5f*W/tanf(fov*pi/360);focus=focal;aperture=stop*W/1280;
}
inline V project(V p){
 p=p-eye;F d=dot(p,fw);F scale=fl/max(.001f,d);
 return {W*.5f+scale*dot(p,rightv),H*.5f-scale*dot(p,up),d};
}
struct Vertex{V p,c;};
inline Vertex at(V p,V col){return {project(p),col};}
inline bool valid(V a){return a.z>.045f&&a.x>=-12&&a.x<W+12&&a.y>=-12&&a.y<H+12;}
void tri(Vertex a,Vertex b,Vertex c){
 if(min({a.p.z,b.p.z,c.p.z})<.035f)return;
 int lo=max(0,(int)ceilf(min({a.p.x,b.p.x,c.p.x}))),hi=min(W-1,(int)max({a.p.x,b.p.x,c.p.x}));
 int l=max(0,(int)ceilf(min({a.p.y,b.p.y,c.p.y}))),h=min(H-1,(int)max({a.p.y,b.p.y,c.p.y}));
 if(lo>hi||l>h)return;
 V u=b.p-a.p,v=c.p-a.p;
 F area=u.x*v.y-u.y*v.x;
 if(fabsf(area)<1e-7f)return;
 F k=1/area;
 for(int y=l;y<=h;y++){
  Pix*line=&buf[y*W];
  for(int x=lo;x<=hi;x++){
   F j=((x-a.p.x)*v.y-(y-a.p.y)*v.x)*k;
   F m=(u.x*(y-a.p.y)-u.y*(x-a.p.x))*k;
   if(j<-.0001f||m<-.0001f||m+j>1.0001f)continue;
   F d=a.p.z+j*u.z+m*v.z;
   if(d<line[x].d)line[x]={a.c+(b.c-a.c)*j+(c.c-a.c)*m,d};
  }
 }
}
void fiber(V a,V b,V col,F alpha){
 V delta=b-a;int n=1+(int)max(fabsf(delta.x),fabsf(delta.y));
 F step=1.f/n;
 for(int k=0;k<=n;k++){
  V p=a+delta*(k*step);int x=p.x,y=p.y;
  if(x<0||x>=W-1||y<0||y>=H-1)continue;
  F xx=p.x-x,yy=p.y-y;
  for(int j=0;j<2;j++)for(int i=0;i<2;i++){
   Pix &z=buf[(y+j)*W+x+i];
   if(p.z>z.d+.001f)continue;
   F a1=(i?xx:1-xx)*(j?yy:1-yy)*alpha;
   z.c=mix(z.c,col,a1);
   if(a1>.68f)z.d=p.z;
  }
 }
}
inline V light(V p,V n,V al,F shiny=0){
 V v=unit(eye-p);
 V key=unit(V(1.7,1.8,2.35)-V(p.x*.28,p.y*.4,p.z*.24));
 V rim=unit(V(-2.75,1.54,-1.9)-V(p.x*.31,p.y*.25,p.z*.31));
 V gold(1,.45,.14),ice(.55,.86,1.35);
 F fr=1-sat(dot(n,v)),back=sq(fr);
 F a=sat((dot(n,key)+.25f)/1.25f),b=sat((dot(n,rim)+.14f)/1.14f);
 V col=al*(V(.065f,.071f,.106f)+V(.06,.115,.189)*(n.y*.5+.5)+V(.81,.93,1.09)*sq(a)+gold*(1.44f*sq(b))+V(.175,.094,.053)*sat(-n.y));
 col+=gold*(back*b*2.32f)+ice*(back*a*.56f);
 if(shiny>0)col+=shiny*(ice*powf(sat(dot(n,unit(key+v))),48)+gold*powf(sat(dot(n,unit(rim+v))),36));
 return col;
}
// Parametric surfaces with a short fiber coat locked to the animated UVs.
struct Knot{V p,n,c,q;};
uint32_t objectId;
template<class G,class C>void form(G point,C shade,int u,int v,F coat=0,F shine=0){
 vector<Knot> row((u+1)*2);
 uint32_t tag=scramble(++objectId);
 struct Strand {V a,b,col;};
 vector<Strand> strands;
 if(coat)strands.reserve(10*u*v);
 for(int j=0;j<=v;j++){
  Knot *r=&row[(j%2)*(u+1)],*last=&row[((j+1)%2)*(u+1)];
  F b=(F)j/v;
  for(int i=0;i<=u;i++){
   F a=(F)i/u;
   V p=point(a,b),q=project(p);
   F cb=min(.9999f,max(.0001f,b));
   V n=unit(cross(point(a+.0003f,cb)-point(a-.0003f,cb),point(a,cb+.0003f)-point(a,cb-.0003f)));
   V c=light(p,n,shade(a,b,n),shine);
   r[i]={p,n,c,q};
   if(!j||!i)continue;
   Knot &k=last[i-1],&l=last[i],&m=r[i-1],&d=r[i];
   if(dot(n,eye-p)<-.055f*len(eye-p))continue;
   tri({k.q,k.c},{l.q,l.c},{m.q,m.c});tri({m.q,m.c},{l.q,l.c},{d.q,d.c});
   if(!coat||!valid(q))continue;
   uint32_t seed=scramble(tag+j*1207u+i*239u);
   int count=1+min(70.f,12500.f*len(cross(m.p-k.p,l.p-k.p)));
   for(int h=0;h<count;h++){
    F x=randf(seed),y=randf(seed);
    V base=k.p+(l.p-k.p)*x+(m.p-k.p)*y+(d.p-l.p-m.p+k.p)*(x*y);
    V dir=n*(randf(seed)*.4f+.58f)+V(randf(seed)*.65f-.325f,-.4f-randf(seed)*.48f,randf(seed)*.65f-.325f);
    V a1=project(base+n*.0008f),a2=project(base+dir*coat);
    strands.push_back({a1,a2,(k.c+(l.c-k.c)*x+(m.c-k.c)*y)*(.60f+randf(seed)*.86f)});
   }
  }
 }
 for(auto &hair:strands)fiber(hair.a,hair.b,hair.col,.89f);
}
template<class C>void globe(V pos,V rad,Axis frame,C shade,F coat=0,F shine=0,int u=38){
 auto point=[&](F a,F b){a*=2*pi;b=(b-.5f)*pi;return pos+frame*(rad*V(sinf(a)*cosf(b),sinf(b),cosf(a)*cosf(b)));};
 form(point,shade,u,max(7,u/2),coat,shine);
}
void ball(V p,V rad,V color,Axis ax={},F coat=0,F shine=0,int u=32){
 globe(p,rad,ax,[=](F,F,V){return color;},coat,shine,u);
}
void oval(V a,V b,F width,V color,F coat=0){
 Axis ax;ax.y=unit(b-a);ax.x=unit(cross(ax.y,fabsf(ax.y.z)>.95f?X:Z));ax.z=cross(ax.x,ax.y);
 ball((a+b)*.5f,V(width,.5f*len(b-a)+width*.55f,width),color,ax,coat,0,22);
}
void curve(V a,V b,V c,V d,F width,V col,bool taper=false,int count=15){
 V old;
 for(int i=0;i<=count;i++){
  F q=(F)i/count,r=1-q;
  V p=a*r*r*r+b*3*r*r*q+c*3*r*q*q+d*q*q*q;
  if(i){
   V v=unit(cross(p-old,p-eye))*width*(taper?1.02f-q:1);
   V u=unit(cross(p-old,p-eye))*width*(taper?1.02f-q+1.f/count:1);
   tri(at(old-u,col),at(old+u,col),at(p-v,col));
   tri(at(p+v,col),at(p-v,col),at(old+u,col));
  }
  old=p;
 }
}
const V night(.011,.005,.014), biscuit(.87,.57,.33), wool(.856,.762,.657),rust(.84,.115,.027);
struct Actor{
 int species;               // grey rabbit, white rabbit, fox
 V pos;F turn=0,lean=0,stretch=1;
 F look=0,nod=0,tilt=0,gaze=0,glance=0,blink=0,angry=0,joy=0,ear=0,bend=0;
 F air=0,phase=0,reach=0;
};
const V soot(.161,.151,.196), foxred(.70,.16,.046);
void face(Actor a,V h,Axis ax,V fur){
 auto w=[&](F x,F y,F z){return h+ax*V(x,y,z);};
 bool fox=a.species==2;
 V cream=a.species?wool:V(.6,.524,.49);
 V liner=fox?V(.17,.038,.004):night;
 auto n=[&](V p){return h+ax*p;};
 // A wide tapered face, chubby jowls and a single muzzle patch
 form([&](F u,F v){
   F alpha=u*2*pi,beta=(v-.5f)*pi;
   F jaw=.421f+.043f*bell((v-.36f)*11);
   return w(jaw*cosf(beta)*sinf(alpha),.373f*sinf(beta),.377f*cosf(beta)*cosf(alpha));
 },[&](F u,F v,V normal){
   F b=(v-.5f)*pi,d=min(u,1-u);
   F chin=s(.449f,.403f,v+.084f*bell((d-.066f)*15)-.038f*bell((d-.226f)*10));
   V col=mix(fur,cream,chin);
   col=mix(col,V(.68,.205,.135),.36f*bell((v-.44f)*14)*bell((d-.15f)*16));
   return col*(.88f+.12f*s(0,.8f,v));
 },68,40,.016f);
 for(F side:{-1.f,1.f}){
  if(fox){
   Axis A=ax*roll(-.4f*side);
   V b=w(side*.247,.176,0);
   form([&](F u,F j){
    F ang=u*2*pi;
    F k=powf(sat(1-j)+.001f,.6f);
    return b+A*V(.18f*sinf(ang)*k,.452f*j,.124f*cosf(ang)*k);
   },[&](F u,F v,V norm){
    F z=min(u,1-u);
    return mix(mix(foxred,V(.25,.063,.05),s(.001,.07,.15-z)*s(.1,.34,v)),V(.07,.018,.009),s(.68,.80,v));
   },36,19,.015);
   for(int j=0;j<3;j++){
    F y=-.036f-j*.041f;
    oval(w(side*.302,y-.065,.066),w(side*(.49-.019*j),y,.046),.064-j*.009,cream,.012);
   }
  }else{
   F fold=sat(a.ear+(side<0?.035f:0));
   F sw=a.bend*(side>0?.68f:1.f)+.015f*sinf(t*5+side);
   F flip=a.species==1&&side<0?1.f:0;
   V b=w(side*.153f,.233f,-.037f);
   Axis A=ax*roll(-side*(.11f+.11f*(side>0)+fold*1.25f))*pitch(-.07f-.14f*fold)*yaw(side*.25f);
   form([&](F u,F v){
    F j=sat(v);
    F k=powf(max(.00001f,sinf(pi*j)),.46f);
    F tip=s(.63f,1,j);
    F radx=.137f*k*(.83f+.21f*j),radz=.068f*k;
    F l=.849f*v, r=fold*.64f+sw*.65f;
    F x=side*(fold*.25f-.082f)*sq(j)+radx*sinf(u*2*pi);
    F q=max(0.f,(v-.66f)/.34f),ang=q*1.97f*flip;
    F y=l*(1-.39f*r*r*sq(j))-flip*.28866f*(q-sinf(ang)/1.97f)-radz*sinf(ang)*cosf(u*2*pi);
    F z=l*(-r*j)+.055f*sq(j)+flip*.14653f*(1-cosf(ang))+radz*cosf(ang)*cosf(u*2*pi);
    return b+A*V(x,y,z);
   },[&](F u,F v,V normal){
     F edge=min(u,1-u);
     F q=s(.17f,.133f,edge+.067f*powf(fabsf(2*v-1),5))*window(.09,.2,.85,.95,v);
     return mix(fur,mix(V(.51,.187,.137),V(.98,.46,.39),v),q);
   },32,30,.010f);
  }
 }
 // Hair tuft
 for(int i=0;i<3;i++){
  V a1=w(.012f*i-.051f,.293,-.006);
  V a2=w(.049f*i-.039f,.438f-.023f*i,-.054f+.009f*i);
  oval(a1,a2,.021f,fur,.005f);
 }
 for(F side:{-1.f,1.f}){
  // The eyebrows lead the gaze, then the lids close.
  Axis ea=ax*yaw(side*.505f)*roll(side*(a.angry*.285f-.025f));
  V e=w(.197*side,.039,.316);
  auto e1=[&](F x,F y,F z){return e+ea*V(x,y,z);};
  F open=(1-a.blink)*(1-.51f*a.joy-.226f*a.angry);
  if(fox&&side>0)open*=1-window(9.489f,9.596f,9.748f,9.916f,t);
  if(open>.22f){
   // One convex cornea with iris, upper-lid shadow and tracking catchlights.
   F sx=.21f*a.gaze-.32f*side;
   F sy=.142f*a.glance;
   globe(e,{.094,.115f*open,.059},ea,[&](F u,F v,V){
      F x=sinf(u*2*pi)*cosf((v-.5f)*pi),y=sinf((v-.5f)*pi);
      F r2=sq((x-sx)*.94f)+sq(y-sy);
      V c=mix(V(.76,.595,.447),V(.44,.26,.178),s(.14f,.84f,y));
      V iris=mix(fox?V(.462,.123,.016):V(.211,.078,.018),V(.016,.002,.002),s(-.68f,.26f,y));
      V pupil=mix(V(.009,.008,.022),iris,s(.301f,.356f,r2));
      c=mix(pupil,c,s(.619f,.712f,r2));
      c=mix(c,V(.022,.006,.003),s(.876f,.964f,x*x+y*y));
      F spark=(1-s(.25f,1.f,sq((x-sx+.254f)/.183f)+sq((y-sy-.297f)/.158f)))+
        .9f*(1-s(.06f,1.f,sq((x-sx-.281f)/.084f)+sq((y-sy+.222f)/.083f)));
      F gleam=bell((y-.156f+.24f*sq(x))/.035f)*bell((x-.11f)/.41f);
      return c+V(5.1,5.0,4.66)*spark+V(.23,.295,.36)*gleam;
   },0,.085f,72);
  }
  if(open<=.22f){
    curve(e1(-.08,0,.024),e1(-.04,.041,.023),e1(.044,.039,.021),e1(.08,.004,.02),.009,night);
  }
  F r=.134+.021*(1-a.angry)+.013*a.glance-.014f*a.joy;
  curve(e1(-side*.059,r-.036*a.angry,-.03),e1(-side*.036,r+.02,-.017),e1(side*.027,r+.032,-.027),e1(side*.081,r+.009,-.036),.014,liner,true);
  // Whisker pads, pink blush, whisker roots
  F z=fox?.403f:.355f;
  ball(w(.073*side,-.083,z),{.126,.089,fox?.134f:.078f},cream,ax,.007,0,28);
  for(int i=0;i<3;i++){
   V p=w(side*(.128f+i*.014f),-.068f-.013f*i,z+(fox?.113f:.062f)-.011*i);
   ball(p,{.004,.004,.004},V(.19,.075,.049),ax,0,0,9);
   curve(p,w(side*.266,-.032f-.019f*i,z+.081f),w(side*.411,-.051f-.036f*i,z+.045f),
     w(side*(.57f-.021f*i),-.069f-.044f*i,z+.03f),.0021f,V(.76,.45,.27),true);
  }
  curve(w(0,-.108,z+.079+(fox?.05:0)),w(side*.037,-.161,z+.083+(fox?.05:0)),
     w(side*.089,-.147,z+.083+(fox?.05:0)),w(side*.139,-.128-.084*a.angry+.064*a.joy,z+.057+(fox?.052:0)),.0055,V(.109,.025,.019),true);
 }
 F nZ=fox?.529f:.428f;
 V nose=fox?V(.042,.012,.012):V(.53,.138,.106);
 ball(w(0,-.037f,nZ),{.059,.033,.031},nose,ax,0,.16,25);
 ball(w(0,-.055f,nZ),{.034,.026,.025},nose,ax,0,.12,21);
 curve(w(0,-.062,nZ),w(0,-.079,nZ+.003),w(0,-.1,nZ+.004),w(0,-.115,nZ+.001),.0045,V(.17,.055,.023));
}
void actor(Actor a){
 V fur=a.species==2?foxred:(a.species?wool:soot);
 V scarf=a.species==2?V(.016,.119,.099):(a.species?rust:V(1,.47,.018));
 bool fox=a.species==2;
 Axis base=yaw(a.turn);
 Axis body=base*roll(a.lean)*pitch(.083f-.22f*a.air);
 V hip=a.pos+base*V(0,.348f,-.032f);
 auto b=[&](F x,F y,F z){return hip+body*V(x,y*a.stretch,z);};
 Axis head=body*yaw(a.look)*pitch(a.nod)*roll(a.tilt);
 V neck=b(0,.386,.05),h=b(0,.629,.085);
 for(F side:{-1.f,1.f}){
  Axis ankle=base*pitch(a.air*(.64f+.14f*side))*yaw(side*.21f);
  V foot=a.pos+base*V(.171*side,.087f-.041*a.air,.063f-.148f*a.air);
  if(fox&&t>5.6f&&t<7.25f){
   F stride=side>0?s(5.96f,6.31f,t):s(6.24f,6.564f,t);
   foot+=V(.577f*(stride-s(5.985f,6.55f,t)),.104f*sinf(pi*stride),0);
  }
  ball(foot,{.129,.083,.22},fur,ankle,.013f);
  ball(foot+ankle*V(0,.001,.127),{.119,.078,.11},a.species==2?night:mix(fur,wool,.32f),ankle,.008);
  for(int i:{-1,1})curve(foot+ankle*V(i*.04,.072,.166),foot+ankle*V(i*.04,.074,.194),
    foot+ankle*V(i*.04,.061,.225),foot+ankle*V(i*.04,.013,.232),.004,fur*.49f);
  oval(foot+base*V(0,.07,-.094),hip+base*V(side*.205,.069,.032),.149f,fur,.009);
 }
 if(fox){
  // A curled brush with a pale moving tip, skinned to the hip.
  form([&](F u,F j){
    F v=sat(j);
    V origin=b(-.09f-.144f*v,-.146f*(1-sinf(pi*v))+.215f*v,-.14f-.77f*v);
    F w=.163f*powf(max(.0001f,sinf(v*pi)),.68f);
    return origin+body*V(w*sinf(2*pi*u)-.044f*v*sinf(t*3),w*cosf(2*pi*u)+.085f*v*sinf(t*4),0);
  },[&](F u,F j,V){return mix(foxred,wool,s(.671f,.713f,j+.027f*sinf(u*5*pi)));},30,32,.018f);
 }
 if(!fox)ball(b(.028,.005,-.295),{.126,.13,.138},wool,body,.019f);
 globe(b(0,.084,0),{.285,.367f*a.stretch,.256},body,[&](F u,F j,V){
  V belly=fox?V(.032,.088,.064):mix(fur,wool,.73f);
  return mix(fox?V(.024,.045,.053):fur,belly,window(.065,.14,.79,.91,j)*s(.218,.147,min(u,1-u)));},.014);
 for(F side:{-1.f,1.f}){
  F reach=side>0?a.reach:0;
  V arm=b(side*.22,.284,.05),p=b(side*(.17f+.21f*a.air),.036f+.29f*a.air+.016f*sinf(t*4+side)+.1f*reach,.29f+.18f*reach);
  if(fox&&t>5.6f&&t<7.25f){
    // The fox steps with the box. The paw stays on the leading edge until release.
    V target=V(-2.16f+.577f*s(5.985f,6.55f,t)-.469f,.686f,-1.61f-.21f*side);
    p=mix(p,target,s(6.958f,6.64f,t));
  }
  if(fox&&t>=8.75f)p=b(.195f*side+.157f,.103f-.046f*bell((t-9.205f)*18),.433f);
  oval(arm,p,.087f,fox?V(.059,.02,.015):fur,.012);
  ball(p,{.09,.096,.081},fox?night:mix(fur,wool,.22),body,.008);
 }
 // Ribbed double-knit scarf and fluttering ends
 for(int i=0;i<2;i++){
  Axis band=body*roll(i?.125:-.105);
  V ctr=neck+body*V(0,i?.018f:-.052f,0);
  form([&](F u,F j){
   F w=u*pi*2,v=j*pi*2;
   F r=.241f+.058f*cosf(v)+.0034f*sinf(w*43.f+2.f*v);
   return ctr+band*V(r*sinf(w),.063f*sinf(v),r*cosf(w));
  },[&](F u,F j,V){return scarf*(.83f+.14f*sinf(u*pi*86+j*pi*4));},128,12,.004);
 }
 V knot=neck+body*V(-.192,-.039,.152);
 ball(knot,{.095,.081,.083},scarf,body,.006);
 for(int j=0;j<2;j++){
  Axis A=body*roll(-.27-j*.66)*pitch(.194+.12*sinf(7*t+j)-.76*a.air);
  V tail=knot+A*V(-.01f,-.14f-j*.057f,.036);
  ball(tail,{.07,.19f+.048f*j,.038f},scarf,A,.005);
 }
 face(a,h,head,fur);
}
struct Contact{V origin;F size,height;};
vector<Contact> contacts;
F contactAO(V p){
 F ao=1;
 for(auto &item:contacts){
  V d=p-item.origin;
  ao*=1-item.height*expf(-(sq(d.x)+.84f*sq(d.z))/sq(item.size));
 }
 return ao;
}
void board(V p,V rad,Axis ax={},F value=1.f){
 V projected=project(p);
 if(projected.z<.02)return;
 uint32_t seed=scramble(++objectId);
 for(int j=0;j<3;j++)for(int q:{-1,1}){
  Axis a=ax;V size=rad;
  for(int k=0;k<j;k++){a={a.y,a.z,a.x}; size=V(size.y,size.z,size.x);}
  if(dot(eye-p,a.z)*q<size.z)continue;
  F vsize=size.x*fl/max(projected.z,.25f);
  F hsize=size.y*fl/max(projected.z,.25f);
  int m=min(84.f,max(5.f,vsize*.33f)),n=min(50.f,max(5.f,hsize*.64f));
  F b=randf(seed)*17;
  vector<Vertex> prev((m+1)*2);
  for(int y=0;y<=n;y++){
   Vertex *r=&prev[(y%2)*(m+1)],*last=&prev[((y+1)%2)*(m+1)];
   F v=(F)y/n;
   for(int x=0;x<=m;x++){
    F u=(F)x/m;
    V pt=p+a*(size*V(2*u-1,2*v-1,q));
    F X=u*size.x*2+b,Y=v*size.y*2+b;
    if(j==1)swap(X,Y);
    F k=noise(X*4,Y*20);
    F grain=(.7f+.3f*k+.16f*sinf(Y*176+5*k)+.09f*randf(seed));
    if(!x||x==m||!y||y==n)grain*=1.4f;
    V col=light(pt,a.z*q,V(.415,.176,.054)*grain*value);
    if(a.z.y*q>.8f)col=col*contactAO(pt);
    r[x]=at(pt,col);
    if(x&&y){tri(last[x-1],last[x],r[x]);tri(last[x-1],r[x-1],r[x]);}
   }
  }
 }
}
void crate(V p,F tall=.64f,F tilt=0){
 Axis a=roll(tilt);
 auto w=[&](F x,F y,F z){return p+a*V(x,y,z);};
 F depth=.388f,l=.482f,dy=(tall-.044f)/4;
 for(int j=0;j<4;j++){
  board(w(0,dy*(j+.5f)+.023f,0),{l,dy*.48f,depth},a,1-.11f*(j%2));
 }
 for(int side:{-1,1}){
  board(w(0,side<0?.032f:tall-.032f,0),{l+.022f,.031f,depth+.047f},a,1.1);
  for(int f:{-1,1}){
   board(w(side*(l-.048f),tall*.5f,f*(depth+.018f)),{.057f,.5f*tall-.048f,.019f},a,.82f);
   for(int k=0;k<2;k++){
    ball(w(side*(l-.05f),k?tall-.095f:.095f,f*(depth+.041f)),{.02,.02,.008},V(.064,.032,.022),a,0,.72,12);
   }
  }
 }
 for(int f:{-1,1}){
  F dx=l-.106f,dy=tall*.5f-.101f;
  board(w(0,tall*.5f,f*(depth+.026f)),{sqrtf(dx*dx+dy*dy),.057f,.019f},a*roll(atan2f(dy,dx)),1);
 }
}
void horizon(){
 // Dusk layered over a pine valley. Rays are computed from the live camera.
 for(int x=0;x<W;x++){
   V d=fw+rightv*((x-W*.5f)/fl);
   F az=atan2f(d.x,d.z)+pi;
   F hill[3];
   for(int j=0;j<3;j++){
     F ang=(az+j*.9f);
     hill[j]=.155f-j*.065f+.10f*sinf(ang*6)+.04f*sinf(ang*19)+.017f*noise(ang*40,22)+
       (.002f+.008f*j)*(noise(ang*300,12)+1.f-2.f*fabsf(fmodf(ang*45,1)-.5f));
   }
   for(int y=0;y<H;y++){
    V ray=d-up*((y-H*.5f)/fl);
    F y1=ray.y;
    V col=mix(V(.92,.287,.14),V(.127,.14,.215),s(-.055,.15,y1));
    col=mix(col,V(.009,.058,.115),s(.13,.37,y1));
    col+=V(.364,.158,.084)*noise(az*9,y1*24+.08f*t)*bell((y1-.06f)*8);
    for(int j=0;j<3;j++)if(y1<hill[j])col=V(.094,.126,.203)*(.155f+.845f*sq(1-j*.5f));
    if(y1<0){
      F l=-eye.y/y1;
      V pos=eye+ray*l;
      F k=noise(pos.x*2,pos.z*2);
      F ao=l<13?contactAO(pos):1.f;
      ao*=1-.78f*bell(pos.x*1.7f)*bell(pos.z*2);
      col=mix(col,V(.083,.099,.031)*ao*(k+.37f),s(18,4,l));
      if(l<18)buf[y*W+x].d=l;
    }
    buf[y*W+x].c=col;
   }
 }
}
void grass(){
 uint32_t seed=9173;
 for(int i=0;i<23500;i++){
  F x=randf(seed)*11-5.5f,z=randf(seed)*12-6;
  F k=.36f+randf(seed);
  V p(x,0,z);
  V proj=project(p);
  if(proj.z<=.25f||proj.x<-120||proj.x>W+120||proj.y<-100||proj.y>H+210)continue;
  F h=.2f*(.38f+noise(x,z))*(1-.74f*window(-2.6f,-1.9f,1,1.4,z)*window(-2.6,-1.8,1.2,1.7,x));
  for(int j=0;j<4;j++){
    F r=rh(i,j),height=h*(.2+r);
    V side=V(.006f,0,.003f);
    V tip=V((.58f*sinf(2*t+2*x+3*z)+r*2.f-1)*height,height,0);
    V col=mix(V(.092,.114,.038),V(.41,.285,.062),r*r)*k;
    V start=p+V(.017f*j,0,.01*j);
    V mid=start+mix(tip, V(0,tip.y,0),.54f)*.66f;
    tri(at(start+side,col*.08f),at(start-side,col*.08f),at(mid+side*.6f,col*.54f));
    tri(at(start-side,col*.08f),at(mid-side*.6f,col*.54f),at(mid+side*.6f,col*.54f));
    tri(at(mid-side*.6f,col*.54f),at(mid+side*.6f,col*.54f),at(start+tip,col));
    if(j==0&&height>.096f&&r>.87f&&proj.z>.6f){
     V head=start+tip*.95f;
     V petal=mix(V(.816f,.417f,.068f),V(.94,.683,.462),s(.92,.99,r));
     for(int leaf=0;leaf<6;leaf++){
      F angle=pi*leaf/3.f;
      V d=V(cosf(angle),sinf(angle)*.54f,sinf(angle))*.023f;
      V q=V(-d.z,d.x*.54f,d.x)*.52f;
      tri(at(head-q,petal*.51f),at(head+q,petal*.51f),at(head+d,petal));
     }
    }
  }
 }
}
struct Bulb{V center;F radius;V tint;};
vector<Bulb> lamps;
void wire(V a,V b,F dip,int num){
 auto loc=[&](F q){return mix(a,b,q)-Y*(dip*(1-sq(2*q-1)));};
 curve(a,mix(a,b,.3333f)-Y*(dip*1.33333f),mix(a,b,.6667f)-Y*(dip*1.3333f),b,.011f,night,false,40);
 for(int j=0;j<num;j++){
  V p=loc((j+.5f)/num)-Y*.079f;
  if(!valid(project(p)))continue;
  lamps.push_back({p,.044f,V(8.8f,3.88f,.65f)});
  oval(p+Y*.038f,p+Y*.073f,.022f,night);
 }
}
void strandLights(){
 wire(V(-5,3.48,-5),V(5,3.48,-5),1.22,22);
 wire(V(-5,3.48,-5),V(-5,3.48,4),1.25,20);
 wire(V(5,3.48,-5),V(5,3.48,4),1.25,20);
 wire(V(-5,3.48,5.25),V(5,3.48,5.25),.86,21);
 wire(V(-5,2.8,-4),V(5,2.73,-6),1.38,17);
 for(int i=0;i<207;i++){
  F x=rh(i,0)*11-5.5f;
  F z=rh(i,2)*10-5;
  V p(x+.06f*sinf(2*t+z),.17f+rh(i,1)*2.77f+.116f*sinf(t+x+z),z);
  lamps.push_back({p,.009f,V(4,2.04,.34)*(.44f+.4f*sinf(t*3+i))});
 }
}
// A moving image projected onto the theater canvas. The sail reflects on water.
inline V seascape(F x,F y){
 F sailX=.026f*sinf(1.3f*(t-2))-.038f;
 F line=.51f;
 F off=y-line;
 V color;
 F n=noise(4*x+t*.11f,8*y);
 if(off>=0){
  color=mix(V(2.26,2.14,1.51),V(.16,.72,2.04),s(0,.53f,off));
  F cloud=n*.67f+.33f*noise(12*x+t*.138f,24*y);
  color=mix(color,V(2.9,2.82,2.65),s(.55f,.72f,cloud));
  color+=V(1.5,.98,.49)*bell((x+.205f)*6)*bell((y-.52f)*9);
  if(y<line+.02f+.04f*noise(x*25,0)+.055f*sinf(x*13))color=V(.52,.76,.88);
  if(y<line+.013f+.009f*noise(x*48,0))color=V(.154,.372,.43);
 }else{
  F h=-off;
  F shimmer=noise(x*23+.7f*t,y*124+t*4);
  F glitter=noise(x*49+t*1.4f,y*235+2*t);
  color=mix(V(.083,.48,.89),V(.025,.266,.62),s(0,.33,h));
  color+=V(.11,.34,.42)*(shimmer*.6f+glitter*.46f);
  color+=V(1.32,1.17,.85)*bell((x+.21f)*7)*sq(glitter+shimmer)*.31f;
  color+=V(1.4,1.33,1.06)*s(.82,.94,glitter)*(.37f+shimmer);
  if(shimmer>.43&&fabsf(x-sailX+.022f*shimmer)<.097f*s(.2f,0,h))color+=V(.91,.73,.44)*s(.21f,0,h);
 }
 F a=(x-sailX)*.808f;
 F b=off+.033f+.008f*sinf(3*t)+.074f*a*sinf(t*1.78f);
 if(b>=0&&b<.036f&&a>-.11f-.48f*b&&a<.085f+.82f*b)color=b>.025?V(1.6,1.23,.85):V(.19,.049,.016);
 if(b>=.017&&b<.355&&fabsf(a)<.0028f)color=V(.18,.084,.043);
 if(b>.054&&b<.35&&a>-.115f*(1-(b-.054f)/.296f)&&a<-.004)
   color=mix(V(1.67,.97,.48),V(4.7,3.94,2.59),sat(1+a*8));
 if(b>.066&&b<.287&&a>.005&&a<.102f*(1-(b-.066f)/.221f))
   color=V(3.97,3.26,2.57);
 if(b>.325&&b<.354&&a>0&&a<(b-.325f)*1.98f)color=V(1.4,.066,.025);
 return color;
}
void screen(){
 F w=2.74,y0=.67,h=3.02f,mx=.166;
 F z=4.51f;
 if(eye.z>=z)return;
 for(int j=0;j<H;j++){
  V v=fw-up*((j-H*.5f)/fl);
  for(int i=0;i<W;i++){
   V ray=v+rightv*((i-W*.5f)/fl);
   if(ray.z<=.01)continue;
   F d=(z-eye.z)/ray.z;
   V p=eye+ray*d;
   F x=(p.x-mx)/w;
   F y=(p.y-y0+.092f*(1-x*x))/h;
   if(fabsf(x)>1||y<0||y>1)continue;
   Pix &px=buf[j*W+i];
   if(px.d<d)continue;
   V col=seascape(x,y);
   col=col*(.9f-.22f*x*x-.14f*sq(2*y-1)+.08f*sinf(41*t));
   if(fabsf(x)>.993||min(y,1-y)<.011)col=V(.019,.008,.004);
   px={col,d};
  }
 }
 for(int side:{-1,1})board({mx+w*side,h*.615f,z},{.036,h*.661f,.036},{},.32f);
}
struct Layer{
 int w,h;
 vector<V> c;
 void init(int a,int b){w=a;h=b;c.resize(w*h);}
 void reduce(Layer &a){
  init(a.w/2,a.h/2);
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   int idx=(2*j)*a.w+i*2;
   c[j*w+i]=(a.c[idx]+a.c[idx+1]+a.c[idx+a.w]+a.c[idx+a.w+1])*.25f;
  }
 }
 inline V sample(F x,F y)const{
  int i=max(0,min(w-2,(int)x)),j=max(0,min(h-2,(int)y));
  F a=sat(x-i),b=sat(y-j);int k=j*w+i;
  return mix(mix(c[k],c[k+1],a),mix(c[k+w],c[k+w+1],a),b);
 }
};
F blur(F d){return fabsf(1.f/focus-1.f/max(.065f,d))*aperture;}
inline F film(F x){
 x=max(.00002f,x);
 return sqrtf((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f));
}
void composite(vector<uint8_t> &bytes){
 // Occlusion pass. Pairs of opposite depth samples distinguish a corner from a slope.
 constexpr int N=10;
 int dx[N],dy[N];
 for(int i=0;i<N;i++){
  F ll=(.002f+sq((i+1.f)/N)*.022f)*W;
  dx[i]=int(ll*cosf(i*1.947f));dy[i]=int(ll*sinf(i*1.947f));
 }
 Layer chain[6];chain[0].init(W,H);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int k=j*W+i;Pix px=buf[k];
  F ao=0;
  if(px.d<8&&i>W*.026&&j>W*.026&&i<W*.974&&j<H-W*.026){
   for(int a=0;a<N;a++){
    int off=dy[a]*W+dx[a];
    F da=px.d-buf[k+off].d,db=px.d-buf[k-off].d;
    F ll=(.002f+sq((a+1.f)/N)*.022f)*px.d*W/fl;
    F diff=sat(((da+db)/ll-.08f)*.82f);
    ao+=diff*s(.26f,.041f,max(fabsf(da),fabsf(db)));
   }
  }
  chain[0].c[k]=px.c*(1-.61f*ao/N);
 }
 for(int i=1;i<6;i++)chain[i].reduce(chain[i-1]);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int k=j*W+i;Pix &px=buf[k];
  F size=blur(px.d);
  V col=chain[0].c[k];
  if(size>.59f){
    F m=min(4.95f,max(0.f,log2f(1.f+size)-.69f));
    int z=(int)m;
    F x=(i+.5f)/(1<<z),y=(j+.5f)/(1<<z);
    V c1=chain[z].sample(x-.5f,y-.5f),c2=chain[z+1].sample(.5f*x-.5f,.5f*y-.5f);
    col=mix(c1,c2,m-z);
  }
  V soft=chain[5].sample((i+.5f)/32-.5f,(j+.5f)/32-.5f);
  px.c=col+soft*.046f;
 }
 for(auto lamp:lamps){
  V p=project(lamp.center);
  if(p.z<.34)continue;
  F rad=fl*lamp.radius/p.z;
  F r=max(.9f,rad+blur(p.z)*.98f);
  F bri=min(1.f,rad*rad/(r*r));
  V core=lamp.tint*min(1.f,(bri+.1f));
  F limit=r*7;
  for(int j=max(0,(int)(p.y-limit));j<=min(H-1,(int)(p.y+limit));j++)
   for(int i=max(0,(int)(p.x-limit));i<=min(W-1,(int)(p.x+limit));i++){
    Pix &px=buf[j*W+i];
    if(px.d<p.z-.04f)continue;
    F q=(sq(i-p.x)+sq(j-p.y))/(r*r);
    px.c+=core*(s(1.21f,.8f,q)*(.8f+.24f*q)+.24f*expf(-q*.46f)+.039f*expf(-q*.066f));
   }
 }
 bytes.resize(W*H*3);
 uint32_t randomSeed=scramble(t*24);
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  int k=j*W+i;
  F x=(i-W*.5f)/W,y=(j-H*.5f)/H;
  F v=max(.3f,1-1.338f*(x*x+y*y));
  V c=buf[k].c*v*.794f;
  F grain=(randf(randomSeed)-.5f)*.013f;
  c=V(film(c.x),film(c.y),film(c.z));
  c=c*V(1.01,1,.988)+V(.002,.009,.016);
  bytes[k*3]=uint8_t(sat(c.x+grain)*255.99f);
  bytes[k*3+1]=uint8_t(sat(c.y+grain)*255.99f);
  bytes[k*3+2]=uint8_t(sat(c.z+grain)*255.99f);
 }

}
F blink(F tm){return window(tm-.078f,tm-.005f,tm+.022f,tm+.108f,t);}
F ringing(F d){return d>0?sinf(d*25)*expf(-7*d):0;}
void coin(V c,Axis a,F scale=1){
 F r=.108f*scale;
 V gold(1.75,.783,.049),edge(.74,.247,.019);
 ball(c,{r,r,.028f*scale},gold,a,0,1.4f,40);
 for(int side:{-1,1}){
  V pos=c+a.z*(side*.017f*scale);
  ball(pos,{r*.83f,r*.83f,r*.142f},edge,a,0,.57f,32);
  V center=c+a.z*(side*.033f*scale);
  ball(center,{.031f*scale,.048f*scale,.006f*scale},gold,a*roll(.45f),0,.76f,24);
  ball(center+a*V(-.017f*scale,.032f*scale,.003f*scale),{.043f*scale,.012f*scale,.009f*scale},gold,a*roll(.45f),0,.86f,24);
 }
}
void purse(Actor a){
 Axis ax=yaw(a.turn);
 F mass=bell((t-9.205f)*18);
 V o=a.pos+ax*V(.162f,.423f-.05f*mass,.479f);
 V leather(.29,.082,.032);
 ball(o,{.215,.213,.184},leather,ax,.004,.34f,44);
 // Rolled leather collar around the opening.
 for(int row=0;row<2;row++){
  form([&](F b,F j){
   F u=b*2*pi,v=j*2*pi;
   F radius=.171f+.019f*cosf(v);
   return o+ax*V(sinf(u)*radius,.129f+row*.032f+.022f*sinf(v),cosf(u)*radius*.84f);
  },[&](F,F,V){return row?V(.68,.214,.053):V(.134,.021,.014);},40,12,.001,.24);
 }
 for(int side:{-1,1}){
  coin(o+ax*V(side*.077f,.185f,.019f),ax*roll(.4f*side)*pitch(.92f),.69f);
 }
 coin(o+ax*V(0,-.006,.19f),ax,.659f);
 F u=sat((t-8.738f)/.438f);
 F bounce=.08f*bell((t-9.275f)*29);
 V dest=o+ax*V(.009,.184,-.015);
 V flight=dest+X*(.864f*(1-u))+Y*(.372f*(1-u)+.184f*4*u*(1-u)+bounce)+Z*(.09f*4*u*(1-u));
 coin(flight,ax*roll(u*6.283f)*yaw(u*12.566f)*pitch(.17f+.863f*s(9.16,9.38,t)),1.14f);
}
void perform(){
 Actor g{0,{-.645f,0,-1.63f}};
 Actor w{1,{.854f,0,.016f}};
 Actor f{2,{-2.34f,0,-1.86f}};
 F phase=sat((t-2.f)/.54f),flight=smooth(phase),arc=4*phase*(1-phase);
 F grayPhase=sat((t-7.54f)/.5f),jump=smooth(grayPhase),lift=4*grayPhase*(1-grayPhase);
 F b1=window(1.58f,1.92f,1.985f,2.15f,t),b2=window(2.44f,2.54f,2.56f,2.82f,t),b3=ringing(t-2.54f);
 F b4=window(7.25f,7.455f,7.54f,7.7f,t),b5=window(7.95f,8.04f,8.08f,8.31f,t);
 w.pos.x=.883f*(1-flight);
 w.pos.y=.64f*phase+.716f*arc;
 w.turn=-.24f-.32f*window(1.8f,2.25f,2.36f,2.8f,t);
 w.stretch=1-.28f*b1+.13f*arc-.28f*b2+.11f*b3+.02f*sinf(t*5);
 w.look=-.36f*b1+.12f*arc+.15f*sinf(t*1.2f);
 w.nod=.27f*b1-.13f*arc+.26f*b2-.21f*s(2.57,2.9,t);
 w.ear=.42f+.51f*window(1.53f,1.93f,2.51f,2.83f,t)-.35f*s(2.53f,2.82f,t)+.42f*ringing(t-2.86f);
 w.bend=arc+.33f*b2-.24f*ringing(t-2.75f);
 w.air=arc;w.tilt=.08f*sinf(t*4);
 w.joy=.7f*s(2.65f,3.18f,t);
 w.blink=blink(1.94)+blink(2.57)+blink(3.86)+blink(5.29)+blink(8.1);
 F left=window(3.71f,4.235f,4.47f,4.95f,t),rr=window(4.54f,4.98f,5.1f,5.48f,t);
 F shock=window(2.48f,2.83f,3.18f,3.8f,t);
 F disappointed=window(5.19f,5.57f,6.44f,6.86f,t);
 F boxLook=window(5.51f,5.835f,6.74f,7.48f,t);
 g.pos.x-=jump*.938f;
 g.pos.y=.64f*grayPhase+.664f*lift;
 g.turn=.25f-.68f*window(5.52f,6.39f,7.52f,8.22f,t);
 g.stretch=1+.026f*sinf(t*4.41f)+.098f*shock-.135f*disappointed-.31f*b4-.265f*b5+.115f*lift+.067f*ringing(t-8.04f);
 g.lean=.433f*left-.464f*rr-.076f*shock+.025f*sinf(t*4.2)+.18f*boxLook;
 g.lean+=.214f*window(1.29f,1.33f,3.69f,3.94f,t);
 g.look=.102f*sinf(t*2.95f)+.207f*left-.096f*rr-.482f*boxLook;
 g.nod=-.086f-.15f*shock+.22f*disappointed+.305f*boxLook+.28f*b4-.17f*lift+.14f*b5;
 g.tilt=.093f*window(1.29f,1.33f,3.69f,3.94f,t)+.123f*left-.24f*rr+.117f*sinf(t*3.2f);
 g.gaze=.62f*sinf(t*2.95f)+.52f*left-.39f*rr-.84f*boxLook;
 g.glance=.56f-.8f*boxLook;
 g.nod-=.251f*window(6.784f,7.068f,7.25f,7.39f,t);
 g.ear=.16f-.056f*window(1.29f,1.33f,3.69f,3.94f,t)+.048f*sinf(4.1*t+.2f)-.136f*shock+.666f*disappointed+.65f*window(7.34f,7.55f,8.07f,8.29f,t)+.24f*ringing(t-8.25f);
 g.bend=.148f*left-.19f*rr+.14f*sinf(t*4)+.38f*lift;
 g.air=lift;
 g.angry=window(2.89f,3.72f,5.17f,5.54f,t);
 g.joy=.48f*s(2.46f,1.2f,t)+.62f*s(8.16f,8.36f,t);
 g.blink=blink(.32f)+blink(1.245f)+blink(2.53f)+blink(3.72f)+blink(4.54f)+blink(5.49f)+blink(6.56f)+blink(7.54f)+blink(8.055f);
 F push=window(5.78f,6.19f,6.48f,6.98f,t);
 f.pos.x+=.214f*push;f.turn=1.15f;
 if(t<8.75f){f.pos=V(-3.008f+.577f*s(5.985f,6.55f,t),0,-1.649f);f.turn=1.308f;}
 if(t>=8.75f){f.turn=.735f;f.look=-.083f;}
 if(t>=7.25f&&t<8.75f){f.pos=V(-2.575f,0,-1.91f);f.turn=1.024f;}
 f.reach=push;
 f.lean=-.09f*push;
 f.nod=.224f*push+.25f*window(8.93,9.135,9.24,9.55,t)-.147f*s(9.3,9.6,t)-.032f*window(8.7f,8.81f,8.86f,9.13f,t);
 f.blink=blink(6.44f)+blink(9.29f);
 f.look=t<7.25f?-.48f+.143f*push:.24f*s(9.20f,8.75f,t)-.40f*s(9.24f,9.57f,t);
 f.joy=.32f+.42f*s(9.32f,9.71f,t);
 f.tilt=.136f*s(9.3f,9.75f,t);
 if(t>=7.25f&&t<8.75f){f.nod=-.555f*lift-.39f*jump;f.look=-.12f;f.joy=.78f;}
 f.gaze=t<7.25f?-.37f:.59f*s(9.25f,8.75f,t)-.45f;
 F slide=s(5.985f,6.55f,t);
 V box2(-2.16f+.577f*slide,.023f*ringing(t-6.56f),-1.54f);
 if(t<1.333f){
   camera({.316f-.264f*t,1.377f-.11f*t,.39f-.18f*t},{-.618f,.98f+.054f*t,-1.595f},50-2*t,1.825f-.217f*t,25);
 }else if(t<4){
   F k=(t-1.333f)/2.667f;
   camera({.124f-.16f*k,1.29f+.06f*k,-3.58f-.26f*k},{.148f,1.37f+.176f*k+.12f*arc+.035f*b3,0},59.f,7.36f-3.64f*s(1.91,2.53,t),25);
 }else if(t<5.833f){
   F k=(t-4.f)/1.83f;
   camera({.114f+.4f*k,1.16f,.67f},{-.626f-.107f*left+.097f*rr,1.006f,-1.574f},53.f,2.01f+.19f*k,36);
 }else if(t<7.25f){
   F k=(t-5.833f)/1.417f;
   camera({-1.78f+.326f*k,.986f+.14f*k,2.13f},{-1.794f+.222f*k,.811f,-1.645f},54,3.536f,28);
 }else if(t<8.75f){
   F k=(t-7.25f)/1.5f;
   camera({-4.72f-.34f*k,1.02f+.34f*k,1.64f},{-.59f,1.218f+.095f*k+.175f*lift,-.922f},61,4.97f,35);
 }else{
   F k=(t-8.75f)/1.25f;
   camera({-1.846f-.17f*k,1.17f+.086f*k,.34f},{-1.865f-.31f*k,.711f+.094f*k,-1.647f},51.f-5.f*k,1.882f-.016f*k,23);
 }
 contacts.clear();
 for(auto &a:{g,w,f}){
   F gain=1.f-.7f*a.air;
   contacts.push_back({a.pos,.416f,.67f*gain});
   for(int side:{-1,1})contacts.push_back({a.pos+yaw(a.turn)*V(.17f*side,0,.064f),.15f,.89f*gain});
 }
 horizon();
 screen();
 strandLights();
 grass();
 if((t>=1.333f&&t<4)||(t>=7.25f&&t<8.75f)){
  crate({},.64,.016f*b3);objectId=3100;actor(w);
 }
 if(t>=5.833f){
  if(t<8.75)crate(box2,.64f,.024f*ringing(t-6.56f)+.017f*ringing(t-8.04f));
  objectId=9300;actor(f);if(t>=8.75f)purse(f);
 }
 if(t<8.75f){objectId=5200;actor(g);}
}
#if defined(_WIN32)
#include <fcntl.h>
#include <io.h>
#endif
int main(int argc,char **argv){
 if(argc!=6){fprintf(stderr,"usage: theater WIDTH START END STEP SAMPLES\n");return 2;}
 W=atoi(argv[1]);H=W*9/16;
 int step=atoi(argv[4]),n=atoi(argv[5]);
 if(W<320||W>3840||W%32||step<1||n<1||n>8)return 3;
#if defined(_WIN32)
 _setmode(_fileno(stdout),_O_BINARY);
#endif
 vector<uint8_t> rgb;
 vector<uint16_t> sum(W*H*3);
 for(int j=atoi(argv[2]);j<atoi(argv[3]);j+=step){
  fill(sum.begin(),sum.end(),0);
  for(int k=0;k<n;k++){
   // Forward shutter samples keep camera cuts exact at integer frames.
   objectId=30000;t=(j+.48f*(k+.5f)/n)/24.f;lamps.clear();buf.assign(W*H,Pix{});
   perform();composite(rgb);
   for(size_t m=0;m<rgb.size();m++)sum[m]+=rgb[m];
  }
  for(size_t m=0;m<rgb.size();m++)rgb[m]=(sum[m]+n/2)/n;
  if(fwrite(rgb.data(),1,rgb.size(),stdout)!=rgb.size())return 4;
 }
 return fflush(stdout)==0?0:5;
}
