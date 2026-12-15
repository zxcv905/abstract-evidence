"""Editable one-page comparison with narrative context and a shared zero baseline."""
from xml.etree import ElementTree as ET
from PIL import ImageFont
from .graphics import element,tag,_font
from .abstract import wrap
from .core import dump,check
def render(ir,out):
    c=ir['canvas'];p=ir['panels'];comp=ir['comparison'];rows=comp['items']
    W=960;H=W*c['height_mm']/c['width_mm']
    if H<450 or H>980:raise ValueError('comparison layout needs a landscape or square canvas, 0.98 to 2.13 width/height')
    labels=[ir['title'],ir.get('takeaway',''),comp['unit'],comp.get('interval_label',''),'0123456789.']
    labels.extend(t for a in p for t in [a['heading'],a['claim'],*a.get('bullets',[])])
    labels.extend(str(t) for a in rows for t in (a['value'],a['label']))
    family,font_path,font_info=_font(' '.join(labels),c.get('font_family','DejaVu Sans'),c.get('allow_font_fallback',True))
    font=ImageFont.truetype(font_path,size=100)
    root=ET.Element(tag('svg'),{'width':str(c['width_mm'])+'mm','height':str(c['height_mm'])+'mm','viewBox':f'0 0 {W} {H}','id':'graphical-abstract'})
    bg=element(root,'g',id='layer-paper')
    ink='#122f44';green='#096b62';blue='#285b86';slate='#425d70';muted='#cededc';white='#ffffff'
    element(bg,'rect',x=0,y=0,width=W,height=H,fill=white)
    frame=element(root,'g',id='layer-header')
    boxes={};sizes=[]
    def text(g,k,t,x,y,fs,color=ink,bold=False,anchor='start',maxw=None):
        if maxw:fs=min(fs,maxw*100/max(font.getlength(t)*1.05,1))
        if fs<14:raise ValueError('shorten label '+k)
        sizes.append(fs)
        return element(g,'text',id=k,x=x,y=y,font_size=fs,font_family=family,font_weight='bold' if bold else 'normal',text_anchor=anchor,fill=color,_text=t)
    def para(g,k,t,x,y,w,maxh,size,color=ink):
        if not t:return y
        for f in range(size,14,-1):
            lines=wrap(t,w-6,f,font_path)
            if len(lines)*f*1.26<=maxh and all(font.getlength(z)*f/100<=w+1 for z in lines):break
        else:raise ValueError('shorten body copy '+k)
        for j,line in enumerate(lines):
            text(g,f'{k}-{j}',line,x,y+f,f,color);y+=f*1.26
        return y
    element(frame,'rect',x=33,y=24,width=6,height=34,fill=green)
    text(frame,'figure-title',ir['title'],56,51,32,ink,True,maxw=865)
    element(frame,'line',x1=33,x2=927,y1=78,y2=78,stroke=muted,stroke_width=1.6)
    top=97;foot=H-116;mid=(top+foot)/2
    for i,(item,b) in enumerate(zip(p,[(33,top,330,mid-top-6),(33,mid+6,330,foot-mid-16),(388,top,539,foot-top-10),(0,foot,W,116)])):
        x,y,w,h=b;k=item['id'];boxes[k]=b
        g=element(root,'g',id=k,data_role=item['role'],data_evidence=','.join(item['evidence_ids']))
        body=' '.join([item['claim'],*item.get('bullets',[])])
        if i!=2 and item.get('metric'):
            m=item['metric'];body+=' '+str(m['value'])+' '+m.get('unit','')
        if i==3:
            element(g,'rect',x=x,y=y,width=w,height=h,fill=ink)
            text(g,k+'-heading','04   '+item['heading'],33,y+34,16,'#94e4d6',True,maxw=182)
            para(g,k+'-claim',body,230,y+12,690,56,22,white)
            para(g,'takeaway',ir.get('takeaway',''),33,y+68,886,43,16,'#cae4ec')
            continue
        if i==2:
            element(g,'rect',x=x,y=y,width=w,height=h,rx=8,fill='#eef6f5')
            x+=22;w-=44;y+=9;h-=18
        text(g,k+'-number',f'{i+1:02}',x,y+24,16,green,True)
        text(g,k+'-heading',item['heading'],x+36,y+24,19,ink,True,maxw=w-40)
        if i<2:
            para(g,k+'-claim',body,x,y+35,w-10,h-40,20)
            if i==0:element(g,'line',x1=x,x2=x+w-14,y1=mid,y2=mid,stroke=muted,stroke_width=1.4)
            continue
        end=para(g,k+'-claim',body,x,y+34,w,68,18,slate)
        unit_y=end+21
        text(g,'result-unit',comp['unit'],x,unit_y,16,green,True,maxw=w)
        if comp.get('interval_label'):
            text(g,'interval-meaning',comp['interval_label'],x+w,unit_y,16,ink,True,'end',w*.55)
        nums=[v for r in rows for v in [r['value'],*r.get('limits',[])]]
        low=min(0,*nums);high=max(0,*nums)
        if low==high:low,high=-1,1
        valcol=max(62,max(font.getlength(str(v))*.19+8 for v in nums))
        left=x+137;full=w-137-valcol-12;pitch=(y+h-unit_y-34)/len(rows)
        if pitch<25 or full<150:raise ValueError('insufficient plot area, enlarge canvas or shorten result')
        px=lambda v:left+full*((v-low)/(high-low))
        z=px(0);bottom=y+h-23
        element(g,'line',id='result-axis',x1=left,x2=left+full,y1=bottom,y2=bottom,stroke='#9bb8b8',stroke_width=1.25)
        element(g,'line',id='result-zero',x1=z,x2=z,y1=unit_y+9,y2=bottom,stroke=ink,stroke_width=1.5)
        text(g,'result-origin','0',z,bottom+17,14,ink,False,'middle')
        for j,r in enumerate(rows):
            name='magnitude-'+str(j);cy=unit_y+10+(j+.5)*pitch;bh=min(31,pitch*.54)
            text(g,name+'-label',r['label'],left-12,cy+5,16,ink,False,'end',124)
            v=r['value'];stop=px(v)
            if v==0:
                element(g,'circle',id=name,cx=z,cy=cy,r=5,fill=white,stroke=ink,stroke_width=2.5,data_evidence=r['evidence_id'])
            else:
                element(g,'rect',id=name,x=min(z,stop),y=cy-bh/2,width=abs(stop-z),height=bh,fill='#a74928' if v<0 else green,data_evidence=r['evidence_id'])
            import limits
            limits.draw(element,g,name,r,px,cy,bh)
            text(g,name+'-value',str(v),x+w-1,cy+6,19,ink,True,'end',valcol)
    ET.ElementTree(root).write(out/'figure.svg',encoding='utf-8',xml_declaration=True)
    dump(out/'layout.json',dict(panel_boxes=boxes,panel_order=list(boxes),font=font_info,thumbnail_test=dict(width_px=480,minimum_text_px=min(sizes)*.5)))
    return dict(checks=[check('source-bound editable comparison bars',True)],changes=[dict(change='Question and method lead to directly labelled values and a scoped conclusion')])
