export type Transaction={source_id:string;occurred_at:string;customer_id:string;terminal_id:string;amount_minor:number;currency:string;is_fraud:number;score:number};
export function evaluate(rows:Transaction[],threshold:number,capacity:number,recovery:number,review:number,friction:number){
 const days=new Map<string,Transaction[]>();
 rows.filter(r=>r.score>=threshold).forEach(r=>{const d=r.occurred_at.slice(0,10);days.set(d,[...(days.get(d)||[]),r])});
 const selected=[...days.values()].flatMap(rs=>rs.sort((a,b)=>b.score-a.score||(a.source_id<b.source_id?-1:1)).slice(0,capacity));
 const exposure=rows.reduce((s,r)=>s+r.amount_minor*r.is_fraud,0);
 const prevented=selected.reduce((s,r)=>s+(r.is_fraud?Math.round(r.amount_minor*recovery):0),0);
 const tp=selected.filter(r=>r.is_fraud).length, fp=selected.length-tp, frauds=rows.filter(r=>r.is_fraud).length;
 const cost=selected.length*review+fp*friction;
 return {selected,exposure,prevented,residual:exposure-prevented,net:prevented-cost,cost,tp,fp,recall:frauds?tp/frauds:0,precision:selected.length?tp/selected.length:0};
}
