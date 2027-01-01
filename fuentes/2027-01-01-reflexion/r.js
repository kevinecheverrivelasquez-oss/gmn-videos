const {chromium}=require('playwright'),fs=require('fs');const [,,mode,a,b]=process.argv;
(async()=>{const br=await chromium.launch({args:['--allow-file-access-from-files']}),p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/s.html');await p.evaluate(j=>init(j),JSON.parse(fs.readFileSync('t.json')));
const sv=async(t,f)=>fs.writeFileSync(f,Buffer.from((await p.evaluate(t=>shot(t),t)).split(',')[1],'base64'));
if(mode=='s'){let i=0;for(const t of a.split(','))await sv(+t,`st/${String(i++).padStart(2,'0')}.jpg`)}
else for(let f=+a;f<+b;f++)await sv(f/30,`fr/${String(f).padStart(5,'0')}.jpg`);
await br.close()})()
