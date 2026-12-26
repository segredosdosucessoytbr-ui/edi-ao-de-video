# objetos do vídeo 8. 1 unidade = 10 cm.
import bpy,bmesh,random,os
from math import *
from mathutils import Vector,Matrix
D='/root/v8/';NP=D+'npm/'
def nm(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;return m,t,t.nodes['Principled BSDF']
def no(t,k,ent=None,**v):
    n=t.nodes.new(k)
    for a,b in v.items():
        if a[0]=='i' and a[1:].isdigit():n.inputs[int(a[1:])].default_value=b
        else:setattr(n,a,b)
    for a,b in (ent or {}).items():lig(t,b,n.inputs[a])
    return n
def lig(t,v,s):
    if hasattr(v,'links') or hasattr(v,'is_output'):t.links.new(v,s)
    else:s.default_value=v
def img(t,f,co,sp='sRGB',box=False):
    i=no(t,'ShaderNodeTexImage',interpolation='Cubic');i.image=bpy.data.images.load(f,check_existing=True);i.image.colorspace_settings.name=sp
    if box:i.projection='BOX';i.projection_blend=.2
    t.links.new(co,i.inputs[0]);return i.outputs[0]
def mp(t,co,s=(1,1,1),l=(0,0,0),r=(0,0,0)):
    q=no(t,'ShaderNodeMapping');q.inputs['Scale'].default_value=s;q.inputs['Location'].default_value=l;q.inputs['Rotation'].default_value=r;t.links.new(co,q.inputs[0]);return q.outputs[0]
def obc(t):return no(t,'ShaderNodeTexCoord').outputs['Object']
def uvc(t):return no(t,'ShaderNodeTexCoord').outputs['UV']
def nz(t,co,e,det=6,ro=.6):
    q=no(t,'ShaderNodeTexNoise');q.inputs['Scale'].default_value=e;q.inputs['Detail'].default_value=det;q.inputs['Roughness'].default_value=ro;t.links.new(co,q.inputs[0]);return q.outputs[0]
def rampa(t,f,pts):
    r=no(t,'ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(pts):e.new(.5)
    for q,(p,c) in zip(e,pts):q.position=p;q.color=(c,c,c,1) if not hasattr(c,'__len__') else (*c,1)
    t.links.new(f,r.inputs[0]);return r.outputs[0]
def mix(t,a,b,f,modo='MIX'):
    m=no(t,'ShaderNodeMix',data_type='RGBA',blend_type=modo)
    for s,v in((0,f),(6,a),(7,b)):
        if hasattr(v,'links'):t.links.new(v,m.inputs[s])
        else:m.inputs[s].default_value=v if s==0 else((v,v,v,1) if not hasattr(v,'__len__') else (*v,1))
    return m.outputs[2]
def bump(t,h,st,di,n=None):
    b=no(t,'ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;t.links.new(h,b.inputs['Height'])
    if n:t.links.new(n,b.inputs['Normal'])
    return b.outputs[0]
def metal(n,cor,sujo,cab=None,seed=0,ru=(.24,.46)):
    m,t,b=nm(n);o=obc(t);b.inputs['Metallic'].default_value=1
    ri=img(t,D+'bl/tx_risco.png',mp(t,o,(1.55,1.55,1.55),(seed*.37,seed*.21,.1),(0,0,seed*.9)),'Non-Color',True);r2=img(t,D+'bl/tx_risco.png',mp(t,o,(3.3,3.3,3.3),(seed*.17,.4,.3),(0,0,1.9+seed)),'Non-Color',True)
    ma=img(t,D+'bl/tx_mancha.png',mp(t,o,(1.7,1.7,1.7),(seed*.3,.2,0)),'Non-Color',True)
    ao=no(t,'ShaderNodeAmbientOcclusion',samples=4);ao.inputs['Distance'].default_value=.03;s=rampa(t,ao.outputs[1],[(.35,1.),(.85,0.)])
    c=mix(t,cor,tuple(x*.62 for x in cor),rampa(t,ma,[(.35,0.),(.7,1.)]));c=mix(t,c,tuple(min(1,x*1.18) for x in cor),ri);c=mix(t,c,sujo,s);t.links.new(c,b.inputs['Base Color'])
    f=rampa(t,ma,[(.3,ru[0]),(.72,ru[1])]);f=mix(t,f,.62,mix(t,ri,r2,.4));t.links.new(f,b.inputs['Roughness'])
    h=bump(t,ri,-.35,.0022);h=bump(t,r2,-.22,.0014,h)
    if cab is not None:
        tc=no(t,'ShaderNodeSeparateXYZ',{0:no(t,'ShaderNodeTexCoord').outputs['Normal']}).outputs[2];xy=no(t,'ShaderNodeSeparateXYZ',{0:o});sg=no(t,'ShaderNodeMath',{0:tc},operation='SIGN').outputs[0]
        cb=no(t,'ShaderNodeCombineXYZ',{0:no(t,'ShaderNodeMath',{0:xy.outputs[0],1:sg},operation='MULTIPLY').outputs[0],1:xy.outputs[1]}).outputs[0]
        i=img(t,D+f'bl/tx_cab{cab}.png',mp(t,cb,(2.5,2.5,2.5),(.5,.5,0)),'Non-Color');[setattr(x,'extension','EXTEND') for x in t.nodes if x.type=='TEX_IMAGE' and 'cab' in x.image.name];h=bump(t,i,.9,.012,h)
        t.links.new(mix(t,c,sujo,rampa(t,i,[(.15,.85),(.42,0.)])),b.inputs['Base Color'])
    t.links.new(h,b.inputs['Normal']);return m
def curva(outl,holes,ext,bev,m,nome):
    cu=bpy.data.curves.new(nome,'CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=ext-bev;cu.bevel_depth=bev;cu.bevel_resolution=2;cu.offset=-bev
    for P in [outl]+holes:
        s=cu.splines.new('POLY');s.points.add(len(P)-1);s.use_cyclic_u=True
        for q,p in zip(s.points,P):q.co=(*p,0,1)
    o=bpy.data.objects.new(nome,cu);bpy.context.scene.collection.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);o=bpy.data.objects.new(nome,me);bpy.context.scene.collection.objects.link(o);me.materials.clear();me.materials.append(m)
    return o
def liso(o,ang=35):
    for p in o.data.polygons:p.use_smooth=True
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for e in bm.edges:e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<radians(ang)
    bm.to_mesh(o.data);bm.free()
def circ(cx,cy,r,n=40,a0=0,a1=2*pi):return [(cx+r*cos(a0+(a1-a0)*i/n),cy+r*sin(a0+(a1-a0)*i/n)) for i in range(n)]
def rrect(hw,hh,r,cx=0,cy=0,n=8):
    P=[]
    for sx,sy,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):P+=[(cx+sx*(hw-r)+r*cos(radians(a+90*i/n)),cy+sy*(hh-r)+r*sin(radians(a+90*i/n))) for i in range(n+1)]
    return P
def chave(tipo,m,seed,ext=.0115):
    """furo na origem; lâmina para -Y"""
    r=random.Random(seed)
    L=(.62,.60,.40)[tipo];w=(.045,.043,.032)[tipo]
    if tipo==0:cab=[(p[0],p[1]-.085) for p in rrect(.125,.120,.055)]
    elif tipo==1:cab=circ(0,-.080,.130,56,radians(-70),radians(250))
    else:cab=[(p[0],p[1]-.055) for p in rrect(.085,.085,.045)]
    yb=min(p[1] for p in cab);y1=yb+.012-L+.0
    # lâmina: lado liso à esquerda, dentes à direita
    lam=[(-w-.018,yb+.004),(-w-.018,yb-.03),(-w,yb-.036),(-w,y1+.03),(-w*.35,y1),(w*.1,y1)]
    d=[];y=y1+.028;x=w
    while y<yb-.09:
        pr=r.uniform(.008,.040);d+=[(x-pr,y),(x-pr,y+.016)];y+=.016+.021
    lam+=[(w*.6,y1+.014)]+d+[(w,yb-.055),(w,yb-.036),(w+.018,yb-.03),(w+.018,yb+.004)]
    if tipo==1:
        a=radians(-70);cab=[p for p in cab if p[1]>yb+.012 or abs(p[0])>w+.02];top=cab
        O=sorted(cab,key=lambda p:0) ;O=cab+lam
        i0=0
    else:
        ys=min(p[1] for p in cab);baixo=[i for i,p in enumerate(cab) if p[1]<ys+1e-6]
        # abre o contorno embaixo
        esq=[p for p in cab if not(p[1]<ys+1e-6)];k=[i for i,p in enumerate(cab) if p[1]<ys+1e-6];O=cab[k[len(k)//2]:]+cab[:k[len(k)//2]];O=O+lam
    furo=circ(0,0,.040,28) if tipo!=0 else [(p[0]*1.0,p[1]) for p in rrect(.060,.030,.029)]
    o=curva(O,[furo],ext,.0035,m,f'chave{tipo}{seed}')
    for s in(1,-1):          # canal fresado da lâmina
        bpy.ops.mesh.primitive_cube_add(size=1,location=(-w*.30,yb-L/2-.012,s*ext));c=bpy.context.object;c.scale=(w*.42,L,ext*.95);c.display_type='WIRE'
        b=o.modifiers.new('b','BOOLEAN');b.operation='DIFFERENCE';b.object=c;b.solver='EXACT'
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for q in list(o.modifiers):bpy.data.objects.remove(q.object)
    o.modifiers.clear();o.data=me;me.materials.clear();me.materials.append(m)
    for p in me.polygons:p.material_index=0
    liso(o,30);return o
def tubo(P,r,m,nome,cyc=False,res=6):
    cu=bpy.data.curves.new(nome,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True;s=cu.splines.new('POLY');s.points.add(len(P)-1);s.use_cyclic_u=cyc;s.use_smooth=True
    for q,a in zip(s.points,P):q.co=(*a,1)
    o=bpy.data.objects.new(nome,cu);bpy.context.scene.collection.objects.link(o);cu.materials.append(m);return o
def junta(o,filhos):
    for f in filhos:f.parent=o
def molho():
    """devolve lista [aro, k0, k1, k2, k3, couro], furos na origem de cada um"""
    niq=metal('niquel',(.60,.565,.50),(.10,.085,.065),0,1);lat=metal('latao',(.70,.50,.23),(.12,.075,.035),1,2,(.26,.5));n3=metal('niquel3',(.58,.55,.50),(.10,.085,.07),2,3);aco=metal('aco',(.56,.56,.55),(.08,.07,.06),None,4,(.16,.34))
    niq2=metal('niquel2',(.55,.51,.44),(.09,.075,.06),2,5,(.3,.52))
    K=[chave(0,niq,1),chave(1,lat,2),chave(0,niq2,7),chave(2,n3,4,.009)]
    H=[]                                   # argola dupla
    for i in range(301):
        a=2*pi*2.15*i/300;z=-.0115+.023*min(1,max(0,(a-2*pi*.92)/(2*pi*.30)));H.append((.150*cos(a+.6),.150*sin(a+.6),z))
    aro=tubo(H,.0112,aco,'aro')
    cm,t,b=nm('couro');o=obc(t);n1=nz(t,mp(t,o,(1,1,1)),9,6);vo=no(t,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');vo.inputs['Scale'].default_value=75;t.links.new(mix(t,o,nz(t,o,25),.04),vo.inputs[0])
    ri=img(t,D+'bl/tx_risco.png',mp(t,o,(1.1,1.1,1.1),(.3,.6,0)),'Non-Color',True)
    c=rampa(t,n1,[(.3,(.115,.040,.016)),(.7,(.235,.095,.038))]);c=mix(t,c,(.36,.19,.10),mix(t,0.,ri,.55));ao=no(t,'ShaderNodeNewGeometry').outputs['Pointiness'];c=mix(t,c,(.40,.22,.12),rampa(t,ao,[(.52,0.),(.60,.8)]))
    t.links.new(c,b.inputs['Base Color']);t.links.new(rampa(t,n1,[(.3,.42),(.7,.66)]),b.inputs['Roughness']);h=bump(t,rampa(t,vo.outputs[0],[(0,0.),(.12,1.)]),.35,.006);h=bump(t,ri,-.4,.004,h);t.links.new(h,b.inputs['Normal'])
    Q=[]                                   # etiqueta de couro em gota
    for i in range(80):
        a=2*pi*i/80;y=-.36+.42*cos(a);wd=.155*(1-.52*((y+.78)/.84)**2.2);Q.append((copysign(abs(sin(a))**.72,sin(a))*wd,y))
    ti=curva(Q[::-1],[circ(0,0,.030,24)],.0175,.007,cm,'couro')
    bm=bmesh.new();bm.from_mesh(ti.data);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.05],cuts=2,use_grid_fill=False);bm.to_mesh(ti.data);bm.free()
    for v in ti.data.vertices:v.co.z+=.05*((v.co.y+.36)/.42)**2*.55-.02+.012*sin(v.co.x*14)
    liso(ti,50)
    fm,t,b=nm('linha');b.inputs['Base Color'].default_value=(.50,.40,.27,1);b.inputs['Roughness'].default_value=.9;S=[]
    q=[]
    for i in range(400):
        a=2*pi*i/400;y=-.36+.375*cos(a);wd=.125*(1-.52*((y+.78)/.84)**2.2);q.append((copysign(abs(sin(a))**.72,sin(a))*wd,y))
    ac=0;seg=[];P0=q[0]
    for i in range(1,400):
        ac+=hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);z=.05*((q[i][1]+.36)/.42)**2*.55-.02+.012*sin(q[i][0]*14)+.0175
        if ac%.038<.026:seg.append((*q[i],z))
        else:
            if len(seg)>2 and hypot(seg[0][0],seg[0][1])>.06:seg[0]=(*seg[0][:2],seg[0][2]-.004);seg[-1]=(*seg[-1][:2],seg[-1][2]-.004);S.append(tubo(seg,.0042,fm,'pt',res=3));S.append(tubo([(x,y,z-.035) for x,y,z in seg],.0042,fm,'pt',res=3))
            seg=[]
    il=tubo([(.036*cos(2*pi*i/40),.036*sin(2*pi*i/40),.0262) for i in range(40)],.009,lat,'ilhos',True);junta(ti,S+[il]);return [aro]+K+[ti]
def baguete():
    p=NP+'ambientcg-models/3DBread011/LQ-2K-JPG/3DBread011_LQ-2K-JPG';bpy.ops.wm.obj_import(filepath=p+'.obj',forward_axis='Y',up_axis='Z');o=bpy.context.object;o.name='baguete'
    M=Matrix.Rotation(radians(float(os.environ.get('ROLA','25'))),4,'X')@Matrix(((27.,0,0,.15),(0,0,-15.,0),(0,14.2,0,-.27),(0,0,0,1)));o.data.transform(M);o.matrix_world=Matrix();v=o.data.vertices
    for q in v:q.co.y+=.10*sin(q.co.x*.55+.4)-.03;q.co.z*=1.0-.06*abs(q.co.x)/3       # leve curva
    s=o.modifiers.new('s','SUBSURF');s.levels=2;s.render_levels=3;s.boundary_smooth='PRESERVE_CORNERS'
    m,t,b=nm('pao');u=uvc(t);c=img(t,p+'_Color.jpg',u);oc=obc(t);a=img(t,p+'_AmbientOcclusion.jpg',u,'Non-Color')
    g=no(t,'ShaderNodeGamma');g.inputs[1].default_value=1.0;t.links.new(c,g.inputs[0]);hs=no(t,'ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.98;hs.inputs['Value'].default_value=1.45;t.links.new(g.outputs[0],hs.inputs['Color'])
    k=mix(t,hs.outputs[0],a,.6,'MULTIPLY');k=mix(t,k,(.17,.065,.018),rampa(t,nz(t,mp(t,oc,(.6,1,1)),2.2,5),[(.52,0.),(.85,.35)]))
    fa=img(t,NP+'polyhaven-textures-organic/flour/1k/flour_disp_1k.jpg',mp(t,oc,(.55,.55,.55)),'Non-Color',True);nn=no(t,'ShaderNodeSeparateXYZ',{0:no(t,'ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    pz=no(t,'ShaderNodeSeparateXYZ',{0:oc}).outputs[2];w=no(t,'ShaderNodeMath',{0:rampa(t,nz(t,mp(t,oc,(.8,1,1),(3,1,2)),3.2,8,.72),[(.53,0.),(.62,1.)]),1:rampa(t,pz,[(.02,0.),(.16,1.)])},operation='MULTIPLY').outputs[0]
    w=no(t,'ShaderNodeMath',{0:w,1:.62},operation='MULTIPLY').outputs[0];w=no(t,'ShaderNodeMath',{0:w,1:.55},operation='MULTIPLY').outputs[0];k=mix(t,k,(.80,.74,.64),w);t.links.new(k,b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.72;b.inputs['Specular IOR Level'].default_value=.35;b.inputs['Subsurface Weight'].default_value=.08;b.inputs['Subsurface Radius'].default_value=(.08,.04,.02);b.inputs['Subsurface Scale'].default_value=.4
    nr=no(t,'ShaderNodeNormalMap');nr.inputs['Strength'].default_value=1.0;t.links.new(img(t,p+'_NormalGL.jpg',u,'Non-Color'),nr.inputs['Color']);h=bump(t,nz(t,oc,16,8,.7),.5,.020,nr.outputs[0]);h=bump(t,nz(t,oc,60,4,.7),.35,.006,h);t.links.new(h,b.inputs['Normal'])
    o.data.materials.clear();o.data.materials.append(m)
    for q in o.data.polygons:q.use_smooth=True;q.material_index=0
    return o
def carregador():
    """bloco com pinos redondos (eixo Y = saída dos pinos), saída do cabo em -Y"""
    m,t,b=nm('plast');o=obc(t);ri=img(t,D+'bl/tx_risco.png',mp(t,o,(.9,.9,.9),(.2,.1,0)),'Non-Color',True);ma=img(t,D+'bl/tx_mancha.png',mp(t,o,(1.3,1.3,1.3)),'Non-Color',True)
    c=mix(t,(.70,.685,.65),(.60,.575,.52),rampa(t,ma,[(.42,0.),(.68,1.)]));c=mix(t,c,(.42,.39,.34),mix(t,0.,ri,.30));t.links.new(c,b.inputs['Base Color']);t.links.new(mix(t,.33,.58,mix(t,ma,ri,.35)),b.inputs['Roughness']);b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.05,.05,.045);b.inputs['Subsurface Scale'].default_value=.3
    h=bump(t,ri,-.3,.0025);h=bump(t,nz(t,o,140,2),.10,.0012,h);t.links.new(h,b.inputs['Normal'])
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name='bloco';o.scale=(.46,.50,.285);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);d=o.modifiers.new('b','BEVEL');d.width=.058;d.segments=8;o.data.materials.append(m);bpy.ops.object.modifier_apply(modifier='b');liso(o,60)
    es,t,b=nm('escuro');b.inputs['Base Color'].default_value=(.10,.095,.09,1);b.inputs['Roughness'].default_value=.6
    F=[]
    # junta do molde (linha) + inscrição cinza no lado de cima
    ln=[(p[0],.155,p[1]) for p in rrect(.2312,.1437,.058)];F.append(tubo(ln,.0016,es,'junta',True,2))
    for i,(tx,sz) in enumerate((('CHARGEUR USB-C',.034),('5 V = 3 A   20 W',.026),('100-240 V  50/60 Hz',.022))):
        cu=bpy.data.curves.new('t','FONT');cu.body=tx;cu.size=sz;cu.align_x='CENTER';cu.font=bpy.data.fonts.load(D+'f/Jost.ttf',check_existing=True);x=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(x);x.location=(0,-.03-.044*i,.1431);cu.materials.append(es);F.append(x)
    pi_=metal('pino',(.62,.60,.56),(.12,.10,.08),None,6,(.18,.36))
    def cil(r,y0,y1,x,m,bev):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=y1-y0,location=(x,(y0+y1)/2,0),rotation=(-pi/2,0,0));q=bpy.context.object;bpy.ops.object.transform_apply(location=False,rotation=True,scale=False);w=q.modifiers.new('b','BEVEL');w.width=bev;w.segments=3;w.limit_method='ANGLE';q.data.materials.append(m)
        for p in q.data.polygons:p.use_smooth=len(p.vertices)<6
        return q
    for x in(-.095,.095):F+=[cil(.0205,.24,.345,x,m,.004),cil(.0200,.34,.435,x,pi_,.012)]
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.30,0));q=bpy.context.object;q.scale=(.125,.17,.068);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);w=q.modifiers.new('b','BEVEL');w.width=.031;w.segments=6;q.data.materials.append(m);liso(q,60);F.append(q)
    for i in range(6):F.append(cil(.0275-.0012*i,-.386-.021*(i+1)+.004,-.386-.021*i,0,m,.004))
    junta(o,F);return o,m
def cabo(P,m):return tubo(P,.0175,m,'cabo',False,8)
def plugue(m):
    bpy.ops.mesh.primitive_cube_add(size=1);q=bpy.context.object;q.name='usb';q.scale=(.12,.21,.064);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);w=q.modifiers.new('b','BEVEL');w.width=.029;w.segments=6;q.data.materials.append(m);liso(q,60)
    ac=metal('usbm',(.6,.6,.59),(.1,.09,.08),None,8,(.2,.36));bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.135,0));p=bpy.context.object;p.scale=(.084,.07,.025);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);w=p.modifiers.new('b','BEVEL');w.width=.0118;w.segments=5;p.data.materials.append(ac);liso(p,60);p.parent=q
    return q
