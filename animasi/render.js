// node render.js <folder keluaran> [t1,t2,...]  -> bingkai JPEG (30 fps), atau gambar pada saat tertentu
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const out=process.argv[2],only=process.argv[3]&&process.argv[3].split(',').map(Number),FPS=30,N=60*FPS,W=4;
(async()=>{fs.mkdirSync(out,{recursive:true});await Promise.all([...Array(only?1:W)].map(async(_,w)=>{
 const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});
 await p.goto('file://'+path.join(__dirname,'adegan.html')+'#render');await p.evaluate(()=>ready);
 const shot=async(t,f)=>fs.writeFileSync(path.join(out,f),Buffer.from((await p.evaluate(t=>{render(t);return cv.toDataURL('image/jpeg',.93)},t)).split(',')[1],'base64'));
 if(only)for(const t of only)await shot(t,`t${String(t).padStart(5,'0')}.jpg`);
 else for(let i=w;i<N;i+=W)await shot(i/FPS,String(i).padStart(5,'0')+'.jpg');
 await b.close()}))})();
