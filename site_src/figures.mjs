// Original schematic illustrations. Run with Node only when changing the geometry.
import {writeFileSync} from 'node:fs';

const range = (n, fn) => Array.from({length:n}, (_,i)=>fn(i/(n-1),i)).join('\n');
const {cos,sin,PI,exp,pow} = Math;
const f = x=>+x.toFixed(2);
const path = (points,attrs)=>'<path d="M'+points.map(p=>p.map(f).join(' ')).join('L')+'" '+attrs+'/>';
const stops = colors => colors.map((c,i)=>'<stop offset="'+f(i/(colors.length-1))+'" stop-color="'+c.split('/')[0]+'" stop-opacity="'+(c.split('/')[1]||1)+'"/>').join('');
const linear = (id,colors,coords='')=>'<linearGradient id="'+id+'" '+coords+'>'+stops(colors)+'</linearGradient>';
const radial = (id,colors)=>'<radialGradient id="'+id+'">'+stops(colors)+'</radialGradient>';
const ellipse = (x,y,a,b,attrs)=>'<ellipse cx="'+f(x)+'" cy="'+f(y)+'" rx="'+f(a)+'" ry="'+f(b)+'" '+attrs+'/>';
const points = (n,fn)=>Array.from({length:n},(_,i)=>fn(i/(n-1)));
const diagonal = 'x1="0" y1="1" x2="1" y2="0"';
const glass = 'x1="0" y1="0" x2="1" y2="1"';
function save(name,defs,content,size='600 320'){
  const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+size+'">\n<defs>'+defs+'</defs>\n'+content+'\n</svg>\n';
  writeFileSync(new URL('../images/'+name+'.svg',import.meta.url),svg);
}

// A family of tilted cross-sections of a wave packet.
function wave(){
  let defs=linear('field',['#2bb2a4/0','#2bb2a4/.48','#059d9d','#1085a5','#145b9c','#5061bf','#8497de/0'])+
    linear('secondary',['#31c4a2/0','#36cdb4','#1d9dbe','#5887db','#969bdc/0'])+
    radial('glow',['#5cd8d3/.15','#93e7e0/0'])+
    radial('glow2',['#9eaff3/.13','#b1cdf5/0']);
  let body=ellipse(340,265,310,178,'fill="url(#glow)"')+
           ellipse(532,224,255,205,'fill="url(#glow2)"');
  const coords=(t,s)=>{
    const phase=t*PI*2.13+s*2.48;
    const env=sin(t*PI)**1.12;
    const height=env*(129+34*s);
    const x=9+781*t-62*s*sin(t*PI);
    const y=296-112*t+162*(s-.5)+height*sin(phase-1.13)+25*env*cos(phase*1.7);
    return [x,y];
  };
  body+=range(23,(s,i)=>{
    const y=15+i*21;
    return range(37,(t,j)=>{
      const x=27+j*21;
      const a=.28*pow(sin(PI*t)*sin(PI*s),1.4);
      return a<.037?'':ellipse(x,y,1.12,1.12,'fill="#5d9cb6" opacity="'+f(a)+'"');
    });
  });
  body+='<g fill="none">';
  body+=range(34,s=>path(points(80,t=>[8+771*t,265-60*t+135*(s-.4)+93*sin(7.3*t+2.4*s-.61)*sin(PI*t)]),
      'stroke="url(#secondary)" stroke-width=".88" opacity=".28" stroke-dasharray="1.3 4"'));
  body+=range(74,(s,i)=>{
    const sections=points(99,t=>coords(t,s));
    return path(sections,'stroke="url(#field)" stroke-width="'+(i%6===0?1.55:1.06)+'" opacity="'+f(.62+.28*Math.abs(2*s-1))+'"');
  });
  body+=range(57,t=>path(points(32,s=>coords(t,s)),'stroke="#3178a7" stroke-width=".64" opacity="'+f(.21*pow(sin(t*PI),2))+'"'));
  body+='</g>';
  save('wave',defs,body,'800 500');
}

// Two branches of a square root meet at a branch point.
function phase(){
  const defs=linear('bg',['#d7e9f7','#ecf7fc','#d7eaf3'],glass)+
    linear('one',['#1c459a','#2778c4','#37bcd0','#78eee1'],diagonal)+
    linear('two',['#17ada2','#38cecb','#2888cd','#293d8c'],glass)+
    radial('star',['#fff','#eafcff/.8','#fcffff/0']);
  let out='<rect width="600" height="320" fill="url(#bg)"/>';
  const surface=(a,b,sign)=>[300+172*a-88*b,160+9*a+25*b-sign*96*Math.sqrt((Math.hypot(a,b)+a)/2)*(b<0?-1:1)];
  for(const side of [-1,1]){
    for(const layer of [side*-1,side]){
      const at=(t,s)=>surface(t*2-1,side===-1?Math.min(s-1,-1e-6):s,layer);
      const poly=points(77,t=>at(t,0)).concat(points(27,s=>at(1,s)),points(77,t=>at(1-t,1)),points(27,s=>at(0,1-s)));
      out+=path(poly,'fill="url(#'+(layer===1?'one':'two')+')" opacity=".85"');
      out+=range(24,s=>path(points(55,t=>at(t,s)),'fill="none" stroke="#fff" stroke-width="1" opacity=".57"'));
      out+=range(34,t=>path(points(25,s=>at(t,s)),'fill="none" stroke="#e8fdff" stroke-width=".94" opacity=".48"'));
    }
  }
  out+=ellipse(300,160,33,33,'fill="url(#star)"')+ellipse(300,160,7,7,'fill="#fff" stroke="#12667e" stroke-width="2"');
  save('phase',defs,out);
}

