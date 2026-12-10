(function(){
  "use strict";
  const frame=document.getElementById("engine");
  const loading=document.getElementById("loading");
  const error=document.getElementById("error");
  const ui=document.getElementById("touch-ui");
  let doc=null,win=null;
  frame.addEventListener("load",()=>{loading.style.opacity="0";setTimeout(()=>loading.remove(),600);try{win=frame.contentWindow;doc=frame.contentDocument; if(!doc)throw new Error("WebView frame inaccessible");}catch(e){error.hidden=false;}});
  frame.addEventListener("error",()=>{error.hidden=false;});
  function target(){return doc&& (doc.querySelector("canvas")||doc.body);}
  function key(code,down){if(!win||!doc)return;const el=target();if(!el)return;const keyName=code===" "?" ":code==="CTRL"?"Control":code==="SHIFT"?"Shift":code;const keyCode=keyName===" " ?32:keyName==="Control"?17:keyName==="Shift"?16:keyName.length===1?keyName.toUpperCase().charCodeAt(0):0;const ev=new win.KeyboardEvent(down?"keydown":"keyup",{key:keyName,code:keyName===" "?"Space":keyName==="Control"?"ControlLeft":keyName==="Shift"?"ShiftLeft":"Key"+keyName.toUpperCase(),keyCode,which:keyCode,bubbles:true,cancelable:true});el.dispatchEvent(ev);};
  function mouseButton(button,down){if(!win||!doc)return;const el=target();if(!el)return;const r=el.getBoundingClientRect();el.dispatchEvent(new win.MouseEvent(down?"mousedown":"mouseup",{bubbles:true,cancelable:true,button,buttons:down?1:0,clientX:r.left+r.width*.75,clientY:r.top+r.height*.5}));}
  document.querySelectorAll("[data-key],[data-mouse]").forEach(btn=>{
    const k=btn.dataset.key, mouse=btn.dataset.mouse;
    btn.addEventListener("pointerdown",e=>{e.preventDefault();btn.setPointerCapture(e.pointerId);if(mouse!==undefined)mouseButton(Number(mouse),true);else key(k,true);});
    ["pointerup","pointercancel","lostpointercapture"].forEach(type=>btn.addEventListener(type,()=>{if(mouse!==undefined)mouseButton(Number(mouse),false);else key(k,false);}));
  });
  const zone=document.getElementById("stick-zone"),base=document.getElementById("stick-base"),knob=document.getElementById("stick-knob");
  const held=new Set();let stickId=null;
  const directions={up:"w",down:"s",left:"a",right:"d"};
  function setDirection(name,on){const k=directions[name];if(on&&!held.has(k)){held.add(k);key(k,true);}else if(!on&&held.has(k)){held.delete(k);key(k,false);}}
  function moveStick(e){const r=base.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2,dx=e.clientX-cx,dy=e.clientY-cy,max=r.width*.34,len=Math.hypot(dx,dy)||1,m=Math.min(1,max/len),x=dx*m,y=dy*m;knob.style.left=(50+x/r.width*100)+"%";knob.style.top=(50+y/r.height*100)+"%";setDirection("left",x< -max*.22);setDirection("right",x>max*.22);setDirection("up",y< -max*.22);setDirection("down",y>max*.22);}
  zone.addEventListener("pointerdown",e=>{stickId=e.pointerId;zone.setPointerCapture(stickId);moveStick(e);});
  zone.addEventListener("pointermove",e=>{if(e.pointerId===stickId)moveStick(e);});
  function resetStick(){stickId=null;knob.style.left="50%";knob.style.top="50%";Object.keys(directions).forEach(k=>setDirection(k,false));}
  ["pointerup","pointercancel","lostpointercapture"].forEach(t=>zone.addEventListener(t,resetStick));
  const look=document.getElementById("look-zone");let lookId=null,lastX=0,lastY=0;
  look.addEventListener("pointerdown",e=>{lookId=e.pointerId;lastX=e.clientX;lastY=e.clientY;look.setPointerCapture(lookId);});
  look.addEventListener("pointermove",e=>{if(e.pointerId!==lookId||!doc)return;const dx=e.clientX-lastX,dy=e.clientY-lastY;lastX=e.clientX;lastY=e.clientY;const c=target();if(!c)return;const r=c.getBoundingClientRect();c.dispatchEvent(new win.MouseEvent("mousemove",{bubbles:true,clientX:r.left+r.width/2+dx*2,clientY:r.top+r.height/2+dy*2,movementX:dx*2,movementY:dy*2}));});
  ["pointerup","pointercancel","lostpointercapture"].forEach(t=>look.addEventListener(t,()=>lookId=null));
  document.getElementById("toggle-controls").addEventListener("click",()=>document.body.classList.toggle("controls-hidden"));
  document.addEventListener("contextmenu",e=>e.preventDefault());
  document.addEventListener("visibilitychange",()=>{if(document.hidden){held.forEach(k=>key(k,false));held.clear();}});
  // Request landscape on the first real user gesture. Some Android WebViews
  // require fullscreen/user activation before accepting screen.orientation.lock().
  let orientationRequested=false;
  async function requestLandscape(){
    if(orientationRequested)return;
    orientationRequested=true;
    try {
      if(document.documentElement.requestFullscreen && !document.fullscreenElement)
        await document.documentElement.requestFullscreen();
    } catch (_) {}
    try {
      if(screen.orientation && typeof screen.orientation.lock==="function")
        await screen.orientation.lock("landscape");
    } catch (_) {
      // The host launcher may own orientation; manifest.txt also declares LANDSCAPE.
    }
  }
  ["pointerdown","touchstart","click"].forEach(type=>{
    document.addEventListener(type,requestLandscape,{once:true,passive:true});
  });
})();