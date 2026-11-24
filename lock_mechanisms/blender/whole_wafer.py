"""Generic single-bitted cabinet wafer cylinder, with a direct quarter-turn cam.

The host owns the rear cam, mounting hardware, keeper and door. Geometry uses X
as the key axis. See PIN_WAFER_REVIEW.md for source and simplification boundaries.
"""
import math

XS = (-1.0, -.5, 0., .5, 1.)
CODES = (-.12, .02, .18, -.04, .11)
HALF_HEIGHT = .94
HALF_WIDTH = .28
SHELL_RADIUS = 1.025
WAFER_HALF_THICKNESS = .055


def ramp(t, a, b):
    u = max(0., min(1., (t-a)/(b-a)))
    return u*u*(3.-2.*u)


def key_profile(wrong=False):
    result = [(-1.92, -.2), (-1.35, -.2)]
    for i, (x, z) in enumerate(zip(XS, CODES)):
        z -= .24 if wrong and i == 2 else 0.
        result.extend(((x-.15, z), (x+.15, z)))
    # The lead-in ends in a short radius above the straight back of the blank.
    result.extend(((1.165, .085), (1.505, -.402), (1.517, -.427),
                   (1.523, -.449), (1.5235, -.459)))
    return result


def surface(profile, x):
    for (a, za), (b, zb) in zip(profile, profile[1:]):
        if a <= x <= b:
            return za+(zb-za)*(x-a)/(b-a)
    return -.66


def support(profile, center):
    # A finite-width wafer window edge rests on the highest blade point beneath
    # it, including profile corners. Center-only sampling clips steep ramps.
    lo, hi = center-WAFER_HALF_THICKNESS, center+WAFER_HALF_THICKNESS
    samples = [lo, hi]+[x for x, _ in profile if lo <= x <= hi]
    return max(surface(profile, x) for x in samples)


def wafer_state(t, wrong=False):
    insert = ramp(t, 0., .22)
    shift = -4.1*(1.-insert)
    profile = key_profile(wrong)
    offsets = [max(-.30, support(profile, x-shift)-code)
               for x, code in zip(XS, CODES)]
    margins = [SHELL_RADIUS-math.hypot(HALF_WIDTH, HALF_HEIGHT+abs(d))
               for d in offsets]
    ready = insert >= .999999 and min(margins) > .002
    requested = ramp(t, .58, .78)
    motion = requested if ready else 0.
    blocked = insert >= .999999 and not ready
    if blocked:
        title = 'One wafer still blocks the plug'
        text = 'The wrong cut leaves one plate below the plug. Its end remains in a housing groove, so the cam cannot turn.'
    elif motion > 0:
        title = 'The plug drives the rear cam'
        text = 'The aligned wafers, their springs and the key turn with the plug. The housing stays fixed in the cabinet door.'
    elif ready:
        title = 'All five wafers clear the housing'
        text = 'Different cuts place every wafer inside the cylindrical clearance. No plate now bridges the plug and housing.'
    else:
        title = 'The key positions the wafers'
        text = 'Each cut lifts a different window edge. Small springs housed in the plug press the plates against the key.'
    return dict(insert=insert, set=ramp(t,.22,.50), ready=ready,
                blocked=blocked, motion=motion, offsets=offsets, margins=margins,
                shift=shift, angle=motion*math.pi/2, title=title, text=text)


