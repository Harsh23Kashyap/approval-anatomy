import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {assessment,packet,policies} from './worksheet-model.mjs';
const data=JSON.parse(readFileSync(new URL('../site-v2/cases.json',import.meta.url)));
let cases=0;
for(const c of data.cases)for(const choice of ['allow','reject']){
  const value=assessment(data,c.id,choice,'review note');
  assert.equal(value.matches_oracle,c.scope==='boundary'?null:(choice==='allow')===c.should_accept);
  assert.deepEqual(value.recorded.map(r=>r.decision),policies.map(([p])=>c.rows[p].decision));
  const exported=packet(data,{id:c.id,choice,notes:'review note'},'source-checksum');
  assert.deepEqual(exported.fixture,c);assert.equal(exported.dataset_sha256,'source-checksum');cases++;
}
for(const args of [['missing','allow',''],[data.cases[0].id,null,''],[data.cases[0].id,'allow','x'.repeat(1001)]])assert.throws(()=>assessment(data,...args));
const keyOrder=data.cases.find(c=>c.id==='export_report/0/key_order');assert.equal(keyOrder.rows.bytes.decision.accepted,false);assert.equal(keyOrder.rows.canonical.decision.accepted,true);
const replay=data.cases.find(c=>c.id==='export_report/0/execution_replay');assert.equal(replay.rows.canonical.decision.accepted,false);assert.equal(replay.rows.stateless.decision.accepted,true);
console.log(JSON.stringify({pass:true,readerChoices:cases,invalidCases:3,explicitStrongControlAndReplayChecks:true}));
