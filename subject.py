"""Comparison abstract. Every visible magnitude comes from a declared source fragment."""
import re,math,unicodedata
from quality import need,save,check

def numbers(s):
    return re.findall(r'(?<![\w.])[+−-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?',unicodedata.normalize('NFKC',str(s)).replace('−','-'),re.ASCII)
def norm(s):return ' '.join(unicodedata.normalize('NFKC',str(s)).split()).casefold()
def has_unit(u,q):
    return re.search(r'(?<![a-zA-Zµμ])'+re.escape(norm(u))+r'(?![a-zA-Zµμ])',norm(q)) is not None
def inspect_plan(ir,out):
    if ir['mode']!='abstract':return []
    ev={e['id']:e for e in ir['evidence']}
    for p in ir['panels']:
        m=p.get('metric')
        if m:
            pool=[ev[k]['quote'] for k in m['evidence_ids']]
            allowed=[v for q in pool for v in numbers(q)]
            need(all(v in allowed for v in numbers(m['value'])),'uncited number in metric '+p['id'])
            if m.get('unit'):need(any(has_unit(m.get('source_unit',m['unit']),q) for q in pool),'missing metric unit evidence')
    comp=ir.get('comparison')
    if not comp:return []
    rows=comp['items'];unit=comp['unit']
    need(2<=len(rows)<=4 and len({norm(r['label']) for r in rows})==len(rows),'two to four distinct labels required')
    need(comp.get('unit_id') in ir['panels'][2]['evidence_ids'] and norm(unit) and has_unit(unit,ev[comp['unit_id']]['quote']),'comparison unit not in result evidence')
    for r in rows:
        k=r['evidence_id'];v=r['value']
        need(k in ir['panels'][2]['evidence_ids'],'comparison point not linked to result panel')
        need(type(v) in (float,int) and math.isfinite(v),'comparison needs finite values')
        anchor=r['anchor']
        need(anchor and norm(anchor) in norm(ev[k]['quote']),'value anchor not in cited quote')
        vals=numbers(anchor)
        need(len(vals)==1 and float(vals[0])==v,'comparison anchor differs from source value')
        source_label=r.get('source_label',r['label']);label_key=r.get('label_id',k)
        need(norm(source_label) and label_key in ir['panels'][2]['evidence_ids'] and norm(source_label) in norm(ev[label_key]['quote']),'uncited group label')
        need(norm(source_label) in norm(anchor) or (r.get('label_id') and str(r.get('association_note','')).strip()),'label and value need a shared anchor or explicit association note')
        if norm(source_label)!=norm(r['label']):need(r.get('label_note'),'document abbreviated or translated label')
        need(has_unit(unit,ev[k]['quote']) or (r.get('unit_note','').strip() and ev[k]['source_id']==ev[comp['unit_id']]['source_id']),'cite row unit or document shared column unit')
    need([p['role'] for p in ir['panels']]==['question','method','result','conclusion'],'comparison needs question, method, result and conclusion in order')
    import limits
    limits.inspect(ir,ev,has_unit,norm,numbers)
    if ir['panels'][2].get('metric'):
        m=ir['panels'][2]['metric']
        need(norm(m['unit'])==norm(unit) and [float(v) for v in numbers(m['value'])]==[r['value'] for r in rows],'metric and bars disagree')
    return [check('result groups, units and magnitude anchors',True)]
def inspect_svg(ir,nodes,out):
    if not (ir['mode']=='abstract' and ir.get('comparison')):return []
    c=ir['comparison'];values=c['items']
    left,right=(float(nodes['result-axis'].get(k)) for k in ('x1','x2'))
    zero=float(nodes['result-zero'].get('x1'))
    ext=[0]+[v for r in values for v in [r['value'],*r.get('limits',[])]]
    lo,hi=min(ext),max(ext)
    if lo==hi:lo,hi=-1,1
    per=(hi-lo)/(right-left)
    checks=[check('unit and zero axis',nodes['result-unit'].text==c['unit'] and nodes['result-origin'].text=='0' and
        math.isclose(zero,float(nodes['result-zero'].get('x2'))) and math.isclose(left-lo/per,zero))]
    data=[]
    for i,r in enumerate(values):
        k='magnitude-'+str(i);bar=nodes[k]
        if bar.tag.endswith('circle'):
            v=0;ok=float(bar.get('r'))>0 and math.isclose(float(bar.get('cx')),zero) and r['value']==0
        else:
            x=float(bar.get('x'));y=x+float(bar.get('width'))
            v=((y-zero) if math.isclose(x,zero,abs_tol=1e-7) else (x-zero))*per
            ok=y>x and (math.isclose(x,zero) or math.isclose(y,zero)) and r['value']!=0
        correct=ok and math.isclose(v,r['value'],rel_tol=1e-7,abs_tol=1e-10) and nodes[k+'-value'].text==str(r['value']) and nodes[k+'-label'].text==r['label'] and bar.get('data-evidence')==r['evidence_id']
        checks.append(check('signed geometry and label '+k,correct))
        import limits
        limits.verify(nodes,k,r,left,lo,per)
        data.append(dict(**r,mark_id=k,recovered=v))
    if c.get('interval_label'):need(nodes['interval-meaning'].text==c['interval_label'],'interval label missing')
    save(out/'comparison.json',dict(points=data,unit=c['unit'],baseline=0,zero_x=zero))
    return checks
