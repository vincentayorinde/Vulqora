"use strict";
const motion=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
if(!motion&&"IntersectionObserver" in window){
 const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add("in-view");observer.unobserve(entry.target);}}),{threshold:.12});
 document.querySelectorAll(".reveal").forEach(el=>{el.classList.add("will-reveal");observer.observe(el);});
}
document.getElementById("copy").addEventListener("click",async()=>{
 const el=document.getElementById("quick-code"),status=document.getElementById("copy-status");
 try{await navigator.clipboard.writeText(el.innerText);status.textContent="Copied to clipboard.";}
 catch{const range=document.createRange();range.selectNodeContents(el);const s=getSelection();if(s){s.removeAllRanges();s.addRange(range);}status.textContent="Commands selected for copying.";}
});
