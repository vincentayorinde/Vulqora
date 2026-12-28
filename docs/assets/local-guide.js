"use strict";
const buttons=[...document.querySelectorAll("[data-os]")];
buttons.forEach(button=>button.addEventListener("click",()=>{
 const os=button.dataset.os;
 buttons.forEach(b=>b.setAttribute("aria-pressed",String(b===button)));
 document.querySelectorAll("pre[data-unix]").forEach(pre=>pre.textContent=pre.dataset[os]);
}));
document.querySelectorAll("[data-copy]").forEach(button=>button.addEventListener("click",async()=>{
 const pre=document.getElementById(button.dataset.copy);
 const feedback=document.getElementById("copy-feedback");
 try{await navigator.clipboard.writeText(pre.textContent);button.textContent="Copied";feedback.textContent="Command copied.";}
 catch{const range=document.createRange();range.selectNodeContents(pre);const selection=getSelection();if(selection){selection.removeAllRanges();selection.addRange(range);}feedback.textContent="Command selected for copying.";}
 setTimeout(()=>button.textContent="Copy",1500);
}));
