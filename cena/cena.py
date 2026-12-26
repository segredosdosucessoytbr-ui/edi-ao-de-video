# cubos de aço gravados que saltam na bancada. cena.py modo larg amostras saida%04d.png quadros...  modos: gira | trava | conta | folha | vazia | solto ; quadro 99 = parado
import sys,os
AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
import bpy
from math import *
from mathutils import Vector,Matrix,Euler
from objs import nm,no,lig,img,mp,obc,uvc,nz,rampa,mix,bump
from agenda import estado,D
modo,W,S,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];FR=[float(x) for x in sys.argv[5:]]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;col=sc.collection;env=lambda k,d:float(os.environ.get(k,d));B=V8=os.path.join(AQUI,'tex','')
def riscos(t,b,o,h0=None,k=1.):
    ri=img(t,V8+'tx_risco.png',mp(t,o,(.8,.8,.8)),'Non-Color');r2=img(t,V8+'tx_risco.png',mp(t,o,(1.9,1.9,1.9),(.3,.4,.3),(0,0,1.9)),'Non-Color');ma=img(t,V8+'tx_mancha.png',mp(t,o,(.9,.9,.9)),'Non-Color');return ri,r2,ma
def liso():                                # aço : cantos e lados sem gravação
    return face(None)
_m={}
def face(n):
    if n in _m:return _m[n]
    m,t,b=nm('f'+str(n));tc=uvc(t);oi=no(t,'ShaderNodeObjectInfo').outputs['Random'];ad=no(t,'ShaderNodeVectorMath',operation='ADD');sc_=no(t,'ShaderNodeVectorMath',operation='SCALE');sc_.inputs[0].default_value=(7.1,3.3,5.7);t.links.new(oi,sc_.inputs['Scale']);t.links.new(tc,ad.inputs[0]);t.links.new(sc_.outputs[0],ad.inputs[1]);o=ad.outputs[0]
    ri,r2,ma=riscos(t,b,o);es=nz(t,mp(t,o,(1.5,60,60)),4,1)     # escovado
    aco=mix(t,(.60,.595,.58),(.40,.39,.375),rampa(t,ma,[(.35,0.),(.72,1.)]));aco=mix(t,aco,(.80,.79,.77),ri);rug=rampa(t,ma,[(.3,.30),(.72,.47)])
    hh=mix(t,mix(t,ri,r2,.35),es,.12)
    if n is None:t.links.new(aco,b.inputs['Base Color']);b.inputs['Metallic'].default_value=1;t.links.new(rug,b.inputs['Roughness']);t.links.new(bump(t,hh,-.4,.004),b.inputs['Normal'])
    else:
        c=img(t,B+f't_{n}_c.png',uvc(t));k=no(t,'ShaderNodeSeparateColor');t.links.new(img(t,B+f't_{n}_m.png',uvc(t),'Non-Color'),k.inputs[0]);me,al,ru=k.outputs
        suj=mix(t,c,mix(t,c,(.05,.045,.04),.35),rampa(t,ma,[(.5,0.),(.8,1.)]));t.links.new(mix(t,suj,aco,me),b.inputs['Base Color']);t.links.new(me,b.inputs['Metallic']);t.links.new(mix(t,ru,rug,me),b.inputs['Roughness']);h=bump(t,mix(t,al,hh,-.07),1.,.045);t.links.new(h,b.inputs['Normal'])
    _m[n]=m;return m
def cubo(n,L):                             # faces 0..3 em torno de X (j no alto com j quartos de volta), 4 e 5 = lados
    v=[];q=[];h=L/2
    me=bpy.data.meshes.new(n);C=[Vector((x,y,z))*h for x in(-1,1) for y in(-1,1) for z in(-1,1)];idx={tuple(round(a/h) for a in c):i for i,c in enumerate(C)};uv=[]
    for j in range(4):
        R=Matrix.Rotation(-pi/2*j,3,'X')
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)):p=R@Vector((x,y,1));q.append(idx[tuple(round(a) for a in p)]);uv.append(((x+1)/2,(y+1)/2))
    F=[q[i*4:i*4+4] for i in range(4)]
    for s in(-1,1):F.append([idx[(s,a,b)] for a,b in((-1,-1),(-1,1),(1,1),(1,-1))][::1 if s<0 else -1]);uv+=[(0,0),(1,0),(1,1),(0,1)]
    me.from_pydata(C,[],F);u=me.uv_layers.new()
    for i,w in enumerate(uv):u.data[i].uv=w
    for i in range(6):me.materials.append(face(None));me.polygons[i].material_index=min(i,5);me.polygons[i].use_smooth=True
    o=bpy.data.objects.new(n,me);col.objects.link(o);d=o.modifiers.new('b','BEVEL');d.width=.045*L;d.segments=4;d.harden_normals=True;o['L']=L;return o
