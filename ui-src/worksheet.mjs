import {assessment,packet} from './worksheet-model.mjs';
const state={id:'export_report/0/key_order',choice:null,notes:'',revealed:false};
const $=id=>document.getElementById(id);
let data,events;
const sha=document.querySelector('meta[name="evidence-sha256"]').content;
function preview(){
  const item=data.cases.find(c=>c.id===state.id);
  $('case').value=state.id;$('notes').value=state.notes;
  $('approved').textContent=item.approved_wire;$('candidate').textContent=item.candidate_wire;
  $('context').textContent=JSON.stringify(item.context,null,2);
  $('case-description').textContent=`${item.template.replaceAll('_',' ')} · ${item.variant.replaceAll('_',' ')} · ${item.split==='test'?'held-out':'development'} template · instance 1 of 8`;
  $('reveal').disabled=!state.choice;$('export').disabled=!state.revealed;
  document.querySelectorAll('[data-choice]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.choice===state.choice)));
  $('results').hidden=!state.revealed;
  if(!state.revealed){$('status').textContent=state.choice?`Your decision: ${state.choice}. Reveal the recorded comparison.`:'Inspect the exact submitted bytes and lifecycle, then decide.';return;}
  const value=assessment(data,state.id,state.choice,state.notes);
  $('assessment').textContent=value.matches_oracle===null?'Outside the trust assumptions: the software signer approved the changed action. A signature cannot recover hidden intention.':value.matches_oracle?'Your judgment matches the authored fixture oracle.':'Your judgment differs from the authored fixture oracle. Compare the recorded controls below.';
  $('outcomes').replaceChildren();
  for(const r of value.recorded){const tr=document.createElement('tr');for(const [i,text] of [r.label,r.decision.accepted?'Accepted':'Rejected',r.decision.reason.replaceAll('_',' '),`HTTP ${r.native.http}`,String(r.executed_ledger.length)].entries()){const td=document.createElement(i===0?'th':'td');if(i===0)td.scope='row';td.textContent=text;tr.append(td);}$('outcomes').append(tr);}
  const lifecycle=item.variant==='execution_replay'?'The exported approved proof is presented twice downstream; the second attempt is scored. Native completion itself remains one-time.':item.variant==='completion_replay'?'The native completion API is called twice. Its second result is HTTP 409, distinct from downstream proof reuse.':item.variant==='duplicate_key'?'The raw candidate repeats a key. This worksheet displays the exact wire text; it does not reinterpret ambiguous JSON.':'These are recorded native and downstream results, not a new execution.';
  $('explanation').textContent=lifecycle;$('status').textContent='Recorded comparison ready. Add your reasoning and export the worksheet.';
}
function mount(){
  events?.abort();events=new AbortController();const option={signal:events.signal};if(!data)return;
  $('case').replaceChildren(...data.cases.map(c=>{const o=document.createElement('option');o.value=c.id;o.textContent=`${c.template.replaceAll('_',' ')} / ${c.variant.replaceAll('_',' ')}`;return o;}));
  $('case').disabled=false;$('notes').disabled=false;
  $('case').addEventListener('change',()=>{state.id=$('case').value;state.choice=null;state.revealed=false;state.notes='';preview();},option);
  document.querySelectorAll('[data-choice]').forEach(b=>{b.disabled=false;b.addEventListener('click',()=>{state.choice=b.dataset.choice;state.revealed=false;preview();},option);});
  $('notes').addEventListener('input',()=>{state.notes=$('notes').value;},option);
  $('reveal').addEventListener('click',()=>{try{assessment(data,state.id,state.choice,state.notes);state.revealed=true;preview();}catch(e){$('status').textContent=e.message;}},option);
  $('export').addEventListener('click',()=>{try{const result=packet(data,state,sha);const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='approval-decision-worksheet.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);$('status').textContent='Worksheet downloaded with your judgment, all five recorded controls and the dataset checksum.';}catch(e){$('status').textContent=e.message;}},option);
  $('reset').addEventListener('click',()=>{Object.assign(state,{id:'export_report/0/key_order',choice:null,notes:'',revealed:false});preview();},option);
  preview();
}
async function load(){
  events?.abort();data=null;$('error').hidden=true;$('status').textContent='Loading checksum-verified recorded cases…';
  document.querySelectorAll('#task button,#task select').forEach(e=>e.disabled=true);$('retry').disabled=true;
  try{const response=await fetch('cases.json',{signal:AbortSignal.timeout(15000)});if(!response.ok)throw Error(`Evidence returned HTTP ${response.status}.`);const bytes=await response.arrayBuffer();if(bytes.byteLength>2e6)throw Error('Evidence exceeds the expected size.');const hash=[...new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))].map(v=>v.toString(16).padStart(2,'0')).join('');if(hash!==sha)throw Error('Evidence checksum mismatch.');const value=JSON.parse(new TextDecoder().decode(bytes));if(value.cases.length!==120||value.cases.some(c=>Object.keys(c.rows).length!==5))throw Error('Incomplete recorded evidence.');data=value;mount();$('reset').disabled=false;}catch(e){$('results').hidden=true;$('error').hidden=false;$('error').textContent=e.message;$('status').textContent='Evidence unavailable. Reload to try again.';}finally{$('retry').disabled=false;}
}
document.addEventListener('ui-content-restored',mount);
document.addEventListener('click',e=>{if(e.target.closest('#open-task'))$('task').open=true;if(e.target.closest('#retry'))load();if(e.target.closest('#theme')){const dark=document.documentElement.dataset.theme!=='dark';document.documentElement.dataset.theme=dark?'dark':'light';$('theme').textContent=dark?'Light theme':'Dark theme';}});
load();
