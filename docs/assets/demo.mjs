const asset = "demo.example";
const f=(id,title,severity,location,evidence,remediation)=>({id,title,severity,asset,location,source:"synthetic-demo",evidence,remediation,confidence:"illustrative fixture"});
const rows=[
 f("D-001","Session cookie missing Secure attribute","high","/auth","Synthetic response fixture: session cookie without Secure.","Use secure transport and apply an appropriate Secure cookie attribute."),
 f("D-002","Cross-origin policy requires review","medium","/api/profile","Synthetic policy observation; impact not established.","Review permitted origins and explicit trust boundaries."),
 f("D-003","Content Security Policy not observed","medium","/","Synthetic HTML header fixture without CSP.","Define an appropriate Content-Security-Policy."),
 f("D-004","MIME type protection not observed","low","/","Synthetic HTML fixture without X-Content-Type-Options.","Review and set nosniff where appropriate."),
 f("D-005","Referrer Policy not observed","low","/account","Synthetic header fixture without Referrer-Policy.","Set an appropriate policy based on application needs."),
 f("D-006","Permissions Policy not observed","info","/","Synthetic browser policy observation.","Review feature restrictions."),
 f("D-007","Cache policy requires review","medium","/account","Synthetic response metadata, no confidential content.","Review caching requirements for authenticated responses."),
 f("D-008","Transport configuration requires review","high","/settings","Synthetic configuration observation.","Review secure transport requirements."),
];
const removed=f("D-009","Weak session configuration","high","/session","Synthetic baseline-only observation.","Review session configuration and reassess.");
const report=(name,timestamp,findings)=>({schema_version:1,name,timestamp,scope:asset,coverage:"synthetic-demo-v1",complete:true,findings});
export const current=report("Release 1.4.0","2026-12-28T09:00:00Z",rows);
export const baseline=report("Release 1.3.0","2026-12-21T09:00:00Z",[...rows.slice(1,7),removed]);
