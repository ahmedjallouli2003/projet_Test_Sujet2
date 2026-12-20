const path=require('node:path');
const {chromium}=require(path.join(process.env.USERPROFILE,'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright'));
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions']});
 try {
  const page=await browser.newPage({viewport:{width:1520,height:950},deviceScaleFactor:1});
  await page.goto('http://127.0.0.1:18873/',{waitUntil:'domcontentloaded'});
  await page.getByText('Baseline Code Coverage',{exact:true}).waitFor({timeout:25000});
  await page.locator('[data-testid="stPlotlyChart"]').first().waitFor({timeout:10000});
  await page.evaluate(()=>document.fonts.ready);
  await page.screenshot({path:path.join(__dirname,'smartorder-overview.png'),clip:{x:0,y:60,width:1500,height:835}});
 } finally {await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1});
