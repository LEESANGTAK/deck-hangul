import {ButtonItem, PanelSection, PanelSectionRow, Router, staticClasses} from "@decky/ui";
import {callable,definePlugin,routerHook,addEventListener,removeEventListener} from "@decky/api";
import {useEffect,useState} from "react";
import {FaLanguage} from "react-icons/fa";
import {CompositionRequest, UIComposition,useUIComposition} from "./Composition";

type Box=[number,number,number,number,string];
type State={ja:boolean,version:string,auto:boolean,checking:boolean,updated:boolean,update:string,ready:boolean,busy:boolean,message:string,gst:boolean};
const status=callable<[],State>("status"), install=callable<[],State>("install");
const scan=callable<[string,boolean],{boxes?:Box[],error?:string}>("scan");
const checkUpdate=callable<[boolean],boolean>("check_update");
const applyUpdate=callable<[],boolean>("apply_update");
const setAuto=callable<[boolean],State>("set_auto");
let updateBusy=false, due=0, mounted=false;
function idle(){return mounted&&!active&&!busy&&!Router.MainRunningApp?.appid}
let reloadPending=false, reloadSent=false, reloadHint="", reloadTimeout=0;
function reloadIfIdle(){
 if(!reloadPending||reloadSent||!idle())return;
 reloadSent=true;
 reloadHint="업데이트 설치 완료 · Deck Hangul 다시 로드 중";
 redraw();
 const fallback=()=>{
  if(!mounted)return;
  window.clearTimeout(reloadTimeout);
  reloadHint="설치 완료 · Decky 설정 → 플러그인 → Deck Hangul → 다시 로드를 선택하세요.";
  redraw();
 };
 // Decky's plugin list uses this internal route. Its reply only acknowledges queuing.
 try{
  const backend=(window as any).DeckyBackend;
  if(typeof backend?.callable!=="function"){fallback();return}
  reloadTimeout=window.setTimeout(fallback,20000);
  void Promise.resolve(backend.callable("loader/reload_plugin")("Deck Hangul")).catch(fallback);
 }catch{fallback()}
}
async function update(manual=false){
 if(reloadPending){reloadIfIdle();return}
 if(updateBusy||!idle()||(!manual&&Date.now()<due))return;
 updateBusy=true;
 try{
  const s=await status();
  if(!mounted||s.busy)return;
  if(s.updated){reloadPending=true;reloadIfIdle();return}
  if(!manual&&!s.auto)return;
  due=Date.now()+60*60*1000;
  if(await checkUpdate(manual)){
   if(!idle()){due=0;return}
   if(await applyUpdate()){
    reloadPending=true;
    reloadIfIdle();
   }
  }
 }catch(e){console.warn("Deck Hangul update",e)}
 finally{updateBusy=false}
}
const prepareJapanese=callable<[],State>("prepare_japanese");
const languages=[["eng_Latn","영어"],["jpn_Jpan","일본어"],["zho_Hans","중국어 간체"]];
const stop=callable("stop");
let active=false, bottom=false, language=0, busy=false, delay=2, next=0, generation=0;
let boxes:Box[]=[],hidden=false,notice="",game="";
const listeners=new Set<()=>void>();
function redraw(){listeners.forEach(fn=>fn())}
function useRefresh(){
 const [,set]=useState(0);
 useEffect(()=>{const fn=()=>set(x=>x+1);listeners.add(fn);return ()=>{listeners.delete(fn)}},[]);
}
function menu(){
 return Boolean((window as any).SteamUIStore?.m_WindowStore?.GamepadUIMainWindowInstance?.m_MenuStore?.m_eOpenSideMenu);
}
function halt(msg=""){
 generation++;active=false;boxes=[];notice=msg;redraw();void stop().catch(()=>{});
}
async function tick(){
 if(!active)return;
 const id=String(Router.MainRunningApp?.appid??"");
 if(!id||id!==game){halt("게임 종료 또는 전환으로 중지됨");return}
 if(menu()){if(!hidden){hidden=true;redraw()}return}
 if(busy||Date.now()<next)return;
 const token=generation;
 busy=true;hidden=true;redraw();
 try{
  await new Promise(r=>setTimeout(r,130));
  if(token!==generation||menu())return;
  const out=await scan(languages[language][0],bottom);
  if(token!==generation)return;
  if(out.error){halt(out.error);return}
  boxes=out.boxes||[];notice="최근 인식 "+boxes.length+"줄";
  hidden=menu();next=Date.now()+delay*1000;redraw();
 }catch(e){if(token===generation)halt(String(e))}
 finally{busy=false}
}
function Hud(){
 useRefresh();
 if(!active||hidden||!boxes.length||typeof useUIComposition!=="function")return null;
 return <><CompositionRequest level={UIComposition.Notification}/>
 <div style={{position:"fixed",inset:0,zIndex:8002,pointerEvents:"none"}}>
 {boxes.map(([x,y,w,h,t],i)=><div key={i} style={{
 position:"absolute",left:x/12.8+"%",top:y/8+"%",width:w/12.8+"%",height:h/8+"%",
 background:"#101823",color:"#fff",boxShadow:"0 0 0 2px #101823",display:"flex",
 alignItems:"center",justifyContent:"center",fontWeight:600,
 fontSize:Math.max(9,Math.min(h*0.78,w/Math.max(1,t.length),34))/8+"vh",
 whiteSpace:"nowrap",overflow:"hidden",lineHeight:1.1}}>{t}</div>)}
 </div></>
}
function Panel(){
 useRefresh();
 const [s,set]=useState<State>();
 const [err,error]=useState("");
 useEffect(()=>{
  const refresh=()=>status().then(set).catch(e=>error(String(e)));
  refresh();const timer=window.setInterval(refresh,1800);
  return ()=>window.clearInterval(timer)
 },[]);
 const btn=(text:string,action:()=>void)=><PanelSectionRow><ButtonItem layout="below" onClick={action}>{text}</ButtonItem></PanelSectionRow>;
 return <PanelSection title="한국어 화면 번역">
 <PanelSectionRow><div style={{fontSize:14,lineHeight:1.5,overflowWrap:"anywhere",color:"#aadce9"}}>
 {err||(!s?"엔진 확인 중":!s.gst?"GStreamer 실행 도구 없음":!useUIComposition?"Steam 오버레이 연동 실패":!s.ready||s.busy?s.message||"첫 설치는 인터넷 연결이 필요합니다.":notice||"오프라인 엔진 준비 완료")}</div></PanelSectionRow>
 {s&&!s.ready&&!s.busy&&s.gst&&btn("무료 엔진 설치",()=>{install().then(set).catch(e=>error(String(e)))})}
 {s?.ready&&s.gst&&typeof useUIComposition==="function"&&<>
 {language===1&&!s.ja&&!s.busy&&<>
 <PanelSectionRow>{s.message.includes("실패")?s.message:"일본어 인식 모델이 필요합니다."}</PanelSectionRow>
 {btn("일본어 모델 받기 · 9.8 MB",()=>{prepareJapanese().then(set).catch(e=>error(String(e)))})}
 </>}
 {!s.busy&&(language!==1||s.ja)&&btn(active?"번역 중지":"번역 시작",()=>{
 if(active){halt();return}
 game=String(Router.MainRunningApp?.appid??"");
 if(!game){notice="먼저 게임을 실행하세요";redraw();return}
 active=true;hidden=true;notice="메뉴를 닫으면 번역합니다";next=Date.now()+1200;redraw()
 })}
 {!active&&<>
 {btn(languages[language][1]+" → 한국어",()=>{
    language=(language+1)%languages.length;notice="";redraw();
    if(language===1&&!s.ja&&!s.busy)prepareJapanese().then(set).catch(e=>error(String(e)));
 })}
 {btn(bottom?"범위 · 하단 40%":"범위 · 화면 전체",()=>{bottom=!bottom;redraw()})}
 {btn("갱신 대기 · "+delay+"초",()=>{delay=delay===4?1:delay*2;redraw()})}
 </>}
 </>}
 {s&&<>
 <PanelSectionRow><div style={{fontSize:14,color:"#aadce9",overflowWrap:"anywhere"}}>v{s.version} · {reloadHint||s.update||"게임 종료 후 업데이트 확인"}</div></PanelSectionRow>
 {!s.updated&&<>
 {btn("자동 업데이트 · "+(s.auto?"켜짐":"꺼짐"),()=>{setAuto(!s.auto).then(v=>{set(v);due=0}).catch(e=>error(String(e)))})}
 {!s.checking&&!s.busy&&idle()&&btn("지금 업데이트 확인",()=>{void update(true)})}
 </>}
 </>}
 </PanelSection>
}
export default definePlugin(()=>{
 mounted=true;due=0;reloadSent=false;reloadPending=false;reloadHint="";
 const updates=window.setInterval(()=>void update(),60000);
 const startup=window.setTimeout(()=>void update(),10000);
 const listener=addEventListener("dh_frame",()=>{hidden=menu();redraw()});
 routerHook.addGlobalComponent("DeckHangulHud",()=> <Hud/>);
 const timer=window.setInterval(tick,200);
 return {name:"Deck Hangul",titleView:<div className={staticClasses.Title}>Deck Hangul</div>,
 icon:<FaLanguage/>,content:<Panel/>,onDismount(){
 mounted=false;window.clearTimeout(reloadTimeout);window.clearTimeout(startup);window.clearInterval(updates);window.clearInterval(timer);removeEventListener("dh_frame",listener);
 if(!reloadSent)halt();
 routerHook.removeGlobalComponent("DeckHangulHud")
 }}
});
