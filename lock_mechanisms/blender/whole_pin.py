"""Generic direct-drive cabinet pin cylinder. Host adds cam and installation.

Chambers stay on the true radial axis. A cutaway removes near-side housing,
not fictitiously displaced tumblers. Pure state helpers permit CPU auditing.
"""
import math
from whole_wafer import ramp, surface

FRAME_COUNT=240
XS=(-1.,-.5,0.,.5,1.)
CODES=(-.35,-.15,-.27,-.05,-.20)
LENGTHS=tuple(1.-z for z in CODES)
RADIUS=.075
# Axial section of the hemispherical toe, shared by the mesh and contact model.
TOE=[(RADIUS*math.sin(j*math.pi/24),RADIUS*(1-math.cos(j*math.pi/24))) for j in range(13)]
THROAT, TOE_AT_SEAT = TOE[6]
SEAT_Z=-.475
REST_Z=SEAT_Z-TOE_AT_SEAT
FLOOR_Z=-.70
BLADE_HALF=.044


def key_profile(wrong=False):
    points=[(-1.92,-.30),(-1.35,-.30)]
    for i,(x,z) in enumerate(zip(XS,CODES)):
        if wrong and i==2:z-=.18
        points.extend(((x-.15,z),(x+.15,z)))
    return points+[(1.38,-.40),(1.58,-.62)]


def pin_support(profile,center):
    # The axial section through the blade centre is the lowest swept surface.
    # The two profiles are piecewise linear so their greatest interference
    # occurs at a vertex of either profile within the common interval.
    section=[(center-r,h) for r,h in reversed(TOE[1:])]+[(center+r,h) for r,h in TOE]
    lo=max(section[0][0],profile[0][0]);hi=min(section[-1][0],profile[-1][0])
    if lo>hi:return REST_Z
    points=[lo,hi]+[x for x,_ in profile+section if lo<x<hi]
    return max(REST_Z,max(surface(profile,x)-surface(section,x) for x in points))


def rounded_pin(mesh_obj,name,length,material,parent):
    sides=64
    rings=TOE[1:]+[(RADIUS,length-.003),(RADIUS-.003,length)]
    vertices=[(0,0,-length/2)]
    for r,z in rings:
        vertices.extend((r*math.cos(i*math.tau/sides),r*math.sin(i*math.tau/sides),z-length/2) for i in range(sides))
    faces=[(0,1+(i+1)%sides,1+i) for i in range(sides)]
    for j in range(len(rings)-1):
        row=1+j*sides
        faces.extend((row+i,row+(i+1)%sides,row+sides+(i+1)%sides,row+sides+i) for i in range(sides))
    faces.append(tuple(range(len(vertices)-sides,len(vertices))))
    obj=mesh_obj(name,vertices,faces,material,parent)
    for face in list(obj.data.polygons)[:-1]:face.use_smooth=True
    return obj


def pin_state(t,wrong=False):
    insert=ramp(t,0.,.22);shift=-4.1*(1.-insert)
    profile=key_profile(wrong)
    bottoms=[pin_support(profile,x-shift) for x in XS]
    joins=[z+length for z,length in zip(bottoms,LENGTHS)]
    # Lower bound includes a .005 driver edge relief; upper bound is the
    # complete key-pin corner inside the actual radius-1.025 shell bore.
    margins=[min(z-.995,1.025-math.hypot(RADIUS,z)) for z in joins]
    ready=insert>=.999999 and min(margins)>.0001
    motion=ramp(t,.58,.78) if ready else 0.
    blocked=insert>=.999999 and not ready
    if blocked:
        title='A driver still crosses the turning boundary'
        text='The low cut leaves one driver inside the plug. That solid connection to the fixed housing prevents the rear cam turning.'
    elif motion>0:
        title='The plug carries the key pins and cam'
        text='The upper drivers and springs remain in the housing. The key, lower pins and plug turn together to move the rear cam.'
    elif ready:
        title='All five pin joins meet the shear boundary'
        text='Different key cuts lift different-length pins. No driver now bridges the fixed housing and rotating plug.'
    else:
        title='The key lifts five pin stacks'
        text='The cut blade slides under the lower pins. Each stack rises against a spring retained in the fixed housing.'
    return dict(insert=insert,set=ramp(t,.22,.50),ready=ready,blocked=blocked,
                motion=motion,shift=shift,angle=motion*math.pi/2,bottoms=bottoms,
                offsets=[z-1. for z in joins],margins=margins,title=title,text=text)


def finish_spring_housing(housing):
    """The section and chamber walls are cut in the same piece of brass."""
    brass=housing.data.materials[0]
    housing.data.materials.clear()
    housing.data.materials.append(brass)
    for face in housing.data.polygons:
        face.material_index=0