function design(){
  let defs=linear('bg',['#e5f5f3','#b9e5e1','#6fbbbd'],glass)+
    linear('shade',['#e4ffff','#5ac2c4','#338999','#15586d','#306e88','#77bec2'])+
    linear('top',['#ffffff','#b5f2ef','#6ac9cf'],glass)+
    radial('shadow',['#003451/.58','#104b63/0']);
  let body='<rect width="600" height="320" fill="url(#bg)"/>';
  for(let j=-1;j<16;j++){
    for(let i=-1;i<11;i++){
      let x=i*82+(j%2)*41-59,y=j*23+8;
      const a=.26+.69*(1+sin(j*.61+x*.0064)), r=24+4*cos(x*.014-j*.54);
      const w=f(Math.hypot(r*cos(a),12*sin(a))), h=f(12*r/w*.56), k=f(.56*(r*r-144)*cos(a)*sin(a)/w**2);
      const z=f(46+7*cos(x*.0123+j*.5));
      body+=ellipse(x-8,y+1,47,19,'fill="url(#shadow)"');
      body+='<g transform="translate('+x+' '+y+') matrix(1 '+k+' 0 1 0 0)">';
      body+='<path d="M-'+w+' 0a'+w+' '+h+' 0 0 0 '+(2*w)+' 0v-'+z+'h-'+(2*w)+'Z" fill="url(#shade)"/>';
      body+=ellipse(0,-z,w,h,'fill="url(#top)" stroke="#ebffff" stroke-width="1.25"')+'</g>';
    }
  }
  save('design',defs,body);
}

function imaging(){
  const defs=linear('bg',['#d7def5','#f3f3ff','#e7e8fa'],diagonal)+
    radial('light',['#fff','#fff/.91','#fff/0'])+
    linear('plate',['#eefaff/.75','#9aafe0/.44','#788dcc/.7','#c1e7fb/.64'],glass)+
    linear('face',['#c6d0ef/.64','#f2f5ff/.81','#b3caea/.55'],glass);
  let body='<rect width="600" height="320" fill="url(#bg)"/>';
  body+='<g transform="rotate(-8,300,160) translate(0 19.2) scale(1 .88)">';
  for(const [i,c] of ['#e47c75','#52baac','#577ed9'].entries()){
    for(const y of [-1,1]){
      const a=122-i*32;
      body+=path([[-55,160+a*y],[172,160+a*y],[172,160+(a-31)*y],[-55,160+(a-31)*y]],'fill="'+c+'" opacity=".12"');
      body+=range(6,t=>path([[-55,160+(a-t*31)*y],[172,160+(a-t*31)*y]],'stroke="'+c+'" opacity=".55" stroke-width="1.4"'));
    }
  }
  body+=ellipse(161,160,54,155,'fill="url(#plate)" stroke="#8b9dd0" stroke-width="2"');
  body+=ellipse(175,160,54,155,'fill="url(#face)" stroke="#fff" stroke-width="2"');
  body+=range(24,t=>ellipse(175,160,54*t,155*t,'fill="none" stroke="#556fbe" stroke-width="1" opacity=".61"'));
  for(const [i,c] of ['#ed7168','#11b5a7','#5573d0'].entries()){
    const a=132-i*26;
    body+='<path d="M175 '+(160-a)+'L465 160 685 '+(160+a*.76)+'V'+(160-a*.76)+'L465 160 175 '+(160+a)+'Z" fill="'+c+'" opacity=".12"/>';
    body+=range(23,t=>{
      const b=t*PI*2;
      let x=175+.35*a*cos(b),y=a*sin(b);
      return path([[x,160+y],[465,160],[705,160-240*y/(465-x)]],'stroke="'+c+'" stroke-width="1.28" fill="none" opacity=".66"');
    });
  }
  body+=ellipse(465,160,47,32,'fill="url(#light)"')+ellipse(465,160,6,6,'fill="#fff"')+'</g>';
  save('imaging',defs,body);
}
wave();
phase();
design();
imaging();
