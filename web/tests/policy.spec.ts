import {test,expect} from '@playwright/test';
import {readFileSync} from 'node:fs';
import {evaluate} from '../src/policy';

test('browser policy agrees with Python on the complete holdout',()=>{
 const rows=JSON.parse(readFileSync('public/data/transactions.json','utf8'));
 const expected=JSON.parse(readFileSync('public/data/report.json','utf8')).policy;
 const result=evaluate(rows,.5,50,.5,500,1000);
 expect(result.selected.map(r=>r.source_id).sort()).toEqual([...expected.selected_ids].sort());
 expect(result.prevented).toBe(expected.potential_prevented_minor);
 expect(result.net).toBe(expected.net_benefit_minor);
 expect(result.exposure).toBe(expected.baseline_exposure_minor);
 expect(result.tp).toBe(expected.true_positives);
 expect(result.fp).toBe(expected.false_positives);
});
