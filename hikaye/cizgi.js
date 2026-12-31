// yarım yol -> simetrik kapalı yol. seg: [tip, x,y,...]; ilk eleman başlangıç [x,y]
const n=v=>Math.round(v*10)/10;
exports.sim=(p0,segs)=>{let d=`M${p0}`;let ps=[p0];for(const s of segs){d+=`${s[0]}${s.slice(1).map(n)}`;ps.push(s.slice(-2))}
 for(let i=segs.length-1;i>=0;i--){const s=segs[i],c=s.slice(1,-2),st=ps[i];let r=[];for(let k=c.length-2;k>=0;k-=2)r.push(-c[k],c[k+1]);d+=`${s[0]}${[...r,-st[0],st[1]].map(n)}`}return d+'Z'};
const INK='#140f16';exports.INK=INK;
const p=exports.p=(d,f='none',w=7,s=INK,x='')=>`<path d="${d}" fill="${f}" stroke="${w?s:'none'}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
exports.e=(x,y,rx,ry,f,w=0,s=INK,z='')=>`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${f}" stroke="${w?s:'none'}" stroke-width="${w}" ${z}/>`;
exports.g=(t,s,x='')=>`<g transform="${t}" ${x}>${s}</g>`;
exports.ayna=s=>s+`<g transform="scale(-1,1)">${s}</g>`;
let k=0;exports.sifir=()=>{k=0;D.length=0};exports.kirp=(d,ic)=>{const i='k'+(++k);return `<clipPath id="${i}"><path d="${d}"/></clipPath><g clip-path="url(#${i})">${ic}</g>`};
exports.lin=(a,b,x1=0,y1=0,x2=0,y2=1)=>{const i='l'+(++k);D.push(`<linearGradient id="${i}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`);return `url(#${i})`};
exports.rad=(a,b,cx=.5,cy=.5,r=.5)=>{const i='r'+(++k);D.push(`<radialGradient id="${i}" cx="${cx}" cy="${cy}" r="${r}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></radialGradient>`);return `url(#${i})`};
const D=exports.D=[];
// ışık: sağ/sol üstten sıcak kenar ışığı, karşı taraftan soğuk gölge, içte doku
exports.isik=(ad,yon,sicak='#ffb35a')=>`<filter id="${ad}" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB">
<feTurbulence type="fractalNoise" baseFrequency=".012" numOctaves="2" seed="4" result="t0"/><feDisplacementMap in="SourceGraphic" in2="t0" scale="5" result="src"/>
<feColorMatrix in="src" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 0" result="A"/>
<feTurbulence type="fractalNoise" baseFrequency=".9 .06" numOctaves="3" seed="8" result="t1"/><feColorMatrix in="t1" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .55 0 0 0 -.18" result="t2"/><feComposite in="t2" in2="A" operator="in" result="doku"/>
<feOffset in="A" dx="${yon*-62}" dy="-26" result="o1"/><feGaussianBlur in="o1" stdDeviation="26" result="o1b"/><feComposite in="A" in2="o1b" operator="out" result="x1"/><feFlood flood-color="#ffffff" flood-opacity="0"/>
<feOffset in="A" dx="${yon*46}" dy="46" result="o2"/><feGaussianBlur in="o2" stdDeviation="30" result="o2b"/><feComposite in="A" in2="o2b" operator="out" result="ustk"/>
<feOffset in="A" dx="${yon*70}" dy="-34" result="o3"/><feGaussianBlur in="o3" stdDeviation="34" result="o3b"/><feFlood flood-color="#070a18" flood-opacity=".78" result="gk"/>
<feOffset in="A" dx="${yon*-9}" dy="9" result="o4"/><feGaussianBlur in="o4" stdDeviation="3" result="o4b"/><feComposite in="A" in2="o4b" operator="out" result="ince"/><feFlood flood-color="${sicak}" flood-opacity=".95" result="s1"/><feComposite in="s1" in2="ince" operator="in" result="kenar"/>
<feOffset in="A" dx="${yon*60}" dy="-40" result="o5"/><feGaussianBlur in="o5" stdDeviation="38" result="o5b"/><feComposite in="A" in2="o5b" operator="out" result="golge0"/><feComposite in="gk" in2="golge0" operator="in" result="golge"/>
<feOffset in="A" dx="${yon*-44}" dy="40" result="o6"/><feGaussianBlur in="o6" stdDeviation="26" result="o6b"/><feComposite in="A" in2="o6b" operator="out" result="sic0"/><feFlood flood-color="${sicak}" flood-opacity=".42" result="s2"/><feComposite in="s2" in2="sic0" operator="in" result="sic"/>
<feMerge><feMergeNode in="src"/><feMergeNode in="doku"/><feMergeNode in="golge"/><feMergeNode in="sic"/><feMergeNode in="kenar"/></feMerge></filter>`;
