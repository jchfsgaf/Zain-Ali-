// Renders transparent caption PNGs and the end-card frames (from reel.html's last scene).
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const caps=JSON.parse(fs.readFileSync(process.argv[2])),dir=process.argv[3];fs.mkdirSync(dir,{recursive:true});
(async()=>{const b=await chromium.launch(),mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,'reel.html'));await p.evaluate(()=>document.fonts.ready);return p};
await Promise.all([(async()=>{const p=await mk();await p.evaluate(()=>{document.body.style.background='transparent';document.querySelector('#s').innerHTML='';document.querySelector('#s').style.background='transparent'});
for(let i=0;i<caps.length;i++){await p.evaluate(c=>{document.querySelector('#s').innerHTML=`<div style="position:absolute;left:70px;right:70px;top:${c.y}px;text-align:center;font:800 ${c.size||88}px/1.1 P;letter-spacing:-.02em;color:${c.color||'#fff'};-webkit-text-stroke:18px #171214;paint-order:stroke fill;text-wrap:balance">${c.html}</div>`},caps[i]);await p.screenshot({path:`${dir}/cap${i}.png`,omitBackground:true})}})(),
...[0,1,2].map(async w=>{const p=await mk();await p.evaluate(()=>{document.body.style.background='transparent';for(const q of['#paper','#panel'])document.querySelector(q).style.display='none';document.querySelector('#s').style.background='transparent'});
for(let i=w;i<105;i+=3){await p.evaluate(t=>render(t),16+i/30);await p.screenshot({path:`${dir}/end${String(i).padStart(3,'0')}.png`,omitBackground:true})}})]);await b.close()})();
