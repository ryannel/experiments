"""Generic fixed-ward cupboard bolt study; see DISC_WARDED_REVIEW.md.
The key's slots clear fixed wards; its distal bit directly pushes a bolt talon.
Illustrative contact profile, not an exact historic back-spring lock replica.
"""
import math
import bmesh
from mathutils import Matrix

def build(ctx):
    empty,cube,tube,mesh,soften=[ctx[k] for k in ('empty','cube','tube','mesh_obj','soften')]
    raw_tube=tube
    def tube(name,x0,x1,r0,r1,start,end,mat,parent=None):
        # Shared helper measures angles from +Z toward +Y, opposite to rotation X.
        return raw_tube(name,x0,x1,r0,r1,math.pi/2-end,math.pi/2-start,mat,parent)
    root=ctx['root'];wrong=ctx.get('wrong',False)
    existing=set(root.children_recursive)
    brass,steel,keymat,blue=[ctx[k] for k in ('brass','plug_mat','tool_mat','driver_mat')]
    pi=math.pi;tau=math.tau
    cube('Warded lock backplate',(1.48,.325,.30),(.12,4.55,3.9),brass,.04,root)
    key=empty('Slotted ward key',parent=root)
    ctx['key_bow']('Warded key bow',-2.95,0,0,key)
    # Hollow pipe rides on a fixed drill pin. The pin is supported by the case.
    pipe=tube('Hollow key pipe',-2.18,.52,.095,.16,0,tau,keymat,key)
    pin=ctx['axis_cyl']('Fixed drill pin',.63,0,0,.075,1.6,steel,root)
    # The bit is continuous along X, with genuinely different depth slots for wards.
    xs=[-.88,-.05,.78];radii=[.62,.86,1.10];hs=[r-.09 for r in radii]
    if wrong:hs[1]=1.08
    profile=[(-1.20,.12),(-1.20,1.43)]
    for i,(x,h) in enumerate(zip(xs,hs)):
        profile.extend([(x-.16,1.43),(x-.16,h),(x+.16,h),(x+.16,1.43)])
    profile.extend([(1.30,1.43),(1.30,.12)])
    # Bit in XY plane: radius is Y, thickness Z. Its uncut end is the drive edge.
    n=len(profile);verts=[(x,r,z) for z in (-.055,.055) for x,r in profile]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    bit=mesh('Continuous ward-slotted key bit',verts,faces,keymat,key)
    bm=bmesh.new();bm.from_mesh(bit.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(bit.data);bm.free()
    soften(bit,.008)
    # Rounded distal bit edge makes the tip-to-talon constraint explicit.
    tip=ctx['axis_cyl']('Rounded distal drive edge',1.20,1.43,0,.055,.18,keymat,key)
    wards=[]
    # Entry slot is centered on +Y. Matching radial slots clear each arc throughout turn.
    entry=0;gap=.18
    for i,(x,r) in enumerate(zip(xs,radii)):
        ward=tube('Fixed ward %d'%(i+1),x-.075,x+.075,r,1.68,entry+gap,entry+tau-gap,[brass,blue,steel][i],root);wards.append(ward)
        cube('Ward mounting foot %d'%(i+1),(x,-1.55,0),(.20,.24,.55),brass,.02,root)
    # One case-mounted rail fixes all three ward feet to the rear case plate.
    cube('Ward mounting rail',(.25,-1.72,0),(2.50,.20,.55),brass,.018,root)
    moving=empty('Sliding warded bolt',parent=root)
    head=cube('Tall warded bolt head',(0,3.05,.7),(.65,1.10,1.0),steel,.045,moving)
    cube('Bolt tail',(1.13,1.17,1.70),(.26,2.94,.25),steel,.025,moving)
    cube('Head to tail web',(.52,2.50,1.45),(1.34,.28,.70),steel,.02,moving)
    # Only the near vertical face is the drive talon; the open lower side admits the bit.
    # Tip leftmost point is -r*sin(phi)-tip_radius; talon lies outside the bit sweep.
    talon=cube('Integral key drive talon',(1.20,-.115,.15),(.24,.12,3.30),steel,.012,moving)
    for y in (0.0,1.4):
        for x,width in ((.93,.08),(1.38,.15)):
            cube('Fixed bolt guide cheek',(x,y,1.70),(width,.28,.45),brass,.012,root)
        # Closed guide loops constrain vertical motion as well as depth.
        for z in (1.44,1.96):
            cube('Fixed bolt guide bridge',(1.19,y,z),(.60,.28,.12),brass,.012,root)
    # Stop shoulders are visible but retention by a historic back spring is omitted.
    parts=[dict(id='key',title='Pipe and slotted bit',description='The hollow stem locates on the fixed pin. Slots at three different depths pass around the fixed wards.',object=bit,point=(0,.8,0)),dict(id='wards',title='Fixed wards',description='These rings do not move. A matching key has missing material wherever a ward would otherwise obstruct its turn.',object=wards[1],point=(-.05,0,1.4)),dict(id='pin',title='Drill pin',description='This case-mounted pin supports the hollow key stem and establishes its turning axis.',object=pin,point=(0,0,0)),dict(id='talon',title='Direct bolt drive',description='Once the bit has cleared the wards, its uncut end bears on the bolt talon. The guided bolt slides back into the case.',object=talon,point=(0,0,0)),dict(id='bolt',title='Sliding bolt',description='The tall head retracts from the keeper. The subsequent door movement is supplied by the user.',object=head,point=(0,0,0))]
    def ramp(t,a,b):return max(0,min(1,(t-a)/(b-a)))
    # For the wrong slot, the bit first meets the beginning of ward 2, including
    # its finite angular thickness at the ward's inner radius.
    clearances=[r-h for r,h in zip(radii,hs)]
    stops=[entry-gap+math.asin(.055/r) for r,c in zip(radii,clearances) if c<0]
    stop=max(stops) if stops else None
    end_angle=math.asin(1/1.43)
    def update(t):
        insert=ramp(t,0,.22);setting=ramp(t,.22,.50)
        wanted=entry-(pi/2)*setting
        angle=max(wanted,stop) if stop is not None else wanted
        ready=stop is None and setting>=1
        drive=ramp(t,.58,.78) if ready else 0
        phi=end_angle*drive
        if ready:angle=-pi/2-phi
        travel=1.43*math.sin(phi)
        key.location.x=-3.1*(1-insert);key.rotation_euler.x=angle
        moving.location.y=-travel
        blocked=bool(stop is not None and wanted<=stop)
        clear=(3.2+.4-travel)<2.85
        title='Insert the pipe key onto its pin' if insert<1 else 'A solid section strikes a fixed ward' if blocked else 'The slots pass the fixed wards' if not ready else 'The key bit retracts the bolt'
        return dict(insert=insert,set=setting,ready=ready,blocked=blocked,motion=travel,outputClear=clear,title=title,text='The wrong key stops at the first ward intersection.' if blocked else 'The wards remain fixed; the key itself clears them and then drives the guided bolt.',keyAngle=angle,boltTravel=travel,wardClearances=clearances,keeperMargin=2.85-(3.6-travel))
    # Compact the axial working stack to fit a cupboard-door mortise.
    # Preserve the tall bolt head and the recognizable external key stem/bow.
    axial=Matrix.Diagonal((.4,1,1))
    for obj in set(root.children_recursive)-existing:
        if obj.type!='MESH' or obj==head or obj==pipe or obj.name.startswith('Warded key bow'):continue
        basis=obj.matrix_basis.to_3x3();local=basis.inverted()@axial@basis
        for vertex in obj.data.vertices:vertex.co=local@vertex.co
        obj.location.x*=.4
        for mod in obj.modifiers:
            if mod.type=='BEVEL':mod.width*=.4
    for part in parts:
        if part['id'] not in ('bolt','pin','talon'):
            q=part['point'];part['point']=(q[0]*.4,q[1],q[2])
    update(0)
    return dict(update=update,parts=parts,style='bolt',bolt=head,camera={'position':(-12,7,4.5),'target':(0,-.3,.35),'scale':17.5})
