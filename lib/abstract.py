"""Deterministic single-page graphical-abstract renderer; no scientific text extraction."""
import json, math
import xml.etree.ElementTree as ET
from pathlib import Path
from .core import check, dump
from .graphics import element, tag, _font, _wrap
ROLES=['question','method','result','conclusion']
COLORS={'question':'#e8f1f8','method':'#eef3e8','result':'#fff2d9','conclusion':'#f1e9f6'}

def wrap(text,width,size,font_path):
    lines=_wrap(text,width,size,font_path); fixed=[]
    closing=set('，。；：？！、）】}》%,.;:?!')
    for line in lines:
        stripped=line.strip()
        if fixed and stripped and len(stripped)<=2 and all(ch in closing for ch in stripped) and fixed[-1].strip():
            previous=fixed.pop().rstrip(); line=previous[-1]+stripped
            if previous[:-1].strip(): fixed.append(previous[:-1])
        fixed.append(line)
    return fixed

def render(ir,out):
    if ir.get('comparison'):
        from .comparison import render as compare
        return compare(ir,out)
    out=Path(out); canvas=ir['canvas']; W=float(canvas['width_mm'])*4; H=float(canvas['height_mm'])*4
    panels=ir['panels']; n=len(panels)
    all_text=ir.get('title','')+' '+ir.get('takeaway','')+' '+' '.join(p.get('heading','')+' '+p.get('claim','')+' '+' '.join(p.get('bullets',[])) for p in panels)
    family,font_path,font_report=_font(all_text,canvas.get('font_family','DejaVu Sans'),canvas.get('allow_font_fallback',True))
    root=ET.Element(tag('svg'),{'id':'graphical-abstract','width':f"{canvas['width_mm']}mm",'height':f"{canvas['height_mm']}mm",'viewBox':f'0 0 {W:g} {H:g}','version':'1.1'})
    defs=element(root,'defs',id='definitions'); marker=element(defs,'marker',id='arrow',refX=9,refY=5,markerWidth=12,markerHeight=12,markerUnits='userSpaceOnUse',orient='auto-start-reverse');element(marker,'path',d='M0 0 L10 5 L0 10 Z',fill='#425466')
    layers={name:element(root,'g',id='layer-'+name) for name in ['background','panels','connectors','text','takeaway']}
    element(layers['background'],'rect',id='canvas-background',x=0,y=0,width=W,height=H,fill='#ffffff')
    title_size=32
    while title_size>22 and len(wrap(ir.get('title',''),W-72,title_size,font_path))>1: title_size-=1
    title_lines=wrap(ir.get('title',''),W-72,title_size,font_path)
    if len(title_lines)>2: raise ValueError('Title exceeds the two-line canvas header')
    title_node=element(layers['text'],'text',id='figure-title',x=36,y=38,font_family=family,font_size=title_size,font_weight='bold',fill='#172033')
    for j,line in enumerate(title_lines): element(title_node,'tspan',id=f'figure-title-line-{j}',x=36,dy=0 if j==0 else title_size*1.12,_text=line)
    gap=48; margin=36; top=82 if len(title_lines)==1 else 108; bottom=H-100; pw=(W-2*margin-gap*(n-1))/n
    if pw<150: raise ValueError('Too many panels for a legible single-page abstract')
    boxes={}; font_sizes=[]; overflow=[]
    for i,p in enumerate(panels):
        x=margin+i*(pw+gap); y=top; h=bottom-top; pid=p['id']; boxes[pid]=[x,y,pw,h]
        group=element(layers['panels'],'g',id=pid,data_role=p['role'],data_evidence=','.join(p.get('evidence_ids',[])))
        element(group,'rect',id=pid+'-frame',x=x,y=y,width=pw,height=h,rx=14,fill=COLORS.get(p['role'],'#f4f6f8'),stroke='#425466',stroke_width=1.5)
        element(group,'circle',id=pid+'-number',cx=x+27,cy=y+28,r=17,fill='#294c60')
        element(layers['text'],'text',id=pid+'-number-label',x=x+27,y=y+35,text_anchor='middle',font_family=family,font_size=19,font_weight='bold',fill='#ffffff',_text=i+1)
        heading=p.get('heading',p['role'].title()); size=20; font_sizes.append(size)
        lines=wrap(heading,pw-72,size,font_path)
        if len(lines)>2: raise ValueError(f'Heading overflow in {pid}')
        tx=element(layers['text'],'text',id=pid+'-heading',x=x+52,y=y+30,font_family=family,font_size=size,font_weight='bold',fill='#172033')
        for j,line in enumerate(lines): element(tx,'tspan',id=f'{pid}-heading-line-{j}',x=x+52,dy=0 if j==0 else size*1.12,_text=line)
        cursor=y+75+max(0,len(lines)-1)*size*1.15; body_size=19; font_sizes.append(body_size)
        claim=p.get('claim','').strip()
        if claim:
            lines=wrap(claim,pw-32,body_size,font_path)
            tx=element(layers['text'],'text',id=pid+'-claim',x=x+16,y=cursor,font_family=family,font_size=body_size,font_weight='bold',fill='#243746')
            for j,line in enumerate(lines): element(tx,'tspan',id=f'{pid}-claim-line-{j}',x=x+16,dy=0 if j==0 else body_size*1.25,_text=line)
            cursor+=len(lines)*body_size*1.25+12
        for bidx,bullet in enumerate(p.get('bullets',[])):
            lines=wrap(bullet,pw-52,body_size,font_path)
            lines=[('• ' if j==0 else '  ')+line for j,line in enumerate(lines)]
            tx=element(layers['text'],'text',id=f'{pid}-bullet-{bidx}',x=x+17,y=cursor,font_family=family,font_size=body_size,fill='#334155')
            for j,line in enumerate(lines): element(tx,'tspan',id=f'{pid}-bullet-{bidx}-line-{j}',x=x+17,dy=0 if j==0 else body_size*1.23,_text=line)
            cursor+=len(lines)*body_size*1.23+8
        metric=p.get('metric')
        if metric:
            value=str(metric.get('value',''))+(' '+metric.get('unit','') if metric.get('unit') else '')
            metric_size=27; font_sizes.append(metric_size)
            lines=wrap(value,pw-32,metric_size,font_path)
            tx=element(layers['text'],'text',id=pid+'-metric',x=x+16,y=cursor+18,font_family=family,font_size=metric_size,font_weight='bold',fill='#8a4b08',data_evidence=','.join(metric.get('evidence_ids',[])))
            for j,line in enumerate(lines): element(tx,'tspan',id=f'{pid}-metric-line-{j}',x=x+16,dy=0 if j==0 else metric_size*1.1,_text=line)
            cursor+=len(lines)*metric_size*1.1+24
        if cursor>y+h-12: overflow.append({'panel':pid,'required_bottom':cursor,'available_bottom':y+h-12})
        if i<n-1:
            x1=x+pw+7; x2=x+pw+gap-8; yy=y+h/2
            element(layers['connectors'],'path',id=f'panel-link-{i+1}',d=f'M{x1:g} {yy:g} L{x2:g} {yy:g}',fill='none',stroke='#425466',stroke_width=2.2,marker_end='url(#arrow)')
    take=ir.get('takeaway','').strip(); take_size=21; font_sizes.append(take_size)
    element(layers['takeaway'],'rect',id='takeaway-band',x=36,y=H-76,width=W-72,height=52,rx=12,fill='#172033')
    lines=wrap(take,W-100,take_size,font_path)
    if len(lines)>2: raise ValueError('Takeaway exceeds the single-page conclusion band')
    tx=element(layers['takeaway'],'text',id='takeaway-text',x=54,y=H-43,font_family=family,font_size=take_size,font_weight='bold',fill='#ffffff')
    for j,line in enumerate(lines):element(tx,'tspan',id=f'takeaway-line-{j}',x=54,dy=0 if j==0 else take_size*1.15,_text=line)
    if overflow: raise ValueError('Panel text overflow: '+json.dumps(overflow))
    from xml.etree.ElementTree import ElementTree
    ElementTree(root).write(out/'figure.svg',encoding='utf-8',xml_declaration=True)
    thumb_scale=480/W; min_thumb=min(font_sizes)*thumb_scale
    dump(out/'layout.json',{'panel_boxes':boxes,'panel_order':[p['id'] for p in panels],'font':font_report,'thumbnail_test':{'width_px':480,'minimum_text_px':min_thumb,'criterion':'>= 7 px at 480 px width'}})
    checks=[check('single-page four-role reading order',[p['role'] for p in panels]==ROLES,[p['role'] for p in panels]),
            check('panel text bounds',True,{'panels':len(panels)}),check('thumbnail text size',min_thumb>=7,{'minimum_text_px':min_thumb,'thumbnail_width_px':480}),
            check('editable SVG text',True,{'text_elements':sum(1 for _ in root.iter(tag('text')))})]
    return {'checks':checks,'changes':[{'change':'Generated evidence-linked four-panel graphical abstract','human_confirmation':'not_obtained'}]}
