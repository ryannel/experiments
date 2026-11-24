"""Generic delayed-pickup disc cylinder; no proprietary product reconstruction.
See DISC_WARDED_REVIEW.md. Native X axis, dimensions illustrative.
"""
import math

RIM_RADII = (.91,.92,.93)
GROOVE_SLOPE = .55
GROOVE_WALL = .06 + GROOVE_SLOPE * 1.22 + .018

def contact_angle(bar_center):
    top = bar_center + .125
    return (math.asin(GROOVE_WALL / (math.hypot(top,.06)*math.hypot(1,GROOVE_SLOPE)))
            - math.atan(GROOVE_SLOPE) - math.atan2(.06,top))

def build(ctx):
    empty,cube,tube,mesh,soften=[ctx[k] for k in ('empty','cube','tube','mesh_obj','soften')]
    raw_tube=tube
    def tube(name,x0,x1,r0,r1,start,end,mat,parent=None):
        # Shared helper measures angles from +Z toward +Y, opposite to rotation X.
        return raw_tube(name,x0,x1,r0,r1,math.pi/2-end,math.pi/2-start,mat,parent)
    root=ctx['root']; wrong=ctx.get('wrong',False)
    brass,steel,keymat,blue,dark=[ctx[k] for k in ('brass','plug_mat','tool_mat','driver_mat','dark_mat')]
    pi=math.pi; tau=math.tau
    def sector(name,x0,x1,r,start,end,mat,parent):
        steps=64; points=[(0,0)]+[(r*math.cos(start+(end-start)*j/steps),r*math.sin(start+(end-start)*j/steps)) for j in range(steps+1)]
        n=len(points); verts=[(x,y,z) for x in (x0,x1) for y,z in points]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        return soften(mesh(name,verts,faces,mat,parent),.005)
    rotor=empty('Disc cylinder carrier',parent=root)
    # Bottom housing cutaway exposes the mechanism. Full collar at rear retains the sidebar groove.
    tube('Fixed cylinder housing cutaway',-1.42,1.45,1.10,1.30,pi,2*pi,brass,root)
    tube('Carrier lower cutaway',-1.38,1.40,.96,1.045,pi,2*pi,steel,rotor)
    for x0,x1 in ((-1.42,-1.32),(1.35,1.45)):
        tube('Housing end collar',x0,x1,1.10,1.30,0,tau,brass,root)
    tube('Front carrier retaining ring',-1.43,-1.35,.53,1.045,0,tau,steel,rotor)
    def spacer(name,x0,x1):
        # A spacer is axially locating and keyed to the carrier, with its own
        # radial clearance for the sidebar: it must not obstruct gate entry.
        tube(name+' inner bearing',x0,x1,.32,.69,0,tau,steel,rotor)
        tube(name+' sidebar clearance',x0,x1,.69,.83,pi/2+.13,pi/2+tau-.13,steel,rotor)
        cube(name+' carrier tab',((x0+x1)/2,0,-.92),(x1-x0,.20,.24),steel,.008,rotor)
    # An uncut key land picks up the half-round face from the beginning.
    # A separate slot ahead of that face accepts the outer tensioning tool.
    # The lug runs freely until its leading face reaches the carrier shoulder.
    front=empty('Front drive disc',parent=rotor)
    tube('Front drive disc slotted hub',-1.335,-1.21,.30,.69,.17,tau-.17,blue,front)
    tube('Front drive slot floor',-1.335,-1.21,.44,.69,-.17,.17,blue,front)
    tube('Front drive disc key seat',-1.21,-1.055,.305,.69,0,tau,blue,front)
    tube('Front drive key pickup face',-1.21,-1.055,.075,.305,pi,tau,blue,front)
    tube('Front drive lug',-1.33,-1.08,.675,.91,-.24,-.04,blue,front)
    tube('Front carrier drive shoulder',-1.36,-1.065,.76,1.025,pi/2-.04,pi/2+.12,steel,rotor)
    spacer('Front axial spacer',-1.045,-1.01)
    # The housing lips are the two side walls of the fixed longitudinal locking groove.
    cube('Housing groove far wall',(0,.15,1.18),(2.8,.13,.24),brass,.012,root)
    for x in (-.97,1.00):
        # Only the two end pads of the near wall are left in the section.
        # Their sloping face pushes the loaded sidebar inward.
        pad = cube('Housing groove near wall cutaway end',(x,0,0),(.09,.12,.20),brass,0,root)
        for v in pad.data.vertices:
            z = 1.28 if v.co.z > 0 else 1.045
            v.co.y = -.31 if v.co.y < 0 else GROOVE_SLOPE*z-GROOVE_WALL
            v.co.z = z
        pad.data.update()
    key=empty('Sector-cut disc key',parent=rotor)
    ctx['key_bow']('Disc key bow',-2.95,0,0,key)
    sector('Half-round key neck',-2.20,-1.22,.265,0,pi,keymat,key)
    sector('Quarter-round key tip',1.15,1.52,.265,0,pi/2,keymat,key)
    xs=[-.88,-.05,.78]; alphas=[0,pi/6,pi/3]; discs=[]; gates=[]
    bounds=[-1.22,-.46,.37,1.15]
    for i,(x,alpha) in enumerate(zip(xs,alphas)):
        code=alpha+(pi/6 if wrong and i==1 else 0)
        sector('Angular key cut %d'%(i+1),bounds[i],bounds[i+1],.265,0,pi-code,keymat,key)
        d=empty('Disc %d'% (i+1),parent=rotor); discs.append(d)
        # Circular ring interrupted at the true peripheral gate. Aperture is a half-circle,
        # because its other half is filled by a solid half-disc, not an ornamental round hub.
        g=pi/2-(pi/2-alpha); gates.append(g)
        tube('Disc %d peripheral gate ring'%(i+1),x-.105,x+.105,.70,RIM_RADII[i],g+.095,g+tau-.095,blue,d)
        tube('Disc %d inner annulus'%(i+1),x-.105,x+.105,.305,.70,0,tau,blue,d)
        tube('Disc %d semicircular keyway edge'%(i+1),x-.105,x+.105,.075,.305,pi,2*pi,blue,d)
        # Circular spacers fixed to the carrier have clearance around all key cuts.
        spacer('Stationary spacer %d'%(i+1),x+.13,(xs[i+1]-.13) if i<2 else 1.175)
    # The rear bearing supports the output. Torque enters at the front shoulder.
    tube('Rear carrier bearing ring',1.20,1.39,.305,.94,0,tau,steel,rotor)
    cube('Rear carrier bearing tab',(1.30,0,-.97),(.17,.25,.15),steel,.008,rotor)
    bar=cube('Sidebar',(.08,0,1.095),(2.16,.12,.25),steel,.012,rotor)
    parts=[dict(id='key',title='Angularly cut key',description='A half-round blade has a different angular cut at each disc. Each cut picks up its disc at a different point in the turn.',object=key,point=(-.05,0,0)),dict(id='discs',title='Rotating discs',description='The straight edges of the semicircular apertures receive the key. Peripheral gates align only with the matching angular cuts.',object=discs[1],point=(-.05,0,.85)),dict(id='sidebar',title='Sidebar and housing groove',description='The sidebar bridges the fixed housing and carrier until all disc gates make room for it to move inward.',object=bar,point=(0,0,0)),dict(id='drive',title='Front drive disc',description='The uncut part of the key turns the front disc. Its lug meets the carrier shoulder at the end of the setting turn.',object=front,point=(-1.22,.84,-.07))]
    def ramp(t,a,b):return max(0,min(1,(t-a)/(b-a)))
    def update(t):
        insert=ramp(t,0,.22); setting=ramp(t,.22,.50); theta=pi/2*setting
        actual=[max(0,theta-(a+(pi/6 if wrong and i==1 else 0))) for i,a in enumerate(alphas)]
        errors=[(pi/2-a)-v for a,v in zip(alphas,actual)]
        ready=max(abs(e) for e in errors)<.045
        release=ramp(t,.50,.58) if ready else 0
        motion=ramp(t,.58,.78) if ready else 0
        key.location.x=-3.05*(1-insert);key.rotation_euler.x=theta
        front.rotation_euler.x=theta
        for d,v in zip(discs,actual):d.rotation_euler.x=v
        rotor.rotation_euler.x=motion*pi/2
        bar.location.z=1.095-.23*release
        blocked=bool(not ready and setting>.999)
        title='Insert the angular key' if insert<1 else 'Each cut picks up its disc' if setting<1 else 'A gate remains out of line' if blocked else 'Sidebar enters the aligned gates' if release<1 else 'The key drives the rear cam'
        return dict(insert=insert,set=setting,ready=ready,blocked=blocked,motion=motion,outputClear=motion>.94,title=title,text='The wrong angular cut leaves one gate away from the sidebar.' if blocked else 'The first turn sets the discs; the subsequent turn moves the released carrier and cam.',gateErrors=errors,discAngles=actual,keyRelativeAngle=theta,frontDriveAngle=theta,shoulderGap=pi/2-theta,sidebarTravel=.23*release)
    update(0)
    return dict(update=update,parts=parts,style='cam',rotor=rotor)
