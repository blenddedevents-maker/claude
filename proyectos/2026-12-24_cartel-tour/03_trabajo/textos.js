// Renderiza título y textos como capas transparentes (2160x3840)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const t=JSON.parse(fs.readFileSync(path.join(__dirname,'textos.json')));
const ff=(n,f)=>`@font-face{font-family:${n};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(__dirname,'fuentes',f+'.woff2')).toString('base64')})}`;
const css=ff('An','anton-latin-400-normal')+ff('Ao','antonio-latin-300-normal')+ff('Ru','russo-one-latin-400-normal')+ff('JI','jost-latin-400-italic')+ff('JB','jost-latin-700-normal')+
`*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;color:#fff;overflow:hidden}
#t{position:absolute;left:0;width:1080px;top:180px;text-align:center}
#t span{display:inline-block;font:330px/330px Ru;letter-spacing:-4px;transform-origin:50% 50%;-webkit-text-stroke:16px #fff;stroke-linejoin:round;paint-order:stroke}
#e{position:absolute;left:84px;top:1128px;font:27px/31px Ao;display:flex;gap:14px;align-items:center}
#e b{font-family:An;font-weight:400}
#f{position:absolute;top:1212px;width:1080px}
.r{display:flex;justify-content:center;align-items:baseline;gap:18px;height:69px;white-space:nowrap}
.r i{font:normal 44px/69px Ao;letter-spacing:-1.5px}.r b{font:400 65px/69px An;letter-spacing:-1px}
#c{position:absolute;top:1652px;width:1080px;text-align:center;font:30px JI}#c b{font-family:JB}`;
const T=`<div id=t><span>${t.titulo}</span></div>`;
const B=`<div id=e><svg width=44 height=44 viewBox="0 0 44 44" fill=none stroke=#fff stroke-width=2.6><circle cx=22 cy=22 r=19 /><path d="M12 22h19M23 14l8 8-8 8"/></svg><div>${t.etiqueta1}<br><b>${t.etiqueta2}</b></div></div>
<div id=f>${t.fechas.map(r=>`<div class=r><i>${r[0]}</i><b>${r[1]}</b><i>${r[2]}</i></div>`).join('')}</div><div id=c>${t.contacto[0]} <b>${t.contacto[1]}</b></div>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
for(const [n,h] of [['titulo',T],['textos',B]]){await p.setContent(`<style>${css}</style>${h}`);await p.evaluate(()=>document.fonts.ready);
 if(n=='titulo')await p.evaluate(()=>{const s=document.querySelector('#t span');const k=880/s.offsetWidth;s.style.transform=`rotate(-2deg) skewX(-14deg) scaleX(${k})`});
 await p.screenshot({path:path.join(__dirname,'capas',n+'.png'),omitBackground:true})}
await b.close()})();