def piso():
    """parquet « bâton rompu » : cada lâmina recorta um trecho diferente do carvalho"""
    r=random.Random(11);W_,L_=.72,3.6;V=[];F=[];U=[];T=[];g=.004
    def lam(M):
        i=len(V);u0,v0=r.random(),r.random();s=.090;fl=r.random()<.5;tz=r.uniform(-.0035,.0035);b=.007
        for (x,y,z) in((g,g,-b),(L_-g,g,-b),(L_-g,W_-g,-b),(g,W_-g,-b),(g+b,g+b,0),(L_-g-b,g+b,0),(L_-g-b,W_-g-b,0),(g+b,W_-g-b,0)):
            V.append(tuple(M@Vector((x,y,z+tz))));a=(x,y) if not fl else (L_-x,W_-y);U.append((u0+a[0]*s,v0+a[1]*s))
        c=r.uniform(0,1)
        for f in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):F.append(tuple(i+k for k in f));T.append(c)
    n=int(L_/W_)
    for k in range(-14,15):
        for j in range(-4,5):
            # par de lâminas perpendiculares em degrau
            ox=k*W_+j*L_*1.0;oy=k*W_-j*L_*1.0
            lam(Matrix.Translation((ox,oy,0)));lam(Matrix.Translation((ox+L_+0*W_,oy+W_-L_,0))@Matrix.Translation((W_,0,0))@Matrix.Rotation(pi/2,4,'Z'))
    me=bpy.data.meshes.new('piso');me.from_pydata(V,[],F);ul=me.uv_layers.new();co=me.color_attributes.new('tom','FLOAT_COLOR','CORNER')
    for p in me.polygons:
        for li in p.loop_indices:ul.data[li].uv=U[me.loops[li].vertex_index];co.data[li].color=(T[p.index],)*3+(1,)
    m,t,b=nm('carvalho');u=uvc(t);o=obc(t);q=NP+'polyhaven-textures-wood-2/oak_wood_planks/2k/oak_wood_planks_'
    c=img(t,q+'diff_2k.jpg',u);at=no(t,'ShaderNodeVertexColor',layer_name='tom').outputs[0];hs=no(t,'ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.62;hs.inputs['Value'].default_value=.72;gm=no(t,'ShaderNodeGamma');gm.inputs[1].default_value=1.25;t.links.new(c,gm.inputs[0]);t.links.new(gm.outputs[0],hs.inputs['Color'])
    c=mix(t,hs.outputs[0],mix(t,(.62,.58,.53),(1.08,1.03,.96),at),1.,'MULTIPLY');fi=nz(t,mp(t,u,(26,420,1)),1.,5,.7);c=mix(t,c,rampa(t,fi,[(.30,.70),(.62,1.06)]),.55,'MULTIPLY')
    ri=img(t,D+'bl/tx_risco.png',mp(t,o,(.17,.17,.17),(.2,.3,0)),'Non-Color');c=mix(t,c,(.42,.30,.20),mix(t,0.,ri,.16))
    ao=no(t,'ShaderNodeAmbientOcclusion',samples=4);ao.inputs['Distance'].default_value=.03;c=mix(t,c,(.035,.022,.014),rampa(t,ao.outputs[1],[(.45,.9),(.93,0.)]));t.links.new(c,b.inputs['Base Color'])
    f=rampa(t,nz(t,o,1.6,7,.65),[(.32,.30),(.70,.50)]);f=mix(t,f,.62,mix(t,0.,ri,.5));t.links.new(f,b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.42
    h=bump(t,fi,.30,.0035);h=bump(t,img(t,q+'disp_2k.jpg',u,'Non-Color'),.5,.012,h);h=bump(t,nz(t,o,1.1,2),.25,.02,h);t.links.new(h,b.inputs['Normal'])
    me.materials.append(m);ob=bpy.data.objects.new('piso',me);bpy.context.scene.collection.objects.link(ob);
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.011));q=bpy.context.object;q.name='vao';mm,t,b=nm('vao');b.inputs['Base Color'].default_value=(.012,.008,.005,1);q.data.materials.append(mm);ob.rotation_euler=(0,0,radians(45+14));ob.location=(.35,.9,0);return ob
def migalhas(seed=2,q=70):
    """migalhas e farinha caídas em volta da baguete (coordenadas locais da baguete, no chão)"""
    r=random.Random(seed);bm=bmesh.new()
    for i in range(q):
        s=r.uniform(.004,.016)*(1.7 if r.random()<.12 else 1);x=r.uniform(-2.3,2.4);y=r.choice((-1,1))*(.28+abs(r.gauss(0,.28)));M=Matrix.Translation((x,y,s*.35))@Matrix.Rotation(r.uniform(0,6),4,Vector((r.random(),r.random(),r.random())).normalized())@Matrix.Diagonal((s*r.uniform(.7,1.5),s,s*r.uniform(.4,.9),1))
        v=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=M)['verts']
        for w in v:w.co+=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))*s*.16
    me=bpy.data.meshes.new('mig');bm.to_mesh(me);bm.free();m,t,b=nm('mig');t.links.new(rampa(t,nz(t,obc(t),3,3),[(.35,(.26,.12,.04)),(.65,(.60,.43,.25))]),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9;me.materials.append(m);o=bpy.data.objects.new('mig',me);bpy.context.scene.collection.objects.link(o);return o
