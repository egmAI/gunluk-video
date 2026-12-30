// Kart ve damga görsellerini saydam PNG olarak çizer.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');(async()=>{
const G=process.argv[2],l=JSON.parse(fs.readFileSync(G+'/kart.json')),b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:900}});
await p.goto('file://'+path.join(__dirname,'sablon/kart.html'));
for(const [i,o] of l.entries()){await p.evaluate(o=>kart(o),o);await p.evaluate(()=>document.fonts.ready);await p.locator('#k').screenshot({path:`${G}/kart${i}.png`,omitBackground:true})}
await b.close()})();