def build(ctx):
    get=(lambda k:ctx[k]) if isinstance(ctx,dict) else (lambda k:getattr(ctx,k))
    root=ctx.get('root',ctx.get('rootEmpty')) if isinstance(ctx,dict) else get('root')
    wrong=ctx.get('wrong',ctx.get('wrongbool',False)) if isinstance(ctx,dict) else get('wrong')
    empty,cube,tube,cylinder=(get(k) for k in ('empty','cube','tube','cylinder'))
    rod,mesh_obj,cut,soften=(get(k) for k in ('rod','mesh_obj','cut','soften'))
    brass,plug_mat,ivory,coral,blue,silver=(get(k) for k in ('brass','plug_mat','key_mat','tool_mat','driver_mat','spring_mat'))
    rotor=empty('Pin plug / drives cabinet cam',parent=root)
    keyroot=empty('Pin key / insertion',parent=rotor)
    shell=tube('Pin cylinder housing / sectioned',-1.5,1.5,1.025,1.24,0,math.pi,brass,root)
    bible=cube('Pin chamber housing / fixed bible',(0,0,1.65),(2.90,.46,1.45),brass,.025,root)
    plug=tube('Pin plug / sectioned',-1.46,1.46,.001,1.0,0,math.pi,plug_mat,rotor)
    def cut_keyway(part,x,depth):
        import bpy
        # Finish the outer cylinder before machining the ledge. A bevel
        # applied after the cut would round away its calculated bearing edge.
        bpy.context.view_layer.objects.active=part
        for modifier in list(part.modifiers):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
        # Above the ledge the pin moves freely. Below it the thinner key blade
        # passes between the two edges and its leading ramp reaches the toe.
        cut(part,'Blade passage',(x,0,(FLOOR_Z+.20)/2),(depth,2*THROAT,.20-FLOOR_Z))
        cut(part,'Pin seat',(x,0,(SEAT_Z+.20)/2),(depth,.22,.20-SEAT_Z))
    cut_keyway(plug,0,3.2)
    # Retain the whole front face: the shoulder must stop on a surface, not at
    # an arbitrary animation coordinate. Existing coded cut positions stay fixed.
    nose=get('axis_cyl')('Pin plug nose / shoulder seat',-1.55,0,0,1.0,.19,plug_mat,rotor)
    cut_keyway(nose,-1.55,.30)
    # Cylindrical boolean cutters preserve genuine round chamber walls.
    import bpy
    # The tower seats on the OUTSIDE of the cylindrical shell. Its former flat
    # bottom crossed the plug and shared the section plane with both cylinders,
    # causing a flickering band as the plug rotated. Trim to the true saddle.
    bpy.ops.mesh.primitive_cylinder_add(vertices=192,radius=1.24,depth=3.2,
                                      location=(0,0,0),rotation=(0,math.pi/2,0))
    saddle=bpy.context.object;saddle.name='Housing tower saddle tool'
    bpy.context.view_layer.update()
    mod=bible.modifiers.new('Tower seats on shell outer surface','BOOLEAN')
    mod.operation='DIFFERENCE';mod.object=saddle
    bpy.context.view_layer.objects.active=bible
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(saddle,do_unlink=True)
    for x in XS:
        for target in (shell,bible,plug):
            cutter=cylinder('Pin chamber tool',.086,3.,(x,0,1.10),get('dark_mat'),None,48,0)
            bpy.context.view_layer.update()
            mod=target.modifiers.new('Continuous radial pin bore','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
            bpy.context.view_layer.objects.active=target
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cutter,do_unlink=True)
    # Keep far semicircular bore walls so pins have visibly real guidance.
    cut(bible,'Near-side bible section',(0,-.6,1.65),(3.0,1.2,1.5))
    finish_spring_housing(bible)
    keys,drivers,springs=[],[],[]
    for i,(x,length) in enumerate(zip(XS,LENGTHS)):
        keypin=rounded_pin(mesh_obj,f'Key pin {i+1} / coded length',length,ivory,rotor)
        keypin.location.x=x
        driver=cylinder(f'Driver {i+1} / fixed radial chamber',RADIUS,.70,(x,0,1.35),blue,root,48,.005)
        cap=cylinder(f'Spring cap {i+1}',.105,.065,(x,0,2.29),brass,root,48,.008)
        pts=[]
        for j in range(97):
            a=j/96*math.tau*7
            pts.append((.051*math.cos(a),.051*math.sin(a),j/96))
        spring=rod(f'Pin spring {i+1} / housing retained',pts,.011,silver,root)
        spring.location=(x,0,1.7)
        keys.append(keypin);drivers.append(driver);springs.append(spring)
    outline=key_profile(wrong)+[(1.58,-.68),(-1.92,-.68)]
    n=len(outline)
    vertices=[(x,y,z) for y in (-BLADE_HALF,BLADE_HALF) for x,z in outline]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    blade=mesh_obj('Pin key / five coded cuts',vertices,faces,coral,keyroot);soften(blade,.006)
    cube('Pin key shoulder',(-1.72,0,-.40),(.15,.34,.76),coral,.015,keyroot)
    cube('Pin key neck',(-2.12,0,-.40),(.65,.18,.31),coral,.03,keyroot)
    bow=get('key_bow')('Pin key bow',-2.90,0,-.40,keyroot)
    if hasattr(bow.data,'materials'):
        bow.data.materials.clear();bow.data.materials.append(coral)
    parts=[
        dict(id='housing',title='Fixed pin housing',description='The upper pin chambers and spring caps are held by the cylinder housing, which is fixed to the door.',object=bible,point=(.5,0,.30)),
        dict(id='plug',title='Turning plug and shear boundary',description='The round boundary separates the stationary housing from the plug. Every pin join must clear it before rotation.',object=rotor,point=(.5,0,1.0)),
        dict(id='keypins',title='Five different-length key pins',description='These lower ivory pins follow the cut blade and turn with the plug. Their lengths match the different cut heights.',object=rotor,point=(0,0,.4)),
        dict(id='drivers',title='Upper driver pins',description='A driver crossing into the plug blocks rotation. With the right key they stay above the turning boundary.',object=drivers[2],point=(0,0,0)),
        dict(id='springs',title='Housing-mounted springs',description='The fixed caps retain the springs above the drivers. Unlike wafer springs, these springs do not turn with the plug.',object=root,point=(0,0,1.95)),
        dict(id='seat',title='Retained plug face',description='The key shoulder meets this rotating front face at full insertion. Its narrow keyway guides the blade into the pin chambers.',object=nose,point=(.40,0,-.095)),
        dict(id='key',title='Matching cut key',description='The entry ramp lifts the rounded pin tips onto the bitting lands. The shoulder seats the blade at the correct depth.',object=keyroot,point=(-2.9,0,-.4)),
    ]
    def place_stack(i,bottom):
        join=bottom+LENGTHS[i]
        keys[i].location.z=bottom+LENGTHS[i]/2
        drivers[i].location.z=join+.35
        springs[i].location.z=join+.70
        springs[i].scale.z=2.255-springs[i].location.z

    def bake_insertion_contacts():
        # The host bakes the rigid key at half frames with linear interpolation.
        # Between them its nose may cross several changes of bitting slope.
        # Sample stack travel against the moving key at that same axial position.
        profile=key_profile(wrong)
        for n in range(math.ceil(.22*(FRAME_COUNT-1)*2)):
            start=1+n/2
            x0=-4.1*(1-ramp((start-1)/(FRAME_COUNT-1),0.,.22))
            x1=-4.1*(1-ramp((start-.5)/(FRAME_COUNT-1),0.,.22))
            # Blender merges keys closer than .01 frames. Keep the times distinct.
            steps=40
            for i,x in enumerate(XS):
                levels=[pin_support(profile,x-(x0+(x1-x0)*j/steps)) for j in range(steps+1)]
                # Straight sections already match the host's interpolation.
                if max(abs(z-(levels[0]+(levels[-1]-levels[0])*j/steps)) for j,z in enumerate(levels))<.00005:
                    continue
                for j,bottom in enumerate(levels):
                    frame=start+.5*j/steps
                    place_stack(i,bottom)
                    for obj in (keys[i],drivers[i],springs[i]):
                        obj.keyframe_insert(data_path='location',index=2,frame=frame)
                    springs[i].keyframe_insert(data_path='scale',index=2,frame=frame)
        for i in range(len(XS)):
            place_stack(i,REST_Z)

    def update(t):
        state=pin_state(t,wrong)
        rotor.rotation_euler.x=state['angle'];keyroot.location.x=state['shift']
        for i,bottom in enumerate(state['bottoms']):
            place_stack(i,bottom)
        state['shoulderGap']=-state['shift']
        state.update(restFloor=FLOOR_Z,restTip=REST_Z,seatHeight=SEAT_Z)
        return state
    update(0)
    def finish_installation(installation):
        bake_insertion_contacts()
        # The retaining ring surrounds the cylinder but must clear its bible.
        # A relief slot removes the coplanar patch at the sectioned tower face.
        ring=bpy.data.objects.get('Rear clamping ring')
        if ring:
            cut(ring,'Pin bible relief',(-1.31,0,1.82),(.20,.50,1.30))
    return dict(update=update,parts=parts,frameCount=FRAME_COUNT,style='cam',rotor=rotor,
                finishInstallation=finish_installation)
