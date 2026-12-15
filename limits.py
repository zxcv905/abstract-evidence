"""Plot only explicitly reported endpoint intervals at the signed value scale."""
from quality import need
import math
def inspect(ir,ev,has_unit,norm,numbers):
    comp=ir['comparison'];rows=comp['items']
    if not any('limits' in x for x in rows):return
    refs=ir['panels'][2]['evidence_ids'];meaning=comp.get('interval_label','')
    need(meaning and any(norm(meaning) in norm(ev[k]['quote']) for k in refs),'explicit interval meaning required')
    for x in rows:
        bounds=x.get('limits')
        need(bounds and len(bounds)==2 and all(type(v) in (int,float) and math.isfinite(v) for v in bounds),'supply a pair of finite interval endpoints for each group')
        k=x['limits_id'];anchor=x['limits_anchor']
        need(k in refs and norm(anchor) in norm(ev[k]['quote']) and norm(x.get('source_label',x['label'])) in norm(anchor),'anchor group and interval in cited result')
        need([float(y) for y in numbers(anchor)]==bounds and has_unit(comp['unit'],anchor),'limits differ from quoted numbers or units')
        need(bounds[0]<=x['value']<=bounds[1],'reported interval does not contain central estimate')
def draw(element,g,name,row,px,cy,bh):
    if 'limits' not in row:return
    a,b=map(px,row['limits'])
    for key,x,y,u,v in [('span',a,cy,b,cy),('low',a,cy-6,a,cy+6),('high',b,cy-6,b,cy+6)]:
        for suffix,c,w in [('-halo','white',5),('','#142c3f',2.4)]:
            element(g,'line',id=name+'-'+key+suffix,x1=x,x2=u,y1=y,y2=v,stroke=c,stroke_width=w,data_evidence=row['limits_id'])
def verify(nodes,k,r,left,lo,per):
    if 'limits' not in r:return
    span=nodes[k+'-span']
    for tag,key,val in zip(('low','high'),('x1','x2'),r['limits']):
        cap=nodes[k+'-'+tag]
        x=float(span.get(key))
        need(all(math.isclose(float(cap.get(z)),x) for z in ('x1','x2')) and math.isclose(lo+(x-left)*per,val,abs_tol=1e-7),'interval geometry mismatch')
        need(cap.get('data-evidence')==r['limits_id'],'lost interval source')
