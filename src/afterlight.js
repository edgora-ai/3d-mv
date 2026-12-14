const defaults = {seed: 12345, density: 96000, winding: 3.24, tilt: 0.51, distance: 320,
    colorPalette: ['#97c8ff','#ffb16e','#e6fbff']};
let params = structuredClone(defaults);
let field, origin, remote, elapsed, tickStart;
const flight = 365 * 86400 * 10000 / 13.8e9;

function setup() {
    pixelDensity(1);
    const canvas = createCanvas(1200,1200);
    canvas.parent('canvas-container');
    document.querySelector('.loading').style.display='none';
    frameRate(30);
    initializeSystem();
}
function initializeSystem() {
    randomSeed(params.seed);
    noiseSeed(params.seed);
    const ctx = drawingContext;
    ctx.globalCompositeOperation = 'source-over';
    background('#02050c');
    ctx.globalCompositeOperation = 'lighter';
    const [ice, ember] = params.colorPalette;
    const glow = (x,y,r,color,alpha) => {
        const grad = ctx.createRadialGradient(x,y,0,x,y,r);
        grad.addColorStop(0,color);grad.addColorStop(.21,color+'61');grad.addColorStop(1,color+'00');
        ctx.globalAlpha=alpha;ctx.fillStyle=grad;ctx.fillRect(x-r,y-r,2*r,2*r);
    };
    for(let i=0;i<3600;i++) {
        const x=random(width),y=random(height);
        const power=pow(random(),7),ink=i%3?ice:ember;
        ctx.fillStyle=ink;ctx.globalAlpha=.15+.67*power;
        ctx.fillRect(x,y,.8+power,.8+power);
        if(power>.73)glow(x,y,4+11*power,ink,.27);
    }
    const cs=cos(-.32),sn=sin(-.32);
    function project(x,y,z){
        const v=y*params.tilt+z;
        return [600+x*cs-v*sn,590+x*sn+v*cs];
    }
    glow(600,590,473,ice,.11);glow(600,590,214,ember,.43);
    for(let i=0;i<params.density;i++) {
        const radius=pow(random(),.81)*563;
        const arm=i%2, scatter=randomGaussian()*(.082+.23*(i%5===0?3:1));
        const theta=arm*PI-params.winding*log(.045+radius/563)+scatter;
        const sx=cos(theta)*radius, sy=sin(theta)*radius;
        const dust=noise(14+.018*sx,13+.018*sy);
        const [x,y]=project(sx,sy,randomGaussian()*(6.3+radius*.017+abs(scatter)*18));
        const color=radius<97||i%9===0 ? ember:ice;
        const presence=constrain((dust-.255)*2.28,0,1)*pow(1-radius/592,.65);
        const level=pow(random(),6);
        ctx.fillStyle=color;ctx.globalAlpha=presence*(.31+.62*level);
        ctx.fillRect(x,y,.81+level*1.5,.81+level*1.5);
        if(i%9===0)glow(x,y,7+random(24),color,.069*presence);
        if(level>.978)glow(x,y,5+random(12),color,.52*presence);
    }
    glow(600,590,63,ember,.78);
    ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;
    origin=project(-235,16,0);remote=project(-235+params.distance,128,0);
    field=get();tickStart=millis();elapsed=0;
}
function draw() {
    const ctx=drawingContext;
    image(field,0,0);
    elapsed=(millis()-tickStart)*.001;
    const phase=(elapsed/flight)%2;
    const source=phase<1?origin:remote,dest=phase<1?remote:origin;
    const f=phase%1,r=dist(...source,...dest)*f;
    const color=params.colorPalette[2];
    ctx.save();ctx.globalCompositeOperation='lighter';
    ctx.strokeStyle=color;ctx.fillStyle=color;ctx.shadowColor=color;ctx.shadowBlur=15;
    for(const [x,y] of [source,dest]){
        ctx.globalAlpha=.97;ctx.beginPath();ctx.arc(x,y,3.6,0,TWO_PI);ctx.fill();
        ctx.globalAlpha=.47;ctx.beginPath();ctx.arc(x,y,10,0,TWO_PI);ctx.stroke();
    }
    for(const offset of [0,6.8]) {
        if(r<offset)continue;
        ctx.lineWidth=offset?.8:1.7;ctx.globalAlpha=.64*(1-pow(f,9));
        ctx.beginPath();ctx.arc(...source,r-offset,0,TWO_PI);ctx.stroke();
    }
    ctx.globalAlpha=.93;ctx.beginPath();ctx.arc(lerp(source[0],dest[0],f),lerp(source[1],dest[1],f),2.3,0,TWO_PI);ctx.fill();
    ctx.restore();
}
function updateParam(key,value) {
    params[key]=Number(value);
    document.getElementById(key+'-value').textContent=value;
    initializeSystem();
}
function updateColor(id,value){
    params.colorPalette[Number(id.slice(-1))-1]=value;
    document.getElementById(id+'-value').textContent=value;
    initializeSystem();
}
function resetParameters(){
    params=structuredClone(defaults);
    for(const key of ['density','winding','tilt','distance']) {
        document.getElementById(key).value=params[key];
        document.getElementById(key+'-value').textContent=params[key];
    }
    params.colorPalette.forEach((color,i)=>{
        document.getElementById('color'+(i+1)).value=color;
        document.getElementById('color'+(i+1)+'-value').textContent=color;
    });
    updateSeedDisplay();initializeSystem();
}
