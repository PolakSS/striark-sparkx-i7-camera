// Optional browser regression: npm install --no-save playwright && npx playwright install chromium
// Run: node tests/test_gallery_browser.cjs
// Entirely synthetic: no printer, credentials, or real files.
const assert = require("node:assert/strict");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const {chromium} = require("playwright");

(async () => {
    const browser = await chromium.launch({headless:true, ...(process.env.CHROMIUM_EXECUTABLE ? {executablePath:process.env.CHROMIUM_EXECUTABLE}: {})});
    try {
        const page = await browser.newPage({viewport:{width:680,height:380}});
        const errors = [];
        page.on("pageerror", err=>errors.push(err.message));
        const html = '<!doctype html><html><head><meta charset="utf-8"></head><body><video id="remoteVideos"></video>'+readFileSync(join(__dirname,"../src/camera.html"),"utf8")+'</body></html>';
        await page.route("http://camera.test/**", async route=>{
            const url=new URL(route.request().url());
            if(url.pathname==="/") return route.fulfill({contentType:"text/html; charset=utf-8",body:html});
            if(url.pathname==="/printer/objects/query") return route.fulfill({json:{result:{status:{print_stats:{state:"standby"},virtual_sdcard:{is_active:false},idle_timeout:{state:"Idle"}}}}});
            return route.fulfill({status:404,body:""});
        });
        await page.addInitScript(() => {
            window.syntheticCount=14;
            window.syntheticRows=()=>Array.from({length:window.syntheticCount},(_,i)=>({
                id:10000+i, starttime:10000+i, videoname:(10000+i)+".mp4",
                gcodename:"Synthetic long model name "+String(i+1).padStart(3,"0")+".gcode",
                duration:10+i, dateTime:"2026-01-01 10:00:00",size:1048576
            }));
            class SyntheticSocket {
                static OPEN=1;
                constructor(){this.readyState=1;setTimeout(()=>this.onopen?.(),0);}
                send(text){
                    const data=JSON.parse(text);
                    if(data.params.reqElapseVideoList) setTimeout(()=>this.onmessage?.({data:JSON.stringify({elapseVideoList:window.syntheticRows()})}),0);
                }
                close(){this.readyState=3;}
            }
            window.WebSocket=SyntheticSocket;
        });
        await page.goto("http://camera.test/?lang=ru");
        await page.locator("#galleryButton").click();
        await page.waitForFunction(()=>document.querySelectorAll(".movieCard").length===14);
        assert.equal(await page.locator("#galleryTitle").textContent(),"Таймлапсы · 14");
        async function checkLayout(expectedCount) {
            const geometry=await page.evaluate(()=>{
                const list=document.querySelector("#galleryList");
                const cards=[...list.querySelectorAll(".movieCard")];
                const separated=cards.every(c=>{
                    const b=c.getBoundingClientRect(), n=c.querySelector(".movieName").getBoundingClientRect(), m=c.querySelector(".movieMeta").getBoundingClientRect();
                    return n.height>0&&m.height>0&&n.bottom<=b.bottom+1&&m.bottom<=b.bottom+1;
                });
                return {count:cards.length, scroll:list.scrollHeight>list.clientHeight, separated, horizontal:list.scrollWidth>list.clientWidth};
            });
            assert.equal(geometry.count,expectedCount);
            assert.equal(geometry.separated,true,"Card metadata must not be clipped");
            assert.equal(geometry.scroll,true,"Large galleries must scroll");
            assert.equal(geometry.horizontal,false,"No horizontal overflow");
        }
        await checkLayout(14);
        await page.locator("#galleryList").evaluate(el=>{el.scrollTop=el.scrollHeight});
        assert.equal(await page.locator(".movieCard").last().isVisible(),true);
        await page.locator("#listMode").click();
        assert.equal(await page.locator("#galleryList").getAttribute("data-mode"),"list");
        await checkLayout(14);
        await page.locator(".movieName").first().click();
        assert.equal(await page.locator("#movieView").isVisible(),true);
        assert.match(await page.locator("#movieDownload").getAttribute("href"),/10013\.mp4$/);
        await page.locator("#backMovie").click();
        assert.equal(await page.locator("#listMode").getAttribute("aria-pressed"),"true");
        await page.reload();
        await page.locator("#galleryButton").click();
        await page.waitForFunction(()=>document.querySelectorAll(".movieCard").length===14);
        assert.equal(await page.locator("#galleryList").getAttribute("data-mode"),"list");
        await page.evaluate(()=>window.syntheticCount=120);
        await page.locator("#refreshGallery").click();
        await page.waitForFunction(()=>document.querySelectorAll(".movieCard").length===120);
        await checkLayout(120);
        await page.locator("#gridMode").click();
        await checkLayout(120);
        await page.setViewportSize({width:300,height:260});
        await checkLayout(120);
        await page.locator("#listMode").click();
        await checkLayout(120);
        for(const lang of ["en","es"]){
            await page.goto("http://camera.test/?lang="+lang);
            await page.locator("#galleryButton").click();
            await page.waitForFunction(()=>document.querySelectorAll(".movieCard").length===14);
            assert.equal(await page.locator("#listMode").getAttribute("title"),lang==="en"?"List":"Lista");
            await checkLayout(14);
        }
        assert.deepEqual(errors,[]);
        console.log("Gallery browser tests passed: 14/120 files, grid/list, compact layout, persistence, playback link and 3 languages.");
    } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1;});
