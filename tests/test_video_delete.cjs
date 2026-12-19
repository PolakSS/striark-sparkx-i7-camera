// Synthetic DOM, WebSocket, and HTTP responses. No real printer or firmware needed.
const assert=require("node:assert/strict");
const {readFileSync}=require("node:fs");
const {join}=require("node:path");
const vm=require("node:vm");
const source=readFileSync(join(__dirname,"../src/camera.html"),"utf8");
const videoDir="/mnt/UDISK/creality/userdata/delay_image/video/";
const coverDir="/mnt/UDISK/creality/userdata/delay_image/cover/";
const movie={id:123,video:videoDir+"123.mp4",cover:coverDir+"123.png",printId:"local-test",videoname:"123.mp4",gcodename:"Synthetic.gcode"};
const validTarget={file:movie.video,printId:movie.printId,videoUrl:"/striark-media/video/123.mp4",coverUrl:"/striark-media/cover/123.png"};
function setup(enabled) {
    class El {
        constructor(){this.children=[];this.dataset={};this.attrs={};this.hidden=false;this.disabled=false;this.isConnected=true;this.scrollTop=0;}
        append(...children){this.children.push(...children);}
        replaceChildren(...children){this.children=children;}
        setAttribute(k,v){this.attrs[k]=String(v);}
        removeAttribute(k){delete this.attrs[k];}
        querySelectorAll(selector){return this.children.flatMap(x=>typeof x==="object" ? [...((x.className||"").split(" ").includes(selector.slice(1))?[x]:[]),...x.querySelectorAll(selector)]:[]);}
        addEventListener(){} focus(){} pause(){} load(){} play(){return Promise.resolve();}
    }
    const nodes={};for(const [,id] of source.matchAll(/id="([\w-]+)"/g)) nodes[id]=new El();
    nodes.remoteVideos=new El();
    for(const id of ["gallery","movieView","deleteConfirm","deleteStatus"]) nodes[id].hidden=true;
    const sent=[], requests=[];
    let socket, idle=true, head=404, timerId=0;
    const fakeTimers=new Map();
    class WS{
        static OPEN=1;
        constructor(){socket=this;this.readyState=1;}
        send(raw){sent.push(JSON.parse(raw));}
        close(){this.readyState=3;}
    }
    const context=vm.createContext({
        console, URLSearchParams, location:{search:"?lang=en",hostname:"camera.test",href:"http://camera.test/"},
        navigator:{language:"en"}, localStorage:{getItem:()=>null,setItem:()=>{}},
        document:{documentElement:{},getElementById:id=>nodes[id],createElement:()=>new El(),createDocumentFragment:()=>new El()},
        WebSocket:WS, addEventListener:()=>{},
        setTimeout:(f)=>{fakeTimers.set(++timerId,f);return timerId;},
        clearTimeout:id=>fakeTimers.delete(id),
        setInterval:()=>0,clearInterval:()=>{},
        fetch:async (url,opts)=>{
            requests.push({url,method:opts?.method});
            if(url.startsWith("/printer/objects/query"))return {ok:true,json:async()=>({result:{status:{
                print_stats:{state:idle?"standby":"printing"},virtual_sdcard:{is_active:!idle},idle_timeout:{state:idle?"Idle":"Printing"}
            }}})};
            return {status:head};
        }
    });
    let script=source.match(/<script>([\s\S]*?)<\/script>/)[1];
    if(enabled)script=script.replace("const VIDEO_DELETE_VERIFIED = false;","const VIDEO_DELETE_VERIFIED = true;");
    script=script.replace(/\}\)\(\);\s*$/, `globalThis.test={deleteTarget,canDeleteNow,targetStillListed,requestDelete,cancelDelete,confirmDeletion,verifyDeletion,scheduleDeleteCheck,onPayload,poll,media,caption,getOperation:()=>deletePending};})();`);
    vm.runInContext(script,context);
    socket.onopen();
    nodes.gallery.hidden=false;
    context.test.onPayload({elapseVideoList:[movie]});
    return {t:context.test,nodes,sent,requests,setIdle:v=>idle=v,setHead:v=>head=v};
}
const clone=x=>JSON.parse(JSON.stringify(x));
const mutations=x=>x.sent.filter(x=>x.method==="set"&&x.params.ctrlVideoFiles);
(async()=>{
    const unknown=setup(false); await unknown.t.poll();
    assert.equal(unknown.t.canDeleteNow(),false);
    unknown.t.requestDelete(movie,unknown.nodes.gallery);
    assert.equal(unknown.nodes.deleteConfirm.hidden,true);
    assert.equal(mutations(unknown).length,0);

    const env=setup(true);await env.t.poll();
    assert.deepEqual(clone(env.t.deleteTarget(movie)),validTarget);
    assert.equal(env.t.deleteTarget({...movie,video:"/etc/passwd"}),null);
    assert.equal(env.t.deleteTarget({...movie,video:videoDir+"../123.mp4"}),null);
    assert.equal(env.t.deleteTarget({...movie,video:movie.video+"\n"}),null);
    assert.equal(env.t.deleteTarget({...movie,cover:"/etc/passwd"}),null);
    assert.equal(env.t.deleteTarget({...movie,printId:"bad\n"}),null);
    assert.equal(env.t.deleteTarget({...movie,video:"123.mp4"}),null);
    assert.equal(env.t.media({...movie,videoname:"Renamed.mp4"},"video"),validTarget.videoUrl);
    assert.equal(env.t.caption({...movie,videoname:"Renamed.mp4"}),"Renamed");
    env.t.onPayload({elapseVideoList:[movie,movie]});
    assert.equal(env.t.targetStillListed(validTarget),false);
    env.t.onPayload({elapseVideoList:[movie]});

    env.t.requestDelete(movie,env.nodes.gallery);
    assert.equal(env.nodes.deleteConfirm.hidden,false);
    env.t.cancelDelete();await env.t.confirmDeletion();
    assert.equal(mutations(env).length,0);
    env.t.requestDelete(movie,env.nodes.gallery);
    env.setIdle(false);
    await env.t.confirmDeletion();
    assert.equal(mutations(env).length,0,"Refuse if print started after confirmation opened");

    env.setIdle(true);await env.t.poll();env.t.onPayload({elapseVideoList:[movie]});
    env.t.requestDelete(movie,env.nodes.gallery);
    await env.t.confirmDeletion();
    assert.deepEqual(mutations(env),[{method:"set",params:{ctrlVideoFiles:{cmd:"remove",printId:movie.printId,file:movie.video}}}]);
    assert.equal(env.t.canDeleteNow(),false);
    assert.equal(env.nodes.deleteStatus.textContent,"Checking and deleting…");
    env.setHead(200);
    env.t.onPayload({elapseVideoList:[]});
    await new Promise(resolve=>setImmediate(resolve));
    assert.notEqual(env.t.getOperation(),null,"Missing catalog record alone is not success");
    env.setHead(404);
    env.t.onPayload({elapseVideoList:[]});
    await new Promise(resolve=>setImmediate(resolve));
    assert.equal(env.t.getOperation(),null);
    assert.equal(env.nodes.deleteStatus.textContent,"Time-lapse deleted.");
    assert.equal(mutations(env).length,1);
    assert.ok(env.requests.some(r=>r.method==="HEAD"&&r.url.startsWith(validTarget.coverUrl+"?")));
    const slow=setup(true);await slow.t.poll();slow.t.requestDelete(movie,slow.nodes.gallery);await slow.t.confirmDeletion();
    const op=slow.t.getOperation();op.deadline=0;slow.t.scheduleDeleteCheck(op);
    assert.equal(slow.t.getOperation(),null);
    assert.equal(slow.t.canDeleteNow(),false,"Require a refreshed list after an unconfirmed deletion");
    assert.match(slow.nodes.deleteStatus.textContent,/could not be verified/);
    assert.equal(mutations(slow).length,1);
    console.log("Native deletion: fingerprint gating, exact paths, confirmation, live idle check, single mutation, file/catalog verification and timeout passed.");
})().catch(e=>{console.error(e);process.exitCode=1;});
