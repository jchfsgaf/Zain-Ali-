// node render.js check <dir>   |  node render.js all <dir>
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const[,,mode,dir]=process.argv;fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch();
const mk=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+path.join(__dirname,'reel.html'));await p.evaluate(()=>document.fonts.ready);return p};
const snap=(p,t,f)=>p.evaluate(t=>render(t),t).then(()=>p.screenshot({path:f,type:'jpeg',quality:95}));
if(mode=='check'){const p=await mk();for(const t of[0,2,4.2,5.6,7.5,9.3,11,11.9,12.45,15,16.3,18.5])await snap(p,t,`${dir}/c${String(Math.round(t*100)).padStart(4,'0')}.jpg`)}
else{const N=Math.round(19.5*30);await Promise.all([0,1,2,3].map(async w=>{const p=await mk();for(let i=w;i<N;i+=4)await snap(p,i/30,`${dir}/f${String(i).padStart(4,'0')}.jpg`)}))}
const p=await mk();await p.setViewportSize({width:1080,height:1350});await p.evaluate(()=>still());await p.screenshot({path:`${dir}/still.png`});await b.close()})();