def barra(n,L):                            # a barra « / » : vergalhão de aço quadrado
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=(.15,L,.15);bpy.ops.object.transform_apply(scale=True);d=o.modifiers.new('b','BEVEL');d.width=.02;d.segments=3;o.data.materials.append(face(None));o.rotation_euler=(0,0,radians(-20));return o
# bancada : ardósia escura riscada
if modo!='solto':
    bpy.ops.mesh.primitive_plane_add(size=40);me=bpy.context.object;m,t,b=nm('mesa');o=obc(t);ri,r2,ma=riscos(t,b,mp(t,o,(.5,.5,.5)))
    c=mix(t,(.010,.012,.016),(.032,.036,.045),rampa(t,nz(t,o,.9,4,.65),[(.35,0.),(.7,1.)]));c=mix(t,c,(.12,.125,.135),rampa(t,ri,[(.25,0.),(1.,.8)]));t.links.new(c,b.inputs['Base Color']);t.links.new(rampa(t,ma,[(.3,.42),(.7,.66)]),b.inputs['Roughness']);h=bump(t,mix(t,nz(t,o,7,5,.7),ri,.25),.35,.03);t.links.new(h,b.inputs['Normal']);me.data.materials.append(m)
    for x in t.nodes:
        if x.type=='TEX_IMAGE':x.extension='MIRROR'
PX=310.;X=lambda x:(x-540)/PX;Y=lambda y:(960-y)/PX
ch=lambda s:{'?':'Q'}.get(s,s)
CU=[]
if modo in('gira','trava','solto'):
    P=[(X(278),Y(752),1.),(X(602),Y(752),1.),(X(278),Y(1081),1.),(X(602),Y(1081),1.)]+[(X(180+240*i),Y(1368),.725) for i in range(4)]
    for i,(x,y,l) in enumerate(P):CU.append((cubo('c%d'%i,l),x,y,radians([1.6,-1.2,-.8,1.9,1.2,-1.8,.9,-1.1][i])))
    if modo!='solto':
        for k,y in enumerate((752,1081)):o=barra('b',1.02);o.location=(X(852),Y(y),.075);o.rotation_euler.z+=radians((1,-2)[k])
elif modo=='conta':CU=[(cubo('g',1.),0,0,radians(-5))]
elif modo=='folha':                        # dois cubos « ? » ao lado da folha
    for i,(x,y,r) in enumerate(((.93,1.24,-13),)):o=cubo('p%d'%i,.46);o.data.materials[0]=face('Q');o.location=(x,y,.262);o.rotation_euler=(0,0,radians(r))
def area(loc,to,sx,sy,en,cl):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=en;l.color=cl;o=bpy.data.objects.new('a',l);col.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
verm=env('VERM','0')
if verm:area((-4.5,3.2,4.2),(0,-.3,0),2.2,2.2,900,(1,.03,.015));area((1.5,8.5,8.5),(0,0,0),5,3,300,(1,.05,.03))
else:
    area((-5.0,3.4,4.4),(0,-.3,0),1.8,1.8,env('KEY','620'),(1,.87,.70));area((1.0,8.0,8.5),(0,0,0),5.5,2.6,env('TOP','620'),(1,.95,.88));area((5.5,-2.5,3.2),(0,-.4,0),1.6,3,env('SEC','90'),(.70,.82,1))
sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;t=sc.world.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(B+'workshop.exr');t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=env('HD','.30') if not verm else .05
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);col.objects.link(co);sc.camera=co;c.sensor_fit='VERTICAL';c.sensor_height=36
def cam(loc,to,alt):co.location=loc;co.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.lens=36*(Vector(loc)-Vector(to)).length/alt
if modo=='conta':cam((0,-2.0,4.6),(0,-.04,.42),2.30)
elif modo=='folha':cam((.0,-2.2,8.2),(0,.42,0),4.9)
else:cam((0,-1.5,8.6),(0,.02,.55),1920/PX*1.05)
if modo!='solto':c.dof.use_dof=True;c.dof.focus_distance=(co.location-Vector((0,0,1. if modo!='folha' else 0))).length;c.dof.aperture_fstop=.9 if modo=='conta' else 1.0
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=S;cy.use_denoising=True;cy.max_bounces=5;cy.glossy_bounces=4;cy.diffuse_bounces=2;cy.sample_clamp_indirect=5;cy.blur_glossy=.4;cy.use_adaptive_sampling=True;cy.use_light_tree=False;cy.adaptive_min_samples=4;cy.adaptive_threshold=.03;cy.caustics_reflective=False
sc.render.film_transparent=modo=='solto';sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('THREADS',os.cpu_count()));sc.render.resolution_x=W;sc.render.resolution_y=W*16//9;sc.render.use_persistent_data=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=env('EXP','0');sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA' if modo=='solto' else 'RGB'
def salto(p,L,mu):                         # p 0..1 : altura e fração do quarto de volta
    z=mu*4*p*(1-p);a=min(1,max(0,(p-.08)/.80));return z*L,a*a*(3-2*a)
