const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [,,G,i,P,F]=process.argv;(async()=>{const z=JSON.parse(fs.readFileSync(G+'/zaman.json'));
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto('file://'+path.join(__dirname,'sablon/index.html'));await p.addScriptTag({path:path.join(__dirname,'icerik',z.id+'.js')});await p.evaluate(z=>{kur(z);git(0)},z);
await p.evaluate(()=>Promise.all([document.fonts.load('900 50px A','Aİğ'),document.fonts.load('900 50px D','12İ')]));
for(let k=+i;k<Math.ceil(z.sure*F);k+=+P){await p.evaluate(t=>git(t),k/F);await p.screenshot({path:`${G}/${String(k).padStart(5,'0')}.jpg`,type:'jpeg',quality:93})}
await b.close()})();