def build(ctx):
    get = (lambda key: ctx[key]) if isinstance(ctx, dict) else (lambda key: getattr(ctx,key))
    root = ctx.get('root',ctx.get('rootEmpty')) if isinstance(ctx,dict) else get('root')
    wrong = ctx.get('wrong',ctx.get('wrongbool',False)) if isinstance(ctx,dict) else get('wrong')
    empty, cube, tube = get('empty'), get('cube'), get('tube')
    rod, mesh_obj, cut, soften = (get(n) for n in ('rod','mesh_obj','cut','soften'))
    brass, plug_mat, key_mat, blue, spring_mat = (get(n) for n in ('brass','plug_mat','tool_mat','driver_mat','spring_mat'))
    rotor = empty('Wafer plug / drives cabinet cam', parent=root)
    keyroot = empty('Wafer key / insertion', parent=rotor)
    shell = tube('Wafer fixed housing / sectioned',-1.50,1.50,SHELL_RADIUS,1.24,0,math.pi,brass,root)
    # Real locking grooves, separate from the explanatory near-side cutaway.
    for z in (-1.20,1.20):
        cut(shell,'Longitudinal wafer locking groove',(0,0,z),(2.86,.65,.70))
    plug = tube('Wafer plug / sectioned',-1.46,1.46,0.001,1.0,0,math.pi,plug_mat,rotor)
    cut(plug,'Guided keyway',(0,0,-.31),(3.2,.23,1.12))
    nose=get('axis_cyl')('Wafer plug nose / shoulder seat',-1.55,0,0,1.0,.19,plug_mat,rotor)
    cut(nose,'Front keyway',(-1.55,0,-.25),(.30,.23,.96))
    for x in XS:
        cut(plug,'Wafer sliding chamber',(x,0,0),(.135,.59,2.05))
        cut(plug,'Spring chamber in rotating plug',(x,.43,.27),(.17,.18,1.26))
        cut(plug,'Spring tab travel channel',(x,.38,.20),(.135,.28,.94))
    # Leave a narrow, physically connected bridge in the otherwise removed
    # near half. It supports the locating-tab stops without crossing the plates.
    rail=cube('Wafer retained stop rail',(0,-.34,-.8625),(2.80,.10,.05),plug_mat,.004,rotor)
    for x in (-1.35,1.35):
        cube('Wafer stop rail bridge',(x,-.10,-.8625),(.10,.60,.05),plug_mat,.004,rotor)
    wafers, springs = [], []
    for i,(x,code) in enumerate(zip(XS,CODES)):
        wafer = cube(f'Wafer {i+1} / coded window',(x,0,0),(.11,.56,1.88),blue,.008,rotor)
        cut(wafer,'Key window',(x,0,(code-.82)/2),(.18,.24,code+.82))
        # Tab is integral in function and follows the wafer, not the housing.
        tab = cube(f'Wafer {i+1} spring tab',(0,.37,.30),(.11,.23,.075),blue,.008,wafer)
        # Wafer local origin is (x,0,0), so these points are local to it.
        stop = cube(f'Wafer {i+1} locating tab',(0,-.32,-.35),(.11,.10,.275),blue,.006,wafer)
        seat = cube(f'Wafer {i+1} plug spring seat',(x,.43,.84),(.17,.13,.04),plug_mat,.008,rotor)
        # Thin retaining cheeks physically bound tab travel inside the plug.
        cube(f'Wafer {i+1} travel stop',(x,-.34,-.8125),(.15,.10,.05),plug_mat,.006,rotor)
        pts=[]
        for j in range(81):
            a=j/80*math.tau*5
            pts.append((.052*math.cos(a),.052*math.sin(a),j/80))
        spring=rod(f'Wafer {i+1} spring / plug carried',pts,.012,spring_mat,rotor)
        spring.location=(x,.43,.34)
        springs.append(spring);wafers.append(wafer)
    profile = key_profile(wrong)
    outline = profile+[(1.521,-.470),(1.512,-.481),(1.492,-.492),(1.455,-.50),(-1.92,-.50)]
    n=len(outline)
    vertices=[(x,y,z) for y in (-.095,.095) for x,z in outline]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    blade=mesh_obj('Wafer key / five coded cuts',vertices,faces,key_mat,keyroot)
    soften(blade,.006)
    cube('Wafer key shoulder',(-1.72,0,-.40),(.15,.34,.77),key_mat,.015,keyroot)
    cube('Wafer key neck',(-2.12,0,-.40),(.65,.19,.32),key_mat,.035,keyroot)
    bow=get('key_bow')('Wafer key bow',-2.90,0,-.40,keyroot)
    # Apply the requested material consistently even if host bow helper defaults.
    if hasattr(bow.data,'materials'):
        bow.data.materials.clear();bow.data.materials.append(key_mat)
    parts=[
        dict(id='housing',title='Fixed housing and locking grooves',description='Clamped to the door. A protruding wafer catches a groove wall and stops the plug.',object=shell,point=(.6,0,1.15)),
        dict(id='plug',title='Rotating plug',description='Carries the wafer slots, spring seats, key and rear cam. It turns only when every plate clears the housing.',object=rotor,point=(1.25,.45,.4)),
        dict(id='wafers',title='Five coded wafers',description='Each plate has a differently positioned key window. The matching cut brings the complete plate inside the turning clearance.',object=wafers[2],point=(0,0,.6)),
        dict(id='spring',title='Plug-mounted wafer springs',description='Each short spring presses on a wafer tab. The spring seat belongs to the plug and rotates with it.',object=rotor,point=(0,.43,.6)),
        dict(id='seat',title='Retained plug face',description='The key shoulder meets this front face at full insertion; the narrow opening guides the blade into the coded windows.',object=nose,point=(.40,0,-.095)),
        dict(id='stops',title='Retained wafer travel stops',description='A narrow rail bridges back into the plug at both ends. It supports the stops beneath each locating tab in the cutaway.',object=rail,point=(0,0,0)),
        dict(id='key',title='Single-bitted cabinet key',description='Five cuts support five window edges; the shoulder determines how far the blade enters.',object=keyroot,point=(-2.9,0,-.4)),
    ]
    def update(t):
        s=wafer_state(t,wrong)
        keyroot.location.x=s['shift'];rotor.rotation_euler.x=s['angle']
        for i,(wafer,spring) in enumerate(zip(wafers,springs)):
            wafer.location.z=s['offsets'][i]
            bottom=.3375+s['offsets'][i]
            spring.location.z=bottom;spring.scale.z=.82-bottom
        s['shoulderGap']=-s['shift']
        return s
    update(0)
    return dict(update=update,parts=parts,style='cam',rotor=rotor)
