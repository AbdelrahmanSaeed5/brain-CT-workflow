const {chromium}=require('playwright');
const fs=require('fs');const path=require('path');
(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true});try{
 const page=await browser.newPage();await page.goto('about:blank');
 await page.addScriptTag({url:'https://cdn.jsdelivr.net/npm/mermaid@11.12.0/dist/mermaid.min.js'});
 await page.evaluate(()=>mermaid.initialize({startOnLoad:false,securityLevel:'strict'}));
 const dir='docs/design';
 const inputs=fs.readdirSync(dir+'/diagrams').filter(n=>n.endsWith('.mmd')).map(n=>({name:n,code:fs.readFileSync(dir+'/diagrams/'+n,'utf8')}));
 const erd=fs.readFileSync(dir+'/database-erd.md','utf8').match(/```mermaid\n([\s\S]*?)```/)[1];inputs.push({name:'database-erd.md',code:erd});
 for(const source of inputs){await page.evaluate(async s=>{await mermaid.parse(s.code)},source);console.log('PARSED '+source.name)}
 const result=JSON.parse(fs.readFileSync(dir+'/validation.json','utf8'));result.mermaid_parser={version:'11.12.0',sources:inputs.length,status:'passed'};fs.writeFileSync(dir+'/validation.json',JSON.stringify(result,null,2));
}finally{await browser.close();}})().catch(e=>{console.error(e);process.exit(1)});
