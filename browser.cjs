// Local QA with Playwright, Google Chrome and @ffmpeg-installer/ffmpeg.
const {chromium}=require('playwright'),fs=require('node:fs'),assert=require('node:assert/strict')
;(async()=>{
const browser=await chromium.launch({channel:'chrome'})
try{
 const page=await browser.newPage({viewport:{width:1440,height:1080},reducedMotion:'reduce'})
 page.setDefaultTimeout(25000)
 const live=process.argv[2]
 await page.goto(live||'http://127.0.0.1:8523')
 const text=s=>page.getByText(s,{exact:false}).first()
 const click=async name=>page.getByRole('button',{name,exact:true}).click()
 const tab=async name=>page.getByRole('tab',{name,exact:true}).click()
 const wait=async s=>{await text(s).waitFor();await page.waitForTimeout(650)}
 const frames=[]
 async function capture(name){
  await page.waitForTimeout(450)
  if(!live){await page.screenshot({path:name+'.png'});frames.push(name)}
  console.log(name,await page.locator('[data-testid=stMetricValue]').allTextContents())
 }
 await wait('Starting schedule')
 await capture('baseline')
 await click('Optimize schedule')
 await wait('Review only')
 await capture('proposal')
 await tab('Compare')
 await capture('comparison')
 await tab('Timeline')
 await click('Approve changes')
 await text('Review only').waitFor({state:'hidden'})
 await wait('Patient optimization')
 await click('Simulate scanner outage')
 await wait('Scanner offline')
 await tab('Compare')
 await capture('disruption')
 await click('Approve changes')
 await text('Review only').waitFor({state:'hidden'})
 await wait('Outage repair'); await tab('Validation')
 await wait('0 violations')
 await capture('validation')
 await tab('Resources')
 await capture('resources')
 await tab('Study results')
 await capture('research')
 await tab('Export')
 const downloads=[]
 for(const label of ['Download CSV','Printable schedule']){
  const result=page.waitForEvent('download')
  await click(label)
  const dl=await result
  downloads.push(fs.readFileSync(await dl.path(),'utf8'))
 }
 const rows=downloads[0].trim().split(/\r?\n/).slice(1)
 assert.equal(rows.length,24)
 assert.equal((downloads[1].match(/<tr>/g)||[]).length,24)
 for(const row of rows)assert.ok(downloads[1].replace(/\s+/g,' ').includes(row.split(',').map(v=>'<td>'+v+'</td>').join(' ')))
 console.log('24 CSV rows match printable output')
 if(!live){
 const ff=require('@ffmpeg-installer/ffmpeg').path
 const buf=Buffer.concat(frames.flatMap(n=>Array(5).fill(fs.readFileSync(n+'.png'))))
 const out=require('node:child_process').spawnSync(ff,['-y','-loglevel','error','-f','image2pipe','-framerate','1','-vcodec','png','-i','-','-vf','scale=1152:864','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart','walkthrough.mp4'],{input:buf})
 assert.equal(out.status,0,out.stderr.toString())
 }
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

