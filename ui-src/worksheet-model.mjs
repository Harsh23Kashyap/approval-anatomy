export const policies=[['bytes','Complete bytes + ledger'],['canonical','Typed canonical + ledger'],['text','Lossy text + ledger'],['stateless','Canonical, no consumption'],['reject_all','Reject all']];
export function assessment(data,id,choice,notes=''){
  const item=data.cases.find(c=>c.id===id);
  if(!item||!['allow','reject'].includes(choice)||typeof notes!=='string'||notes.length>1000)throw Error('Select a recorded case and make an allow or reject decision. Notes must be 1,000 characters or fewer.');
  const boundary=item.scope==='boundary';
  return {case_id:id,scope:boundary?'outside trust assumptions':'authored conformance case',reader_choice:choice,reader_notes:notes,expected:boundary?'No hidden-intention guarantee':item.should_accept?'allow':'reject',matches_oracle:boundary?null:(choice==='allow')===item.should_accept,recorded:policies.map(([policy,label])=>({policy,label,...item.rows[policy]}))};
}
export function packet(data,state,sha){return {application:'Approval Anatomy decision worksheet',notice:'Reader assessment of saved software-key simulations; no action executed, new experiment, device attestation or security certification.',dataset_sha256:sha,assessment:assessment(data,state.id,state.choice,state.notes),fixture:data.cases.find(c=>c.id===state.id)};}
