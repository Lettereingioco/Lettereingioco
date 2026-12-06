// Genera giochi/<slug>/scheda.pdf da scheda.html. Uso: node _strumenti/pdf_schede.js
const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path');
(async()=>{const radice=path.resolve(__dirname,'..'); const b=await chromium.launch(); const p=await b.newPage();
 for(const d of fs.readdirSync(path.join(radice,'giochi'))){const f=path.join(radice,'giochi',d,'scheda.html'); if(!fs.existsSync(f)) continue;
  await p.goto('file://'+f); await p.evaluate(()=>document.fonts.ready);
  await p.pdf({path:path.join(radice,'giochi',d,'scheda.pdf'),format:'A4',printBackground:true,preferCSSPageSize:true});
  console.log(d);}
 await b.close();})();
