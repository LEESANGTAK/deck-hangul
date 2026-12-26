import assert from "node:assert/strict";
import {setImmediate as flush} from "node:timers/promises";

const noop=()=>{};
globalThis.SP_REACT={};
globalThis.SP_JSX={jsx:noop};
globalThis.DFL={Router:{},findModuleChild:noop,staticClasses:{}};
for(const mode of ["success","failed","deferred","rejected","unsupported","already","disabled","current"]){
 const timers=new Map(), reloads=[];
 const register=(fn,ms)=>{timers.set(ms,fn);return ms};
 const clear=ms=>timers.delete(ms);
 const calls=[];
 const api={
  _version:3,addEventListener:noop,removeEventListener:noop,
  routerHook:{addGlobalComponent:noop,removeGlobalComponent:noop},
  callable:name=>async()=>{
   calls.push(name);
   if(name==="status")return {auto:mode!=="disabled",updated:mode==="already"};
   if(name==="check_update")return mode!=="current";
   if(name==="apply_update"){
    if(mode==="deferred")DFL.Router.MainRunningApp={appid:123};
    return mode!=="failed";
   }
  }
 };
 globalThis.window={
  __DECKY_SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED_deckyLoaderAPIInit:{connect:()=>api},
  setInterval:register,setTimeout:register,clearTimeout:clear,clearInterval:clear,
  DeckyBackend:mode==="unsupported"?undefined:{callable:route=>async name=>{
    reloads.push([route,name]);
    if(mode==="rejected")throw Error("Rejected");
  }}
 };
 const plugin=(await import("./dist/index.js?test="+mode)).default();
 timers.get(10000)();
 await flush();
 if(mode==="deferred"){
  assert.equal(reloads.length,0);
  DFL.Router.MainRunningApp=undefined;
 }
 timers.get(60000)();
 await flush();
 timers.get(60000)();
 await flush();
 const expected=["success","deferred","rejected","already"].includes(mode);
 assert.deepEqual(reloads,expected?[["loader/reload_plugin","Deck Hangul"]]:[],mode);
 if(mode==="success")assert.deepEqual(calls,["status","check_update","apply_update"]);
 if(mode==="rejected")assert.equal(timers.has(20000),false);
 plugin.onDismount();
 assert.equal(timers.size,0);
 console.log(mode,"PASS");
}
