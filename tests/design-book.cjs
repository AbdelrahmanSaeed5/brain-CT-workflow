const {chromium}=require('playwright');
const {pathToFileURL}=require('url');const path=require('path');const fs=require('fs');fs.mkdirSync('test-results',{recursive:true});
(async()=>{
const browser=await chromium.launch({channel:'msedge',headless:true});
try{
 const page=await browser.newPage({viewport:{width:1600,height:1100}});const errors=[];
 page.on('pageerror',error=>errors.push(String(error)));
 await page.route('**/*',r=>r.request().url().startsWith('file:')?r.continue():r.abort());
 await page.goto(pathToFileURL(path.resolve('docs/design/index.html')).href);
 if(await page.locator('.board').count()!==12)throw Error('Expected 12 boards');
 for(let i=0;i<12;i++){
  await page.locator(`.nav-item[data-page="${i}"]`).click();
  const board=page.locator(`.board[data-board="${i}"]`);if(!await board.isVisible())throw Error('Navigation failed');
 }
 await page.locator('[data-page="0"]').click();await page.getByRole('button',{name:'Next diagram'}).click();
 if(!(await page.locator('#board-title').innerText()).includes('Container'))throw Error('Next control failed');
 await page.keyboard.press('ArrowRight');if(!(await page.locator('#board-title').innerText()).includes('Clinical'))throw Error('Keyboard navigation failed');
 await page.getByRole('button',{name:'Zoom in'}).click();if(await page.locator('.board:not([hidden])').evaluate(e=>parseFloat(e.style.width))<=100)throw Error('Zoom failed');
 await page.getByRole('button',{name:'Fit',exact:true}).click();
 await page.locator('#search').fill('report');if(await page.locator('.nav-item:visible').count()!==1)throw Error('Search failed');
 await page.locator('#search').fill('');
 await page.screenshot({path:'test-results/design-book-desktop.png',fullPage:true});
 await page.setViewportSize({width:768,height:1000});await page.selectOption('#mobile-select','11');
 if(!(await page.locator('#board-title').innerText()).includes('Report approval'))throw Error('Tablet selection failed');
 await page.screenshot({path:'test-results/design-book-tablet.png',fullPage:true});
 if(errors.length)throw Error(errors.join('\n'));
 const result={status:'passed',boards:12,external_network:'blocked',checks:['all 12 navigation entries','next button','keyboard arrows','zoom and fit','search filter','tablet selector'],browser_errors:errors};
 fs.writeFileSync('docs/design/validation.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
}finally{await browser.close();}
})().catch(error=>{console.error(error);process.exit(1)});
