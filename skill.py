"""Offline, deterministic ICP scoring; callable or command line."""
import argparse
import csv
import json
from pathlib import Path
import sys
import yaml
from lead_scorer.models import Lead
from lead_scorer.qualification import QualificationEngine, normalize
from lead_scorer.validators import LeadValidator

CONFIG = Path(__file__).parent / 'lead_scorer' / 'icp_criteria.yaml'
FIELDS = {'email','full_name','company','source','phone','job_title','company_size','industry','budget_range','message','country','utm_campaign'}
SCORABLE = {'company_size','budget_range','industry','job_title','source','country'}


def load_config(path=None):
    with open(path or CONFIG, encoding='utf-8') as f:
        c = yaml.safe_load(f)
    if not isinstance(c, dict): raise ValueError('Configuration must be a mapping')
    required = c.get('required_fields', ['email','full_name','company','source'])
    if not isinstance(required, list) or any(not isinstance(x,str) or x not in FIELDS for x in required) or 'company' not in required:
        raise ValueError('required_fields must contain supported fields including company')
    q = c.get('qualification')
    if not isinstance(q,dict): raise ValueError('Missing qualification mapping')
    threshold = q.get('min_score')
    if type(threshold) is not int or not 40 <= threshold <= 85: raise ValueError('min_score must be an integer from 40 to 85')
    w, s = q.get('weights'), q.get('scoring')
    if not isinstance(w,dict) or not w or not isinstance(s,dict) or set(w)!=set(s) or not set(w)<=SCORABLE:
        raise ValueError('Weights and scoring must use identical supported scoring fields')
    if any(type(v) is not int or not 1<=v<=100 for v in w.values()) or sum(w.values())!=100:
        raise ValueError('Weights must be positive integers totaling 100')
    tables = {}
    for field, table in s.items():
        if not isinstance(table,dict) or not table: raise ValueError('Each scoring table must be a nonempty mapping')
        clean = {}
        for key,val in table.items():
            if not isinstance(key,str) or not normalize(key) or normalize(key) in clean or type(val) is not int or not 0<=val<=100:
                raise ValueError('Scoring keys must be unique strings; scores must be integers 0–100')
            clean[normalize(key)] = val
        tables[field] = clean
    return required, {**q,'scoring':tables}


def score_lead(lead_data, config_path=None):
    required,q = load_config(config_path)
    def error(reason, missing=None):
        return {'score':None,'tier':None,'qualified':False,'decision':'invalid_input','error':reason,'missing_fields':missing or [],'coverage':None,'breakdown':{},'lead':None}
    if not isinstance(lead_data,dict): return error('invalid_input_type')
    if any(k in FIELDS and v is not None and not isinstance(v,str) for k,v in lead_data.items()): return error('invalid_field_type')
    data = {k:v.strip() if isinstance(v,str) else v for k,v in lead_data.items() if k in FIELDS}
    validator = LeadValidator(required)
    validation = validator.validate(data)
    if not validation.valid: return error(validation.reason,validation.missing_fields)
    lead = validator.build_lead(data)
    engine = QualificationEngine(q)
    score,coverage,breakdown = engine.assess(lead)
    tier = engine.classify_tier(score).value if coverage == 100 else None
    qualified = score >= q['min_score']
    upper = score + 100 - coverage
    decision = 'qualified' if qualified else ('needs_review' if upper >= q['min_score'] else 'not_qualified')
    return {'score':score,'tier':tier,'qualified':qualified,'decision':decision,'error':None,'missing_fields':[k for k,v in breakdown.items() if v['status']=='missing'],'coverage':coverage,'breakdown':breakdown,'lead':{'company':lead.company}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path); p.add_argument('--config',type=Path); p.add_argument('--output',type=Path)
    args=p.parse_args()
    try:
        if args.input.suffix.lower()=='.csv':
            if not args.output or args.output.suffix.lower()!='.csv': p.error('CSV input requires --output with a .csv path')
            if args.input.resolve()==args.output.resolve(): p.error('Input and output must differ')
            with args.input.open(encoding='utf-8-sig',newline='') as f:
                results=[score_lead(row,args.config) for row in csv.DictReader(f)]
            with args.output.open('x',encoding='utf-8',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=['company','score','tier','qualified','decision','coverage','error','missing_fields','breakdown']); writer.writeheader()
                for r in results:
                    company=(r['lead'] or {}).get('company','')
                    if company.lstrip().startswith(('=','+','-','@','\t','\r','\n')): company="'"+company
                    writer.writerow({**{k:r[k] for k in writer.fieldnames if k not in ('company','breakdown','missing_fields')},'company':company,'breakdown':json.dumps(r['breakdown']),'missing_fields':json.dumps(r['missing_fields'])})
        else:
            result=score_lead(json.loads(args.input.read_text(encoding='utf-8')),args.config)
            text=json.dumps(result,indent=2)
            if args.output:
                with args.output.open('x',encoding='utf-8') as f: f.write(text+'\n')
            else: print(text)
    except (OSError,ValueError,yaml.YAMLError) as exc:
        p.exit(2,f'Error: {exc}\n')

if __name__=='__main__': main()