def poe(o,x,y,rz,k,L,mu,key):
    j=int(floor(k+1e-6));z,a=salto(k-j,L,mu);o.location=(x,y,L/2+.002+z);o.rotation_mode='QUATERNION';o.rotation_quaternion=(Matrix.Rotation(rz*(1-a)+(-rz if j%2 else rz)*a if 0 else rz,3,'Z')@Matrix.Rotation(radians(90)*(j+a),3,'X')).to_quaternion()
    if key:o.keyframe_insert('location',frame=key);o.keyframe_insert('rotation_quaternion',frame=key)
def folha():
    m,t,b=nm('folha');t.links.new(mix(t,(.022,.021,.024),img(t,B+'folha.png',uvc(t)),.97),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.42;b.inputs['Specular IOR Level'].default_value=.35;t.links.new(bump(t,nz(t,obc(t),55,5),.18,.004),b.inputs['Normal'])
    w,h=2.1,2.8;nx,ny=40,50;v=[((i/nx-.5)*w,(j/ny-.5)*h,.05*(1.6*max(0,abs(i/nx-.5)-.18)**2*4*(1 if i/nx>.5 else .55)+.9*max(0,j/ny-.72)**2*4+.5*max(0,.25-j/ny)**2*4)) for j in range(ny+1) for i in range(nx+1)]
    d=bpy.data.meshes.new('f');d.from_pydata(v,[],[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]);d.materials.append(m);o=bpy.data.objects.new('f',d);col.objects.link(o);ul=d.uv_layers.new()
    for l in d.loops:k=l.vertex_index;ul.data[l.index].uv=((k%(nx+1))/nx,(k//(nx+1))/ny)
    for p in d.polygons:p.use_smooth=True
    q=o.modifiers.new('s','SOLIDIFY');q.thickness=.004;q.offset=0;return o
if modo=='folha':FO=folha()
for f in FR:
    par=f==99 or modo in('vazia','solto');mb=not par
    if modo=='folha':
        FO.animation_data_clear()
        for key,g in((1,f-.2),(2,f+.2)) if mb else((None,99),):
            q=max(0,1-g/5.) if g<60 else 0;z=.9*q**1.3+(.05*abs(sin((g-5)*1.1))*exp(-(g-5)*.7) if 5<g<60 else 0);FO.rotation_mode='XYZ';FO.location=(.05*q,-.10-.7*q,.012+z);FO.rotation_euler=(radians(-13)*q,radians(8)*q,radians(4-11*q))
            if key:FO.keyframe_insert('location',frame=key);FO.keyframe_insert('rotation_euler',frame=key)
    for i,(o,x,y,rz) in enumerate(CU):
        if modo=='conta':                  # quadro = 10*c + j (j 0..5 dentro do salto) ; faces ? 3 2 1
            cc=int(f//10);k0=cc+(f-10*cc)/D;fs=['Q','A3','A2','A1'];fn=lambda j:fs[max(0,min(3,j))];kk=lambda g:cc+min(1,max(0,(g-10*cc)/D));mu=.62
        else:
            g0=99 if modo=='solto' else f;fn=lambda j,i=i,g0=g0:ch(estado(i,g0,'trava' if modo in('trava','solto') else 'gira')[1](j));kk=lambda g,i=i:estado(i,99 if modo=='solto' else g,'trava' if modo in('trava','solto') else 'gira')[0];mu=1.0
            k0=kk(f)
        j0=int(floor(k0+1e-6))
        for j in range(j0-1,j0+3):o.data.materials[j%4]=face(fn(j)) if j>=0 else face(None)
        o.animation_data_clear();move=mb and abs(kk(f+.5)-kk(f-.5))>1e-6
        for key,g in((1,f-.22),(2,f+.22)) if move else((None,f),):poe(o,x,y,rz,kk(g) if g!=99 or modo!='conta' else k0,o['L'],mu,key)
    sc.render.use_motion_blur=mb;sc.render.motion_blur_shutter=1;sc.render.motion_blur_position='START'
    sc.frame_set(1);sc.render.filepath=out%int(round(f*10+1000));bpy.ops.render.render(write_still=True)
