import {normaliseReport,compareReports,counts,SEVERITIES} from "./core.mjs";
import {current as demoCurrent,baseline as demoBaseline} from "./demo.mjs";
const $=id=>document.getElementById(id);
let current=normaliseReport(demoCurrent),baseline=normaliseReport(demoBaseline),demo=true;
let view="all",severity="all",query="",selected=null;
const each=(items,fn)=>items.forEach(fn);
function node(tag,content,className="") {
  const el=document.createElement(tag); el.textContent=content;if(className)el.className=className;return el;
}
function badge(value,kind="status"){return node("span",value,"pill "+kind+" "+value.replaceAll(" ","-"))}
function message(text){$("notice").textContent=text;}
function render(){
 const comparison=compareReports(current,baseline),active=comparison.active,c=counts(active);
 $("total").textContent=active.length;$("new").textContent=comparison.comparable?active.filter(r=>r.status==="new").length:"—";
 $("missing").textContent=comparison.comparable&&current.complete&&baseline.complete?comparison.absent.length:"—";
 $("scope").textContent=current.scope;$("release").textContent=current.name;
 $("baseline-label").textContent=baseline?baseline.name:"No baseline";
 $("mode-label").textContent=demo?"Synthetic demo":"Local report";
 $("mode-label").classList.toggle("demo",demo);
 $("context").textContent=!current.complete?"Current assessment marked incomplete. Counts reflect recorded observations only.":comparison.comparable&&!baseline.complete?"Baseline marked incomplete. New means not recorded in the supplied baseline.":comparison.comparable?"Comparing reports with matching declared scope and coverage.":"No comparable baseline: findings are observed only.";
 $("bars").replaceChildren();
 each(SEVERITIES,s=>{
   const item=node("div","","bar-row"),top=node("div","","bar-label");
   top.append(badge(s,"severity"),node("span",String(c[s]),"count"));
   const track=node("div","","track"),fill=node("span","","fill "+s);
   fill.style.width=(active.length?c[s]/active.length*100:0)+"%";
   track.append(fill);item.append(top,track);$("bars").append(item);
 });
 const rows=comparison.all.filter(r=>(view==="all"||r.status===view)&&(severity==="all"||r.severity===severity)&&
   [r.title,r.asset,r.id,r.location,r.source].join(" ").toLowerCase().includes(query.toLowerCase()));
 $("findings").replaceChildren();$("row-count").textContent=rows.length+(rows.length===1?" finding":" findings");
 each(rows,r=>{
   const tr=node("tr",""),title=node("td","");
   const btn=node("button",r.title,"finding-link");btn.type="button";btn.addEventListener("click",()=>show(r));title.append(btn,node("div",r.location,"table-sub"));
   const sev=node("td","");sev.append(badge(r.severity,"severity"));
   const status=node("td","");status.append(badge(r.status));
   tr.append(title,sev,status);$("findings").append(tr);
 });
 if(!rows.length){const tr=node("tr",""),td=node("td","No matching findings.","empty");td.colSpan=3;tr.append(td);$("findings").append(tr)}
 $("export").disabled=!current;
}
function show(r){
 selected=r;
 $("details-title").textContent=r.title;
 $("details-severity").replaceChildren(badge(r.severity,"severity"),badge(r.status));
 $("details-asset").textContent=r.asset+" "+r.location;$("details-source").textContent=r.source;
 $("details-evidence").textContent=r.evidence||"No evidence was supplied.";
 $("details-remediation").textContent=r.remediation||"Review the observation with an authorised security reviewer.";
 $("details-confidence").textContent=r.confidence;
 $("details").showModal();
}
async function importFile(event,which){
 const f=event.target.files[0];if(!f)return;
 try {
   if(f.size>8*1024*1024)throw new Error("Maximum report file size is 8 MB.");
   const next=normaliseReport(JSON.parse(await f.text()));
   if(demo&&which==="baseline")throw new Error("Import your current report before importing a baseline.");
   if(demo){current=next;baseline=null;demo=false;}
   else if(which==="current")current=next;else baseline=next;
   message("Imported "+f.name+". Nothing was uploaded.");
   view="all";severity="all";query="";$("status").value="all";$("severity").value="all";$("search").value="";render();
 } catch(e){message("Import failed: "+e.message);}
 finally{event.target.value="";}
}
$("current-file").addEventListener("change",e=>importFile(e,"current"));
$("baseline-file").addEventListener("change",e=>importFile(e,"baseline"));
$("status").addEventListener("change",e=>{view=e.target.value;render()});
$("severity").addEventListener("change",e=>{severity=e.target.value;render()});
$("search").addEventListener("input",e=>{query=e.target.value;render()});
$("reset").addEventListener("click",()=>{current=normaliseReport(demoCurrent);baseline=normaliseReport(demoBaseline);demo=true;view=severity="all";query="";$("search").value="";$("status").value=$("severity").value="all";message("Synthetic demo restored.");render();});
$("export").addEventListener("click",()=>{
 const blob=new Blob([JSON.stringify(current,null,2)+"\n"],{type:"application/json"});
 const u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download="vulqora-report.json";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);message("Report exported locally.");
});
$("close-details").addEventListener("click",()=>$("details").close());
$("details").addEventListener("click",e=>{if(e.target===$("details"))$("details").close()});
render();
