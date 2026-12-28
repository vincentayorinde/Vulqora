import {normaliseReport} from "./core.mjs";
const $=id=>document.getElementById(id),form=$("report-form"),list=$("finding-list");
function status(text){$("builder-status").textContent=text;}
function refresh(){
 const entries=[...list.querySelectorAll("fieldset")];
 entries.forEach((el,i)=>{el.querySelector("legend").textContent="Observation "+(i+1);});
 $("empty-findings").hidden=entries.length>0;
 $("add-finding").disabled=entries.length>=100;
}
$("add-finding").addEventListener("click",()=>{
 if(list.children.length>=100)return;
 const item=$("finding-template").content.cloneNode(true),node=item.querySelector("fieldset");
 node.querySelector(".remove-finding").addEventListener("click",()=>{node.remove();refresh();$("add-finding").focus();});
 list.append(item);refresh();node.querySelector('[data-field="id"]').focus();
});
form.addEventListener("submit",e=>{
 e.preventDefault();
 try{
  const timestamp=$("report-date").value;
  const findings=[...list.querySelectorAll("fieldset")].map(el=>Object.fromEntries([...el.querySelectorAll("[data-field]")].map(f=>[f.dataset.field,f.value])));
  const report=normaliseReport({schema_version:1,name:$("report-name").value,scope:$("report-scope").value,coverage:$("report-coverage").value,complete:$("report-complete").checked,timestamp:timestamp?new Date(timestamp).toISOString():"",findings});
  if(report.scope==="REPLACE_WITH_ASSET_SCOPE"||report.coverage==="REPLACE_WITH_ASSESSMENT_COVERAGE")throw new Error("Replace the template scope and coverage with real assessment identifiers.");
  const blob=new Blob([JSON.stringify(report,null,2)+"\n"],{type:"application/json"}),url=URL.createObjectURL(blob),a=document.createElement("a");
  a.href=url;a.download=$("report-type").value+".json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  status("Report download prepared: "+report.findings.length+" observation"+(report.findings.length===1?"":"s")+(report.complete?".": " · Marked incomplete."));
 }catch(error){status("Could not create report: "+error.message);}
});
refresh();
