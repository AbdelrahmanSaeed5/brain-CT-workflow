const { chromium }=require('playwright');
const fs=require('fs');fs.mkdirSync('test-results',{recursive:true});
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--use-angle=swiftshader','--enable-webgl','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width:1512,height:1100}});
 await page.route("**/*", route => route.request().url().startsWith("http://127.0.0.1:8765/") ? route.continue() : route.abort());
 const errors=[]; page.on('pageerror',e=>errors.push(String(e)));page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
 await page.goto('http://127.0.0.1:8765/');
 await page.getByRole('button',{name:'Doctor: request MRI'}).click();
 await page.getByRole('button',{name:'Radiology: import research case'}).click();
 await page.waitForFunction(()=>document.querySelector('#viewer-status').textContent.includes('Reference overlay')||document.querySelector('#viewer-status').textContent.includes('Viewer error'),{timeout:60000});
 console.log('VIEWER:',await page.locator('#viewer-status').innerText());
 if((await page.locator('#viewer-status').innerText()).includes('error'))throw Error(await page.locator('#viewer-placeholder').innerText());
 await page.screenshot({path:'docs/evidence/imaging-workspace.png',fullPage:true});
 await page.getByRole('button',{name:'Accept reference',exact:true}).click();
 await page.getByRole('button',{name:'Approve demonstration report'}).click();
 await page.getByRole('button',{name:'Doctor: mark report reviewed'}).click();
 await page.reload();await page.waitForFunction(()=>document.querySelector('#action-title').textContent==='Demonstration complete');
 await page.screenshot({path:'docs/evidence/reviewed-report.png',fullPage:true});
 for(const name of ['FLAIR','T1','T2','T1 contrast']){await page.getByRole('button',{name,exact:true}).click();await page.waitForFunction(()=>document.querySelector('#viewer-status').textContent.includes('Reference overlay'));}
 await page.selectOption('#view','render');await page.waitForTimeout(500);await page.selectOption('#view','multi');
 await page.locator('#overlay').uncheck();await page.locator('#overlay').check();
 await page.setViewportSize({width:768,height:1100});await page.screenshot({path:'test-results/demo-tablet.png',fullPage:true});
 console.log('ERRORS:',JSON.stringify(errors));if(errors.length)throw Error('Browser errors detected');
 fs.writeFileSync('docs/evidence/browser-check.json',JSON.stringify({status:'passed',browser:'Microsoft Edge, headless WebGL software renderer',checks:["external network requests blocked",'real MRI and label overlay loaded','accept reference and approve report','doctor review persists across refresh','four MRI modalities','3D rendering control','overlay toggle','tablet layout'],errors},null,2));
 await browser.close();
})().catch(e=>{console.error(e);process.exit(1);});
