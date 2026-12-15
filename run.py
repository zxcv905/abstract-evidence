#!/usr/bin/env python3
"""Abstract-Evidence offline native-Agent/renderer handoff; no language extraction."""
import argparse, datetime, hashlib, json, shutil, sys, time
from pathlib import Path
sys.dont_write_bytecode=True
from lib.core import dump,read,sha,check,probe,load_case,contract_schema,contract_errors,index_inputs,inside,safe_svg,edit_svg
from lib.graphics import export_svg

from grounding import resolve
import publication_extra as publication

def skeleton(case): return {'case_id':case.get('case_id'),'parse':{'status':'ok','notes':[]},'case_status':'incomplete','artifact':{},'evidence':[],'verification':[],'change_log':[],'missing_information':[],'uncertainty':[],'errors':[]}
def emit(result,case,ir):
    schema=contract_schema(case.get('output_contract')); props=schema.get('properties',{})
    reserved={'case_id','parse','case_status','artifact','evidence','verification','change_log','missing_information','uncertainty','errors','sources','layout','metrics'}
    for key,pointer in ir.get('result_bindings',{}).items():
        if key not in props or key in reserved: continue
        try:
            value=result
            for part in pointer.strip('/').split('/'): value=value[part.replace('~1','/').replace('~0','~')]
            result[key]=value
        except (KeyError,TypeError): result['missing_information'].append({'field':key,'reason':'Unresolved result binding '+pointer})
    for key,value in ir.get('result_fields',{}).items():
        if key in props and key not in reserved: result[key]=value
    for key in schema.get('required',list(props)):
        if key not in result: result['missing_information'].append({'field':key,'reason':'No truthful result available'})
    if result['missing_information'] and result['case_status']=='complete': result['case_status']='incomplete'
    out={k:v for k,v in result.items() if k in props or k=='case_id'} if schema.get('additionalProperties') is False else result
    return out,contract_errors(schema,out)
def write_result(out,result,case,ir):
    emitted,errors=emit(result,case,ir)
    result['verification']=[c for c in result['verification'] if c.get('check')!='output contract']
    if errors:
        result['case_status']='incomplete'; result['verification'].append(check('output contract',False,errors)); emitted,_=emit(result,case,ir)
    else: result['verification'].append(check('output contract',True))
    dump(Path(out)/'diagnostics.json',result); dump(Path(out)/'result.json',emitted)
def audit(ir,root):
    checks=[]; schema=read(Path(__file__).resolve().parent/'schema/abstract_ir.schema.json'); structural=contract_errors(schema,ir); checks.append(check('IR schema',not structural,structural))
    if structural:return checks
    sources={s['id']:s for s in ir['sources']}; checks.append(check('unique source IDs',len(sources)==len(ir['sources'])))
    for sid,s in sources.items():
        try: checks.append(check('source hash '+sid,s['sha256']==sha(inside(root,s['path']))))
        except Exception as e: checks.append(check('source hash '+sid,False,str(e)))
    ev={e['id']:e for e in ir['evidence']}; checks.append(check('unique evidence IDs',len(ev)==len(ir['evidence'])))
    for eid,e in ev.items():
        try:
            source=sources[e['source_id']]; path=inside(root,source['path']); loc=e['locator']
            from quality import cited
            ok=cited(path,loc,e['quote'])
            checks.append(check('evidence '+eid,ok,{'locator':loc,'quote_matched':ok}))
        except Exception as ex: checks.append(check('evidence '+eid,False,str(ex)))
    if ir['mode']=='abstract':
        checks.append(check('four required narrative panels',[p.get('role') for p in ir.get('panels',[])]==['question','method','result','conclusion']))
        ids=[p['id'] for p in ir.get('panels',[])]; checks.append(check('unique panel IDs',len(ids)==len(set(ids))))
        for p in ir.get('panels',[]):
            checks.append(check('panel evidence '+p['id'],bool(p.get('evidence_ids')) and all(x in ev for x in p['evidence_ids'])))
            if p.get('metric'): checks.append(check('metric evidence '+p['id'],bool(p['metric'].get('evidence_ids')) and all(x in ev for x in p['metric']['evidence_ids'])))
    else:
        checks.append(check('edit source declared',ir.get('edit_source_id') in sources)); checks.append(check('bounded edit plan',0<len(ir.get('edits',[]))<=100))
        for p in ir.get('edits',[]): checks.append(check('edit evidence '+p['target_id'],bool(p.get('evidence_ids')) and all(x in ev for x in p['evidence_ids'])))
    c=ir['canvas']; checks.append(check('positive physical canvas',all(isinstance(c.get(k),(int,float)) and c[k]>0 for k in ['width_mm','height_mm','dpi'])))
    return checks
