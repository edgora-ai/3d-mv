#include <metal_stdlib>
using namespace metal;
#include "captions.h"
typedef float2 V;
typedef float3 C;
typedef array<texture2d<float>,11> Maps;
constant float PI=3.14159265;
constant float there=90.852173913, back=113.704347826;
constant C ice=C(.42,.73,1.13), gold=C(1.1,.55,.22), white=C(1,.951,.84);
constexpr sampler wrap(coord::normalized, address::repeat, filter::linear, mip_filter::linear);
constexpr sampler clampS(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);

float m(float a,float b,float x){float u=saturate((x-a)/(b-a));return u*u*(3.-2.*u);}
float bell(float x){return exp(-x*x);}
float gate(float a,float b,float fade,float x){return m(a,a+fade,x)*m(b,b-fade,x);}
V rot(V p,float a){float s=sin(a),c=cos(a);return V(c*p.x-s*p.y,s*p.x+c*p.y);}
float hash(V p){C q=fract(p.xyx*C(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
V pairHash(V p){C q=fract(p.xyx*C(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float n2(texture2d<float> N,V p){V u=fract(p);return N.sample(wrap,(floor(p)+.5+u*u*(3.-2.*u))/512.,level(0)).r;}
float n3(texture2d<float> N,C p){C i=floor(p); C u=fract(p);u=u*u*(3.-2.*u);V z=N.sample(wrap,(i.xy+V(37,17)*i.z+u.xy+.5)/512.,level(0)).rg;return mix(z.x,z.y,u.z);}
float fb(texture2d<float> N,V p,int oct=6){float f=0.,a=.51;for(int i=0;i<oct;i++){f+=a*n2(N,p);p=V(p.x*1.634-p.y*1.23,p.x*1.23+p.y*1.634)+V(7.71,3.97);a*=.51;}return f;}
float gas(texture2d<float> N,C p,int oct=6){float f=0.,a=.51;for(int i=0;i<oct;i++){f+=a*n3(N,p);p=p.zxy*2.06+C(9.4,7.17,3.71);a*=.51;}return f;}
C flare(V p,C color,float power){float d=length(p);return color*power*(.0087/(d+.003)+exp(-d*14.)*.27+exp(-d*4.)*.054+exp(-abs(p.y)*510.-abs(p.x)*5.4)*.51+exp(-abs(p.x)*752.-abs(p.y)*49.)*.19);}
C stars(V p,float size,float intensity,float glow){
    V q=p*size; V id=floor(q);V seed=pairHash(id); V offset=(fract(q)-.5-(seed-.5)*.82)/size;
    float d=length(offset);float z=hash(id+34.7);float mag=pow(z,8.);
    float rad=.00029+.00063*mag+.00014*seed.x;
    float val=bell(d/rad)+.055*glow*exp(-d*318.);
    return mix(C(.57,.75,1.),C(1.1,.82,.59),seed.y)*val*intensity*(.03+mag);
}
C milky(Maps tx,V p,float t){
    V a=rot(p,-.46)*V(.185,.33)+V(.51+t*.0007,.5);
    C sky=tx[3].sample(wrap,a,level(.03)).rgb;
    return pow(max(sky,C(0.)),C(.78))*1.33+stars(p+V(t*.002,0),51,1.0,1.)+stars(p+V(t*.002,0),118,.44,.5);
}
C space(Maps tx,V p,float t){
    return C(.006,.011,.023)+milky(tx,p,t)*.51+stars(p+V(.12,t*.0031),36,1.27,1.25);
}
C flecks(V p,float t,float speed,float seed,C hue,float scale,float stretch){
    C result=0.;
    for(int j=0;j<5;j++){
        float k=float(j)+1.;V q=rot(p,stretch)*V(1.,1./(1.+.45*k))*scale*(1.+.8*k)+V(seed*k,t*speed*(.7+k*.135));
        V id=floor(q);V r=pairHash(id);float d=length(fract(q)-.11-r*.78);
        float alpha=bell(d/(.013+.019*hash(id+34.7)))*(.3+sin(r.x*15.+t)*.24)*m(.21,.97,hash(id+49.42));
        result+=hue*alpha;
    }return result;
}
C ridge(Maps tx,C bg,V p,float h,float sky,float scale,C color){
    float terrain=fb(tx[10],V(p.x*scale,sky),9);
    float ht=h-.285*(terrain-.47)-.033*n2(tx[10],V(p.x*scale*8.,sky+2.));
    float cliff=fb(tx[10],V(p.x*scale*13.+p.y*51.,sky+p.y*20.),6);
    float rough=fb(tx[10],V(p.x*19.-p.y*19.,p.y*35.+sky),5);
    float fog=m(ht,ht+.126,p.y);C snow=color*1.34*m(.32,.88,cliff+rough*.45-.2)*m(.034+.08*(rough-.47),.0,p.y-ht);
    return mix(bg,color*(.72+.39*cliff+.26*fog)+snow,m(ht-.001,ht+.001,p.y));
}
C station(Maps tx,V p,float t){
    bool ruin=t>100.; bool send=t>60.&&!ruin;
    float u=ruin?(t-108.5)/11.:send?(t-65.)/3.:t/7.5;
    float z=ruin?.74+.19*u:send?.39+.18*u:.92-.138*u;
    V slide=ruin?V(.037-.112*u,.05-.06*u):send?V(.17+.035*u,-.151+.1*u):V(-.025+.082*u,.019-.052*u);
    V f=p*z+slide;V sky=p*(.94*z+.06)+slide*.32;
    float a=fb(tx[10],sky*V(2.1,4.1)+V(.012*t,41.),7);
    float horizon=exp(-abs(sky.y-.19)*5.3);
    C bg=C(.017,.036,.086)+C(.061,.13,.182)*(.4+a)+horizon*mix(C(.43,.29,.194),C(.13,.22,.29),m(-.61,.48,sky.x));
    bg+=milky(tx,rot(sky,.87)+V(.31,.18),t)*(.53+.72*m(.42,.75,a))*(1.-horizon*.85);
    bg+=.08*C(.44,.79,1.)*m(.3,.9,a);
    bg+=flare(sky-V(-.359,-.296),C(.78,.83,1.),.37+.09*sin(t*2.));
    if(ruin){
        float aur=0.;for(int i=0;i<12;i++){
            float y=float(i)*.028;float x=sky.x+.19*sky.y+.01*t;
            float waves=fb(tx[10],V(x*4.,y+3.),4);
            aur+=exp(-abs(sky.y+.081+.3*waves-.11*sin(3.*x)-y*.29)*15.)*(.2+.9*n2(tx[10],V(173.*x,32.+y)));
        }
        bg=mix(bg.bgr*.45,bg,.52)+aur*C(.003,.016,.015);
    }
    bg=ridge(tx,bg,sky,.108,173.,3.6,C(.13,.2,.263));
    bg=ridge(tx,bg,p*z+slide*.54,.171,91.3,4.5,C(.068,.118,.166));
    bg=ridge(tx,bg,p*z+slide*.75,.249,9.73,4.6,C(.036,.065,.096));
    V uv=f*V(.5625,1.)+.5;
    float4 fg=tx[6].sample(clampS,V(uv.x,(clamp(uv.y,.001,.999)+float(ruin))*.5),level(.18));
    C layer=fg.rgb*(1.+.065*(n2(tx[10],f*475.)-.5));
    if(!ruin){
        layer+=fg.rgb*m(.55,.85,fg.r)*1.27;
        bg+=flare(f-V(.083,-.323),C(1.,.11,.04),.27*pow(saturate(cos(t*3.6)),7.));
    }
    bg=mix(bg,layer,fg.a);
    if(!ruin){
        bg+=C(.28,.102,.02)*exp(-length((f-V(-.354,.163))*V(1.9,3.))*7.);
        bg+=flecks(p,t,-.46,18.,C(.31,.38,.4),6.,-.21)*.43;
    } else {
        float drift=fb(tx[10],p*V(5,31)+V(-t*.65,.13*t),5)*m(.02,.39,p.y);
        bg+=C(.16,.22,.28)*drift+flecks(p,t,-1.13,28.,C(.87,.94,1.),9.,-1.04);
    }
    if(send)bg+=flare(f-V(.058,-.324),ice,1.7*m(67.43,68.,t));
    return bg;
}
C nebula(Maps tx,V p,float t,float heat){
    C pos=C(p*1.75,t*.037);
    float l=gas(tx[10],pos+1.7,5),q=gas(tx[10],pos+float3(l,l*.5,0.),7);
    float r=gas(tx[10],pos*2.32+float3(q*2.1,l*1.5,l+q),7);
    float str=abs(q-.48)+.36*abs(r-.44);
    float whisp=exp(-str*13.);float a=m(.16,.83,r)*m(.16,.7,l);
    C hue=mix(C(.21,.49,.8),C(1.,.331,.085),heat);
    C col=hue*(.58*a+.32*whisp)+C(.66,.61,.71)*a*whisp+.085*gold*m(.56,.78,l);
    return col*(.4+m(.32,.8,q));
}
C birth(Maps tx,V p,float t){
    float u=t-7.5;V v=rot(p*exp(-u*.098),.048*u)+V(.036*u,.29);
    C pos=C(v*4.2,u*.082);
    float a=gas(tx[10],pos,6),b=gas(tx[10],2.01*pos+3.82*a,7);
    float d=gas(tx[10],4.*pos+float3(b*2.,a*2.,3.15*b),6);
    float filaments=exp(-abs(b-.44+.14*d)*12.)*m(.1,.8,a);
    C plasma=mix(C(.092,.018,.009),C(1.12,.36,.044),m(.11,.83,a*.45+b*.31+d*.37));
    plasma+=C(1.04,.71,.25)*filaments+.13*d+gold*pow(saturate((a+b+d)*.43),6.)*1.7;
    float release=m(12.8,17.8,t); C deep=nebula(tx,v*3.,t,.2);
    C bg=plasma*pow(1.-release,1.36)+deep*release*(.18+.89*m(17.,21.,t));
    if(t>15.){
        float zoom=exp(-.18*(t-17.));V st=p*zoom+V(.26,.1);
        for(int i=0;i<4;i++){
            float f=float(i);V coord=st*(1.+.83*f)+f*8.;
            bg+=stars(coord,32.,1.25,1.)*m(16.3+f*.88,18.6+f*.88,t);
        }
        bg+=flare((st-V(.168,.081))/zoom,ice,m(17.6,18.46,t)*(.63+1.2*bell((t-18.58)*2.2)));
        bg+=flare((st-V(.44,.152))/zoom,white,m(19.1,20.23,t));
    }
    return bg+white*1.6*exp(-3.1*u)+ice*bell((t-21.97)*3.9);
}
C whorl(Maps tx,V p,float t,bool journey){
    float u=journey?(t-75.)/8.5:(t-21.96)/7.04;
    float scale=journey?1.02+.53*u:.945+.41*u+.53*u*u;
    V dir=journey?rot(p-V(.267+.211*u,-.013-.07*u),-.094-.092*u):rot(p+V(.115-.235*u,.015),.315-.105*u);
    float tilt=journey?.157-.066*u:.58-.257*u;
    V v=dir/max(.28,1.-dir.y*.53);v.y/=tilt;v/=scale;
    V q=rot(v,.52-u*.48);float d=length(q);
    C disc=tx[9].sample(clampS,.5+.5*q,level(.07)).rgb;
    C bg=space(tx,p*.89+V(.036*u,0),t)*.81;
    float extinguish=exp(-2.26*d*d)*.53;
    C center=C(1.15,.801,.51)*(exp(-length(dir)*9./scale)*.57+exp(-length(dir)*57./scale)*.49);
    bg=bg*(1.-extinguish)+disc*1.14+center;
    bg+=stars(q,116.,1.8,1.)*(.07+.85*disc.b)+stars(q,216.,1.62,.8)*disc.r;
    bg+=flare(dir,C(1.,.79,.53),.53);
    for(int j=1;j<5;j++){
        float k=float(j);V lat=p/(.343+k*.43)*(1.-.19*u)+V(.087*k*u,1.26*k);
        bg+=stars(lat,16.+k*5.,.84,1.6);
    }
    if(journey){
        float dust=fb(tx[10],dir*V(4.,22.)+V(.38*u,3.9),7);
        float cloud=bell((dir.y-.033-.072*(dust-.5))/.043)*m(.27,.73,dust);
        bg*=C(.91,.86,.81)*(1.-C(.69,.78,.83)*cloud);
        V pt=V(-.379+.286*u,-.064+.017*u);
        bg+=flare(p-pt,C(.55,.91,1.36),1.1+.13*cos(t*4.));
        float dx=abs(length((p-pt)*V(1.,1.17))-(.113+.43*u));
        bg+=ice*(.12*exp(-dx*127.)+.16*exp(-dx*774.));
    }else bg+=ice*bell((t-21.97)*3.9)+gold*1.17*bell((t-29.0)*3.35);
    return bg;
}
V sphereUV(C n,float lon){return V(fract(.5+atan2(n.x,n.z)/(PI*2.)+lon),clamp(.5+asin(clamp(n.y,-1.,1.))/PI,.001,.999));}
C globe(Maps tx,V p,float t){
    bool formed=t<40.,city=t>50.&&t<66.,end=t>110.;
    float u=formed?(t-29.)/8.:city?(t-59.5)/5.5:end?(t-119.6)/8.4:(t-68.)/7.;
    float rad=formed?.833-.511*m(0.,1.,u):city?1.48-.46*u:end?.395-.172*u:1.02*exp(-6.3*u);
    V center=formed?V(.15-.29*u,.42*(1.-m(0.,1.,u))):city?V(-.39+.36*u,rad-.264):end?V(.39+.06*u,.044):V(-.16,.73)*(rad/1.02);
    V v=rot(p-center,city?.24:formed?-.21:-.26)/rad;
    float len=length(v),edge=(len-1.)*rad;
    float cooling=formed?m(31.,34.,t):1.;float lit=(city||(!formed&&!end))?1.:0.;
    C L=normalize(formed?C(-.85,-.49,-.51+.95*cooling):city?C(.76,-.31,-.965):end?C(.56,-.33,-1.28):C(-.52,-.72,-.29));
    float front=dot(normalize(C(v,.002)),L);float shine=saturate(.43+.83*front);
    C sky=space(tx,p+V(.023*u,0),t)*.74;
    C rim=mix(C(1.25,.31,.044),C(.175,.57,1.14),cooling);
    float limbGlow=exp(-max(edge,0.)/(.004+.018*rad));
    C col=sky+rim*shine*(.49*limbGlow+.17*exp(-max(edge,0.)/(.029+.12*rad)));
    if(len<1.){
        C n=C(v,sqrt(saturate(1.-len*len)));float mu=dot(n,L);float sun=m(-.18,.31,mu);
        float lon=formed?.21+.135*u:city?.295+.064*u:.253+.09*u;
        if(city){n.yz=rot(n.yz,.36);}else{n.yz=rot(n.yz,.287);}
        V uv=sphereUV(n,lon);float lod=max(.0,log2(.92/(rad*2.8)));
        C land=tx[0].sample(wrap,uv,level(lod)).rgb;
        C lamps=tx[1].sample(wrap,uv,level(lod)).rgb;
        V cloudUV=uv+V(.015*u,.003);
        float clouds=tx[2].sample(wrap,cloudUV,level(lod)).r;
        float shadow=tx[2].sample(wrap,cloudUV+L.xy*.002,level(lod)).r;
        float ocean=saturate((land.b-land.r)*4.6);
        float glitter=pow(saturate(dot(normalize(L+C(0,0,1)),C(v,sqrt(1.-len*len)))),35.);
        C day=mix(land*C(.89,.96,1.08),C(.021,.123,.248),ocean*.59)*(.95-shadow*.56);
        day+=C(1.,.84,.51)*glitter*ocean*.56;
        day=mix(day,C(1.,1.01,1.03),saturate(clouds*1.19));
        C night=C(.006,.014,.032)+land*C(.025,.05,.1)+C(.085,.119,.167)*clouds;
        float lamp=max(0.,lamps.r-.057);night+=mix(gold,white*.91,.32)*pow(lamp,.76)*2.69*lit*(1.-clouds*.61);
        C ground=mix(night,day*(.56+.65*max(0.,mu)),sun);
        float atmo=pow(len,7.)*(.036+.43*shine)+.38*shine*pow(len,44.);
        ground+=rim*atmo+white*.49*shine*pow(len,107.);
        if(formed&&cooling<1.){
            C coord=n*3.6+C(.21*t,3.,6.);float mag=gas(tx[10],coord,7);
            float field=gas(tx[10],coord*3.1+2.7*mag,6);float cracks=exp(-27.*abs(field-.29-mag*.33));
            C crust=C(.142,.041,.018)*mag+C(1.27,.318,.043)*pow(saturate(mag*1.54),5.)+gold*cracks*(.34+1.27*mag);
            ground=mix(crust+rim*atmo,ground,cooling);
        }
        col=mix(col,ground,m(.0009,-.001,edge));
    }
    if(formed)col+=gold*1.17*bell((t-29.)*3.35)+flare(p-center-V(-.894,-.456)*rad,white,.73*bell((t-33.)*.65));
    if(city){
        col+=flare(p-center-V(.651,-.76)*rad,C(1.,.63,.3),.46);
        float life=80.*365.*86400./13.8e9;
        col+=flare(p-V(-.18-.16*(t-62.5),.204),C(1.3,.62,.18),gate(62.49,62.49+life,.028,t)*.94);
    }
    if(!city&&!formed&&!end){
        V origin=V(-.04,.005)*(rad/1.02);float dist=length(p-origin);float wave=.07+pow(u,.79)*1.22;
        float dw=abs(dist-wave);col+=ice*(.14*exp(-dw*32.)+.43*exp(-dw*431.)+.12*exp(-abs(dw-.017)*480.));
        col+=flare(p-origin,ice,1.16*exp(-u*5.)+.39*m(.49,.79,u));
    }
    return col;
}
C stone(Maps tx,V p,float t,bool script){
    float u=script?(t-49.)/5.:(t-37.)/6.5;
    V q=script?rot(p,.215-.05*u)*(.51+.035*u)+V(-.207+.37*u,.04-.115*u):rot(p,-.073+.073*u)*(.91-.29*u)+V(.069+.019*u,-.04+.039*u);
    V uv=q*V(.5625,1.)+.5;
    float4 data=tx[8].sample(clampS,V(uv.x,(saturate(uv.y)+float(script))*.5),level(.06));
    C rock=mix(C(.154,.088,.044),C(.773,.472,.274),data.r);
    C norm=normalize(C(2.*(data.gb-.5),.51));
    float flicker=.53+.078*sin(7.4*t)+.046*sin(19.52*t)+.21*n2(tx[10],V(3.,t*4.3));
    C dir=normalize(C(-1.32+1.76*u,.327+.21*flicker,.44));
    float brightness=saturate(dot(norm,dir));
    float hotspot=1.23*exp(-length(q-V(-.49+.9*u,.19))*(script?1.56:1.13));
    float hand=data.a;
    C hue=script?mix(rock*C(1.,1.14,1.32),C(.125,.046,.021),hand*.76):mix(rock,C(.93,.228,.058)*(.56+data.r),hand);
    C col=hue*(.17+brightness*1.28)*(.28+hotspot*1.48)*flicker;
    if(!script){
        col+=gold*pow(m(.1,.85,data.r),5.)*.09;
        col+=flecks(p,t,.7,8.,C(1.9,.61,.09),6.,.27);
        col+=flare(p-V(.42-.18*u,.63+.06*flicker),C(1.7,.52,.11),1.25*flicker);
    }else col+=flecks(p,t,.23,32.,C(.87,.57,.23),4.,-.74);
    return col;
}
C harvest(Maps tx,V p,float t){
    float u=(t-43.5)/5.5;
    V sky=p+V(.041*u,.097*u);V sun=sky-V(-.272,.008);
    float cirrus=fb(tx[10],sky*V(2.,9.)+V(u*.08,.6),7);
    float low=m(-.57,.1,sky.y);
    C col=mix(C(.078,.139,.205),C(.98,.342,.093),low);
    col=mix(col,C(.257,.192,.171),m(.48,.87,cirrus)*(.83-low*.42));
    col+=C(1.07,.59,.19)*(.21+.72*exp(-length(sun)*5.2));
    col+=C(2.,1.67,.94)*m(.068,.066,length(sun))*(.53+.6*cirrus);
    col=ridge(tx,col,sky,.102,2.1,1.6,C(.534,.217,.091));
    col=ridge(tx,col,sky,.161,5.5,3.6,C(.336,.129,.053));
    for(int l=0;l<3;l++){
        float k=float(l);
        float wind=sin(p.x*3.1+t*1.77+k)+.121*sin(p.x*7.3+t*2.38);
        V pt=p*V(.472-.046*k,.78)+V((u-.5)*(.066+.049*k),.001+.078*u);
        pt.x+=(.009+.008*k)*wind*m(.32,-.19,p.y);
        V uv=pt+.5;float4 stalks=tx[7].sample(clampS,V(uv.x,(clamp(uv.y,.001,.999)+k)/3.),level(l==2?.72:.25));
        C hay=stalks.rgb*(1.-.24*k)+C(.153,.063,.022)*(1.-.45*k);
        hay+=gold*pow(saturate(stalks.r*2.39),2.)*exp(-length(sun)*2.3);
        col=mix(col,hay,stalks.a);
    }
    col+=flare(sun,gold,.59)*m(.24,-.12,p.y)+flecks(p,t,.196,211.,C(.96,.83,.41),6.,.46);
    return col*m(.48,.065,p.y)*.91;
}
C habitat(Maps tx,V p,float u,float t,C bg){
    V c=p+V(.028+.05*u,.043-.05*u);V q=rot(c,-.194+.044*u);
    float dist=length(q*V(1.,3.65));
    float a=atan2(q.y*3.65,q.x);float k=fract(35.*a+u*2.5);
    float z=n2(tx[10],V(floor(202.*a),floor(172.*dist)));
    float inside=m(.548,.55,dist)*m(.648,.646,dist);
    float edge=m(.546,.549,dist)*m(.558,.553,dist)+m(.635,.64,dist)*m(.65,.643,dist);
    float guide=bell((dist-.589)*210.);
    C metalHull=C(.031,.073,.089)*(.43+z)+.081*edge;
    metalHull+=gold*(.16+.83*m(.85,.93,z))*(guide+.43*edge);
    metalHull+=ice*m(.88,.99,z)*m(.31,.56,k)*.75;
    metalHull+=C(.171,.149,.113)*saturate(-.42*cos(a)-.71*sin(a))*(.4+z);
    bg=mix(bg,metalHull,inside*.89);
    for(int i=0;i<4;i++){
        float angle=PI*.25+.5*PI*float(i)+.071*u;
        float lineDist=abs(q.x*sin(angle)-q.y*3.65*cos(angle));
        float support=m(.007,.002,lineDist)*m(.56,.55,dist)*m(.126,.13,dist);
        bg=mix(bg,C(.112,.148,.15),support*.91);
    }
    float spindle=m(.019,.016,abs(c.x-.02*c.y))*m(-.071,-.055,c.y);
    bg=mix(bg,C(.042,.074,.081)+.09*z+gold*bell(c.x*350.)*.49,spindle);
    bg=mix(bg,C(.075,.094,.106)+z*.11+gold*.87*bell((dist-.103)*173.),m(.13,.123,dist));
    for(int i=0;i<7;i++){
        float j=float(i); V lane=V(-1.1+fract(.76*j+t*.024*(1.+.16*j))*2.2,.099+.073*sin(j*32.+u));
        V dv=p-lane;float d=length(dv*V(.33,1.));bg+=ice*.37*exp(-d*460.);
        bg+=gold*.16*exp(-abs(dv.y)*980.-abs(dv.x)*24.)*step(dv.x,0.);
    }
    return bg;
}
C metropolis(Maps tx,V p,float t,bool future){
    float u=future?(t-96.5)/12.:(t-54.)/5.5;
    float freeze=future?m(.46,.982,u):0.;
    V sky=p+V(u*.04,.075*u);float a=fb(tx[10],sky*V(2.82,6.)+V(u*.22,65.),7);
    float h=m(-.51,.26,sky.y);float sunset=exp(-length(sky-V(-.28,.043))*3.32);
    C bg=mix(C(.021,.063,.137),C(.39,.336,.301),h)+C(.551,.156,.075)*sunset;
    if(future){
        bg=mix(C(.024,.048,.092),C(.283,.465,.531),h)+.8*C(1.,.495,.23)*sunset;
        bg+=milky(tx,sky,t)*m(.05,-.42,p.y)*.61;
    }else bg*=1.-m(.01,.85,u)*.48;
    bg*=.73+.44*a;bg+=m(.54,.8,a)*.12;
    if(future)bg=habitat(tx,p*1.13+V(.06-.136*u,.097+.043*u),u,t,bg);
    C haze=bg;C col=bg;
    for(int i=0;i<3;i++){
        float k=float(i);float depth=.25+.3*k;
        V uv=p*V(.34-depth*.069,.83-depth*.16)+V(.5+(.07+.19*depth)*(u-.5),.57-.114*u-.035*k);
        if(future){uv.y-=.235-.12*freeze;uv.x=1.-uv.x;}
        float4 city=tx[5].sample(clampS,V(uv.x,(clamp(uv.y,.001,.999)+k)/3.),level(.07));
        float window=max(city.r,max(city.g,city.b));
        float flag=n2(tx[10],V(floor(uv.x*181.),floor(uv.y*32.+k*55.)));
        float lights=future?1.-m(.45,.925,u+.136*flag):m(.015,.31,u-.37*flag);
        C building=city.rgb*(.95+lights*.43)*mix(1.,.14+.95*lights,m(.085,.227,window));
        building+=C(.03,.056,.081)*n2(tx[10],V(uv.x*350.,uv.y*11.));
        if(future)building=mix(building,building.gbr,.29);
        float fog=clamp((.64-.29*k)+.32*m(.087,.425,p.y)+.09*a,0.,1.);
        if(!future)fog*=.68;
        col=mix(col,mix(building,haze,fog),city.a);
    }
    if(!future){
        for(int i=0;i<4;i++){
            float yy=.25+.061*cos(p.x*2.54+.48)+.013*float(i);
            float head=hash(V(floor((p.x+t*(i<2?.41:-.36))*19.),float(i)));
            col+=mix(C(.96,.215,.081),C(.75,.834,1.),float(i<2))*(.46+.67*head)*exp(-abs(p.y-yy)*469.)*m(.15,.86,head)*m(.09,.37,u);
        }
        col+=flecks(p,t,-1.41,6.,C(.22,.31,.49),8.,.29);
    }else{
        float storm=fb(tx[10],V(p.x*4.-u*5.,p.y*13.),5);
        col=mix(col,C(.057,.119,.158)+C(.141,.192,.236)*storm,freeze*(.31+.67*m(-.182,.42,p.y)));
        col+=flecks(p,t,-1.06,30.,C(.91,.92,1.),11.,-1.14)*freeze;
    }
    return col*(1.-m(.16,.51,p.y)*.89);
}
C transit(Maps tx,V p,float t){
    float u=(t-83.5)/4.5;V focus=p+V(.089,.038);
    C bg=nebula(tx,rot(focus,.276)*exp(-1.07*u),t,1.-u)*1.65;
    for(int i=0;i<12;i++){
        float v=float(i);float z=fract(.125*v-u*.98);V q=focus*z+v*6.3;
        V offset=(fract(q*23.)-.5-(pairHash(floor(q*23.))-.5)*.86)/23.;
        V axis=normalize(focus+V(.001));V w=V(dot(offset,axis),dot(offset,V(axis.y,-axis.x)));
        float power=hash(floor(q*23.)+12.);float r=length(w/V(.001+.009*(1.-z)*length(focus),.00033+.000115*power));
        bg+=mix(ice,white,power)*bell(r)*power*gate(.021,.96,.268,z)*.65;
    }
    return bg+flare(focus,white,.54+.79*u*u)+white*bell((t-88.)*4.);
}
C other(Maps tx,V p,float t){
    float u=(t-88.)/8.5;V view=rot(p,.256-u*.117);C col=space(tx,view+V(.078*u,0),t)*.87;
    col+=nebula(tx,p*.49+V(.032*u,.641),t,.73)*.48;
    V sun=V(-.399+.071*u,-.201+.13*u);V d=view-sun;
    col+=flare(d,C(1.34,.57,.32),1.35)+gold*.51*exp(-4.*length(d));
    V center=V(.244+.04*u,.086+.154*u);float rad=.287+.184*u;
    V a=(view-center)/rad;float s=length(a);float mu=dot(normalize(C(a,.001)),C(-.87,-.194,-.427));
    C L=normalize(C(-.956,-.305,-.353));
    col+=C(.96,.38,.129)*m(-.51,.92,mu)*exp(-abs(s-1.)*14.);
    if(s<1.){
        C n=C(a,sqrt(saturate(1.-s*s)));float light=saturate(dot(n,L));
        float liquid=gas(tx[10],n*3.2+C(t*.04,2.,4.),6);
        float lat=n2(tx[10],V(a.y*61.+liquid*2.,16.));
        C band=mix(C(.054,.082,.136),C(.975,.539,.34),.26+.42*lat+.25*liquid);
        col=C(.012,.016,.031)+C(.029,.035,.065)*liquid+band*pow(light,.64);
        col+=C(1.34,.64,.22)*pow(s,62.)*m(-.48,.89,mu)+ice*.12*pow(s,21.);
    }
    V sheet=a*V(1.,6.23);float ring=length(sheet);
    if((s>=1.||a.y>0.)&&ring>1.19&&ring<2.33){
        float grooved=.47+.49*n2(tx[10],V(ring*131.,34.));
        float opacity=gate(1.19,2.33,.16,ring)*grooved*(1.-.85*gate(1.773,1.862,.013,ring));
        col=mix(col,C(.782,.542,.396)*(.86-.42*a.x)*grooved,opacity);
    }
    V moon=view-V(-.217-.28*u,.042+.079*u);float r=length(moon)/(.079+.02*u);
    if(r<1.){
        C n=C(normalize(moon)*r,sqrt(1.-r*r));float rock=gas(tx[10],n*6.4,6);
        col=C(.018,.03,.046)+C(.672,.411,.327)*rock*saturate(dot(n,L)*1.6)+ice*.16*pow(r,15.);
    }
    V rel=moon+V(.069,.033);float dt=abs(t-there);
    col+=flare(rel,C(.63,.944,1.36),.18+1.34*bell(dt*3.5)+.64*bell((dt-.44)*9.));
    col+=ice*(.16*exp(-abs(length(rel)-dt*.31)*165.))*m(2.7,1.1,dt);
    return col+white*bell((t-88.)*4.);
}

kernel void film(Maps tx [[texture(0)]],texture2d<half,access::write> dst [[texture(11)]],constant float4 &f [[buffer(0)]],uint2 px [[thread_position_in_grid]]){
    V p=(V(px)+.5-f.xy*.5)/f.y;float t=f.z;C c;
    if(t<7.5)c=station(tx,p,t);
    else if(t<21.9583)c=birth(tx,p,t);
    else if(t<29.)c=whorl(tx,p,t,false);
    else if(t<37.)c=globe(tx,p,t);
    else if(t<43.5)c=stone(tx,p,t,false);
    else if(t<49.)c=harvest(tx,p,t);
    else if(t<54.)c=stone(tx,p,t,true);
    else if(t<59.5)c=metropolis(tx,p,t,false);
    else if(t<65.)c=globe(tx,p,t);
    else if(t<68.)c=station(tx,p,t);
    else if(t<75.)c=globe(tx,p,t);
    else if(t<83.5)c=whorl(tx,p,t,true);
    else if(t<88.)c=transit(tx,p,t);
    else if(t<96.5)c=other(tx,p,t);
    else if(t<108.5)c=metropolis(tx,p,t,true);
    else if(t<119.6)c=station(tx,p,t);
    else c=globe(tx,p,t);
    dst.write(half4(half3(min(c,C(5.))),1),px);
}

float fontA(texture2d<float> atlas,V pos,float lod){return atlas.sample(clampS,pos/V(2048.,4096.),level(lod)).a;}
C typeOn(C col,texture2d<float> atlas,V p,float t,float res){
    V screen=p*1080.;float lod=max(.0,log2(1080./res));
    for(int i=0;i<int(sizeof(cues)/sizeof(cues[0]));i++){
        V span=cues[i];if(t<span.x||t>=span.y)continue;
        float strength=gate(span.x,span.y,.36,t);
        V q=screen-V(0,365.);col*=1.-strength*.56*bell(q.y/99.)*bell(q.x/740.);
        V pos=V(1024,58+116*i)+q*1.255;
        if(abs(q.y)<44.&&abs(q.x)<780.){
            float shadow=fontA(atlas,pos-V(2.,3.),lod+2.45);
            col*=1.-.81*shadow;
            col=mix(col,C(.985,.964,.929),strength*fontA(atlas,pos,lod+.18));
        }
    }
    if(t>=68.&&t<116.75){
        float years=clamp((t-68.)*10000./(there-68.),0.,20000.);
        if(abs(t-there)<.023)years=10000.;
        float fade=gate(68.,116.75,.51,t);V q=(screen-V(-801.,-413.))*.88;float a=0.;
        col*=1.-.69*fade*bell((q.x-154.)/331.)*bell(q.y/95.);
        if(abs(q.y)<23.){
            if(q.x>=-26.&&q.x<181.)a=fontA(atlas,V(201.+1.48*q.x,3008.+1.48*q.y),lod+.39);
            else if(q.x>=181.&&q.x<311.){
                int place=int((q.x-181.)/26.);int yr=int(round(years));int digit=yr;
                for(int d=place;d<4;d++)digit/=10;digit=digit%10;
                a=fontA(atlas,V(40+digit*80,2896)+1.59*V(q.x-(194.+place*26),q.y),lod+.53);
            }else if(q.x>=312.&&q.x<370.)a=fontA(atlas,V(900,3008)+V(q.x-338.,q.y)*1.48,lod+.48);
            col=mix(col,mix(C(.83,.884,.931),C(1.,.742,.436),m(back-.01,back+.16,t)),a*fade*.94);
        }
    }
    if(t>120.){
        V title=(screen+V(361.,37.))*(1.16-.011*(t-120.));float alpha=gate(120.1,127.43,1.51,t);
        if(abs(title.x)<490.&&title.y>-206.&&title.y<286.) col=mix(col,white,alpha*fontA(atlas,title+V(1024,3412),lod+.09));
        if(abs(screen.y-428.)<31.&&abs(screen.x)<711.)col=mix(col,C(.68,.72,.77),alpha*fontA(atlas,V(1024,3880)+1.34*(screen-V(0,428.)),lod+.39));
    }
    return col;
}
kernel void finish(texture2d<float> base [[texture(0)]],texture2d<float> g1 [[texture(1)]],texture2d<float> g2 [[texture(2)]],texture2d<float> atlas [[texture(3)]],constant float4 &f [[buffer(0)]],device uchar4 *pixels [[buffer(1)]],uint2 px [[thread_position_in_grid]]){
    V uv=(V(px)+.5)/f.xy;V p=(uv-.5)*V(f.x/f.y,1.);float t=f.z;
    float l2=dot(p,p);V duv=(uv-.5)*(.00134*l2);
    C col=C(base.sample(clampS,uv+duv).r,base.sample(clampS,uv).g,base.sample(clampS,uv-duv).b);
    C a=g1.sample(clampS,uv).rgb,b=g2.sample(clampS,uv).rgb;
    col+=max(C(0.),a-.179)*.245+max(C(0.),b-.082)*.213;
    col*=1.022-.316*l2-.062*pow(2.*abs(p.y),4.);
    col=max(C(0.),col-.006);col=min(C(.735),col)+.265*(1.-exp(-max(C(0.),col-.735)/.265));
    float noise=hash(V(px)+f.w*V(.738,1.73))-.5;
    col+=noise*(.012+.018*col.g);
    col*=1.-.23*bell((t-37.)*5.7)-.36*bell((t-65.)*5.6)-.55*bell((t-119.6)*5.2);
    col=typeOn(col,atlas,p,t,f.y);
    col*=m(.0,.77,t)*m(127.79,126.12,t);
    pixels[px.y*uint(f.x)+px.x]=uchar4(uchar3(saturate(col)*255.+.5),255);
}
