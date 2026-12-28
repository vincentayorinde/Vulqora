// Pure report validation and comparison. Imports never invoke a network request.
export const SEVERITIES = ["critical", "high", "medium", "low", "info"];
const LIMIT = 10000;
const text = (v, n, fallback = "") => typeof v === "string" ? v.slice(0, n) : fallback;
function required(v, n, label) {
  if (typeof v !== "string" || !v.trim() || v.length > n) throw new Error("Invalid " + label);
  return v.trim();
}
export function normaliseReport(input) {
  if (!input || input.schema_version !== 1 || !Array.isArray(input.findings) ||
      input.findings.length > LIMIT || typeof input.complete !== "boolean")
    throw new Error("Expected Vulqora report schema v1 (up to 10,000 findings).");
  const result = {schema_version:1, name:required(input.name,160,"report name"),
    scope:required(input.scope,300,"scope"),coverage:required(input.coverage,150,"coverage"),complete:input.complete,
    timestamp:text(input.timestamp,60), findings:[]};
  const seen = new Set();
  for (const f of input.findings) {
    if (!f || typeof f !== "object" || !SEVERITIES.includes(f.severity)) throw new Error("Invalid finding severity.");
    const clean = {id:required(f.id,150,"finding ID"),title:required(f.title,200,"finding title"),
      severity:f.severity,asset:required(f.asset,300,"asset"),location:required(f.location,300,"location"),
      source:required(f.source,150,"source"),evidence:text(f.evidence,2000),remediation:text(f.remediation,2000),
      confidence:text(f.confidence,120,"unreviewed")};
    const id=key(clean);
    if (seen.has(id)) throw new Error("Duplicate finding identity in report.");
    seen.add(id); result.findings.push(clean);
  }
  return result;
}
export const key = f => JSON.stringify([f.asset,f.location,f.source,f.id]);
export function compareReports(current, baseline) {
  const comparable=!!baseline && current.scope===baseline.scope && current.coverage===baseline.coverage;
  const prev=new Map((comparable?baseline.findings:[]).map(f=>[key(f),f]));
  const active=current.findings.map(f=>({...f,status:comparable?(prev.has(key(f))?"persisting":"new"):"observed"}));
  const currentKeys=new Set(current.findings.map(key));
  // A missing observation is not proof of remediation.
  const absent=comparable&&current.complete&&baseline.complete?baseline.findings
    .filter(f=>!currentKeys.has(key(f))).map(f=>({...f,status:"not observed"})):[];
  return {comparable,active,absent,all:[...active,...absent]};
}
export function counts(rows) {
  return Object.fromEntries(SEVERITIES.map(s=>[s,rows.filter(r=>r.severity===s).length]));
}