def manifest(out):
    names=['figure.svg','figure.pdf','figure.png','figure_ir.json','layout.json','edit_audit.json','original.svg','before.png','before.pdf']
    return {n:{'sha256':sha(Path(out)/n),'bytes':(Path(out)/n).stat().st_size} for n in names if (Path(out)/n).is_file()}
def structural(ir,out):
    checks=[]; root=safe_svg(Path(out)/'figure.svg'); ids=[n.get('id') for n in root.iter() if n.get('id')]
    checks.append(check('editable SVG text',any(n.tag.rsplit('}',1)[-1]=='text' and ''.join(n.itertext()).strip() for n in root.iter())))
    checks.append(check('named SVG layers',sum(n.tag.rsplit('}',1)[-1]=='g' and bool(n.get('id')) for n in root.iter())>=3))
    if ir['mode']=='abstract':
        for p in ir['panels']: checks.append(check('SVG panel '+p['id'],p['id'] in ids))
        if (Path(out)/'layout.json').is_file():
            layout=read(Path(out)/'layout.json'); t=layout['thumbnail_test']; checks.append(check('thumbnail text remains legible',t['minimum_text_px']>=7,t))
    else:
        a=read(Path(out)/'edit_audit.json'); original=inside(Path(a.get('input_root','.')).resolve(),'x') if False else None
        checks.append(check('non-target XML preservation',a.get('non_target_preserved') is True,{'non_target_count':a.get('non_target_count')}))
        checks.append(check('before preview exists',(Path(out)/'before.png').is_file()))
    return checks
def review_checks(ir,out,path):
    if not path or not Path(path).is_file(): return [check('native semantic and visual review',False,'Open actual PNG/PDF and pass --review FILE')]
    r=read(path); checks=[check('review binds current SVG',r.get('figure_sha256')==sha(Path(out)/'figure.svg')),check('review binds current IR',r.get('ir_sha256')==sha(Path(out)/'figure_ir.json')),check('review binds current PNG',r.get('preview_sha256')==sha(Path(out)/'figure.png'))]
    sem=r.get('semantic_review',{}); vis=r.get('visual_review',{}); pdf=r.get('pdf_review',{})
    needed={p['id'] for p in ir.get('panels',[])}|{p['target_id'] for p in ir.get('edits',[])}
    reviewed={x.get('element_id') for x in sem.get('items',[]) if x.get('status')=='supported'}
    checks += [check('review semantic coverage',needed<=reviewed,{'required':sorted(needed),'reviewed':sorted(reviewed)}),check('native semantic review',sem.get('status')=='supported' and bool(sem.get('items'))),check('native PNG review',vis.get('status')=='pass' and bool(vis.get('observations'))),check('native PDF review',pdf.get('status')=='pass' and bool(pdf.get('observations'))),check('workorder coverage',r.get('coverage',{}).get('status')=='pass'),check('no blocking review uncertainty',not any(x.get('blocking',True) for x in r.get('uncertainty',[])))]
    dump(Path(out)/'review.json',r); return checks
