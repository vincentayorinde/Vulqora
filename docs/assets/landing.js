"use strict";
const preference=window.matchMedia("(prefers-reduced-motion: reduce)");
if(!preference.matches&&"IntersectionObserver" in window){
 const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add("in-view");observer.unobserve(entry.target);}}),{threshold:.12});
 document.querySelectorAll(".reveal").forEach(el=>{el.classList.add("will-reveal");observer.observe(el);});
}
const walk=document.querySelector(".walkthrough");
const buttons=[...document.querySelectorAll(".walk-step")];
const panels=[...document.querySelectorAll(".walk-panel")];
const progress=[...document.querySelectorAll(".stage-progress i")];
const play=document.getElementById("walk-play");
let step=0,playing=!preference.matches,visible=false,timer=null;
function stopTimer(){if(timer!==null){clearTimeout(timer);timer=null;}}
function schedule(){stopTimer();if(playing&&visible&&!document.hidden)timer=setTimeout(()=>show((step+1)%panels.length),5000);}
function renderControls(){walk.classList.toggle("paused",!playing||!visible||document.hidden);play.textContent=playing?"Pause animation Ⅱ":"Play animation ▶";play.setAttribute("aria-label",playing?"Pause walkthrough animation":"Play walkthrough animation");}
function show(next){
 step=next;
 for(const [i,button] of buttons.entries()){button.setAttribute("aria-expanded",String(i===step));panels[i].hidden=i!==step;panels[i].classList.toggle("active",i===step);progress[i].classList.toggle("active",i===step);}
 renderControls();schedule();
}
buttons.forEach((button,i)=>button.addEventListener("click",()=>{playing=false;show(i);}));
play.addEventListener("click",()=>{playing=!playing;show(step);});
document.addEventListener("visibilitychange",()=>{renderControls();schedule();});
preference.addEventListener?.("change",e=>{if(e.matches){playing=false;show(step);}});
if("IntersectionObserver" in window){
 const stageObserver=new IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting);renderControls();schedule();},{threshold:.2});
 stageObserver.observe(document.querySelector(".walk-stage"));
}else{visible=true;renderControls();schedule();}
show(0);
