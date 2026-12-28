import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {normaliseReport,compareReports,counts} from '../docs/assets/core.mjs';
import {current,baseline} from '../docs/assets/demo.mjs';
const c=normaliseReport(current),b=normaliseReport(baseline);
test('synthetic comparison',()=>{
 const r=compareReports(c,b);
 assert.equal(r.active.length,8);
 assert.equal(r.active.filter(f=>f.status==='new').length,2);
 assert.equal(r.active.filter(f=>f.status==='persisting').length,6);
 assert.equal(r.absent.length,1);
 assert.equal(Object.values(counts(r.active)).reduce((a,b)=>a+b,0),8);
});
test('no comparable baseline',()=>{
 for(const prev of [null,{...b,scope:'other'},{...b,coverage:'other'}]){
  const r=compareReports(c,prev);assert.equal(r.comparable,false);
  assert.equal(r.absent.length,0);assert.ok(r.active.every(f=>f.status==='observed'));
 }
});
test('incomplete reports do not imply absence',()=>{
 assert.equal(compareReports({...c,complete:false},b).absent.length,0);
 assert.equal(compareReports(c,{...b,complete:false}).absent.length,0);
});
test('reject invalid records',()=>{
 assert.throws(()=>normaliseReport({...c,schema_version:2}));
 assert.throws(()=>normaliseReport({...c,findings:[c.findings[0],c.findings[0]]}));
 assert.throws(()=>normaliseReport({...c,findings:[{...c.findings[0],severity:'extreme'}]}));
});
test('round trip and untrusted strings',()=>{
 const title='<img src=x onerror=alert(1)>';
 const a=normaliseReport({...c,findings:[{...c.findings[0],title}]});
 assert.equal(a.findings[0].title,title);
 assert.deepEqual(normaliseReport(JSON.parse(JSON.stringify(a))),a);
});

test('public sample reports match synthetic demo',()=>{
 const sampleCurrent=JSON.parse(readFileSync(new URL('../docs/samples/current.json',import.meta.url),'utf8'));
 const sampleBaseline=JSON.parse(readFileSync(new URL('../docs/samples/baseline.json',import.meta.url),'utf8'));
 assert.deepEqual(normaliseReport(sampleCurrent),c);
 assert.deepEqual(normaliseReport(sampleBaseline),b);
});

test('blank templates import with incomplete assessment status',()=>{
 const initial=normaliseReport(JSON.parse(readFileSync(new URL('../docs/templates/baseline.json',import.meta.url),'utf8')));
 const followUp=normaliseReport(JSON.parse(readFileSync(new URL('../docs/templates/current.json',import.meta.url),'utf8')));
 assert.equal(initial.complete,false); assert.equal(followUp.complete,false);
 assert.deepEqual(initial.findings,[]); assert.deepEqual(followUp.findings,[]);
 assert.equal(compareReports(followUp,initial).absent.length,0);
});