def run(args):
    out=Path(args.out).resolve(); work=Path(args.work).resolve(); case,root,task=load_case(args.case); out.mkdir(parents=True,exist_ok=True);work.mkdir(parents=True,exist_ok=True)
    if out==root or out.is_relative_to(root) or work==root or work.is_relative_to(root): raise ValueError('Work/output must be outside immutable inputs')
    result=skeleton(case)
    if args.command=='prepare':
        result['sources']=index_inputs(case,root,work); result['parse']['status']='partial' if any(x['status']=='failed' for x in result['sources']) else 'ok'; result['missing_information'].append({'field':'abstract_ir','reason':'Native Agent must read sources and write evidence-linked IR'}); dump(out/'probe.json',probe());write_result(out,result,case,{});return 0
    if args.command=='verify':
        ir=read(out/'figure_ir.json'); result=read(out/'diagnostics.json'); result['verification']=[c for c in result['verification'] if c.get('stage')=='build']; result['verification']+=audit(ir,root)+structural(ir,out)
        for n,m in read(out/'artifact_manifest.json').items(): checks=check('artifact integrity '+n,(out/n).is_file() and sha(out/n)==m['sha256']); result['verification'].append(checks)
        result['verification']+=review_checks(ir,out,args.review)
    else:
        if not args.ir: raise ValueError('build requires native-Agent --ir')
        ir=resolve(read(args.ir),root,work)
        settings=ir.pop('publication',{})
        if ir.get('case_id') is not None and ir['case_id']!=case.get('case_id'):raise ValueError('IR case mismatch')
        result['evidence']=ir.get('evidence',[]);result['sources']=ir.get('sources',[]);result['uncertainty']=ir.get('uncertainty',[]);result['verification']=audit(ir,root)
        from quality import precheck
        result['verification']+=precheck(5,ir,out)
        if any(c['result']=='fail' for c in result['verification']):result['case_status']='blocked';write_result(out,result,case,ir);return 2
        if (out/'artifact_manifest.json').exists():raise ValueError('Preserve previous build and choose a new --out')
        dump(out/'figure_ir.json',ir);dump(work/'abstract_ir.json',ir)
        if ir['mode']=='abstract':
            from lib.abstract import render; generated=render(ir,out)
        else:
            generated=edit_svg(ir,root,out); original=export_svg(out/'original.svg',out,stem='before',dpi=ir['canvas']['dpi'])
            result['verification']+=original['checks'];result['errors']+=original['errors']
        result['verification']+=generated.get('checks',[]);result['change_log']=generated.get('changes',[])
        publication.decorate(ir,settings,out)
        exports=export_svg(out/'figure.svg',out,dpi=ir['canvas']['dpi']);result['verification']+=exports['checks'];result['errors']+=exports['errors']
        result['artifact']={'editable_source':'figure.svg','exports':exports['exports'],'preview':'figure.png' if 'figure.png' in exports['exports'] else None,'layout':'layout.json' if (out/'layout.json').is_file() else None,'edit_audit':'edit_audit.json' if (out/'edit_audit.json').is_file() else None}
        result['layout']='layout.json' if (out/'layout.json').is_file() else None
        if ir['mode']=='edit':result['edit_audit']='edit_audit.json'
        dump(out/'export_report.json',exports);dump(out/'artifact_manifest.json',manifest(out))
        for c in result['verification']:c['stage']='build'
        result['verification']+=structural(ir,out)+review_checks(ir,out,args.review)
    from quality import release_checks
    result['verification']+=release_checks(5,args,ir,root,out,result)
    blocks=bool(result['missing_information']) or bool(result['errors']) or any(x.get('blocking',True) for x in result.get('uncertainty',[]))
    result['case_status']='complete' if not blocks and all(c['result']!='fail' for c in result['verification']) else 'incomplete';write_result(out,result,case,ir);return 0 if result['case_status']=='complete' else 1
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('command',choices=['probe','prepare','build','verify']);p.add_argument('--case',default='/input/case.json');p.add_argument('--work',default='/app/work');p.add_argument('--out',default='/app/output');p.add_argument('--ir');p.add_argument('--review');args=p.parse_args();start=time.perf_counter();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    try:
        if args.command=='probe':dump(out/'probe.json',probe());code=0
        else:code=run(args)
    except Exception as e:
        case={}
        try:case=read(args.case)
        except Exception:pass
        r=skeleton(case);r.update(case_status='failed',errors=[{'type':type(e).__name__,'message':str(e)}]);r['parse']['status']='failed';write_result(out,r,case,{});code=2
    hist=read(out/'run_history.json') if (out/'run_history.json').is_file() else [];hist.append({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'argv':sys.argv,'seconds':time.perf_counter()-start,'exit_code':code});dump(out/'run_history.json',hist);print(json.dumps({'command':args.command,'seconds':round(time.perf_counter()-start,3),'exit_code':code}));raise SystemExit(code)
if __name__=='__main__':main()
