"""Physical supports for the installed teaching models. X: door normal; Y: bolt travel."""
import math

def install(ctx, mechanism, family):
    cube,cut,soften,tube,axis,cyl,empty=[ctx[n] for n in ('cube','cut','soften','tube','axis_cyl','cylinder','empty')]
    root=ctx['root'];brass,steel,silver,dark,ivory=[ctx[n] for n in ('brass','plug_mat','spring_mat','dark_mat','key_mat')]
    wood,frame=ctx['wood'],ctx['frame_mat'];style=mechanism['style'];parts=mechanism['parts']
    import bpy
    def bore(obj,loc,r,depth,axis_name='X'):
        tool=axis('Mounting hole tool',*loc,r,depth,dark) if axis_name=='X' else cyl('Mounting hole tool',r,depth,loc,dark,None,48,0)
        if axis_name=='Y':tool.rotation_euler.x=math.pi/2
        for m in list(tool.modifiers):tool.modifiers.remove(m)
        bpy.context.view_layer.update();bpy.context.view_layer.objects.active=obj
        m=obj.modifiers.new('Mounting bore','BOOLEAN');m.operation='DIFFERENCE';m.object=tool;bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(tool,do_unlink=True)
    def screw_y(name,y,z):
        o=cyl(name,.052,.28,(0,y+.10,z),silver,None,48,.005);o.rotation_euler.x=math.pi/2
        o=cyl(name+' slotted head',.09,.025,(0,y-.02,z),silver,None,48,.006);o.rotation_euler.x=math.pi/2
        cube(name+' slot',(0,y-.034,z),(.10,.008,.012),dark,.002)
    door_x=-1.56 if style=='cam' else -1.30 if family=='combination' else .10
    thick=.38 if style=='cam' else .40 if family=='combination' else 1.45
    front=door_x-thick/2;hinge_y=-4.6
    door_wood=[]
    for z in [-3.05,3.05]:door_wood.append(cube('Door panel above/below cutaway',(door_x,-1.,z),(thick,7.,1.),wood,.035,root))
    door_wood.append(cube('Door hinge stile',(door_x,-4.05,0),(thick,.95,5.1),wood,.035,root))
    if style=='cam':
        door_wood.append(cube('Door free edge stile',(door_x,2.25,0),(thick,.65,5.1),wood,.035,root))
        panel=cube('Retained far half of door panel',(door_x,.95,0),(thick,1.9,5.1),wood,0,root);bore(panel,(door_x,0,0),1.33 if family=='disc' else 1.25,.6)
        if family=='pin':cut(panel,'Housing bible clearance',(door_x,0,1.70),(.7,.50,1.52))
        soften(panel,.015);door_wood.append(panel)
        if family=='disc':
            # Close radial fit in the larger disc-housing bore, with positive
            # overlap into the end collar. Both mounting shoulders still seat.
            tube('Housing front neck cutaway',-1.83,-1.38,1.10,1.32,0,math.pi,brass,root)
        else:
            tube('Housing front neck cutaway',-1.83,-1.44,1.10,1.24,0,math.pi,brass,root)
        tube('Cylinder front mounting flange',-1.85,-1.75,1.10,1.40,0,math.pi,brass,root)
        tube('Rear clamping ring',-1.37,-1.25,1.24,1.40,0,math.pi,brass,root)
        rotor=mechanism['rotor']
        # Front shoulder and rear retained washer trap the rotating member axially.
        if family in ('pin','wafer'):tube('Plug front thrust flange',-1.60,-1.50,.85,1.08,0,math.pi,steel,rotor)
        tube('Fixed rear housing shoulder',1.40,1.50,1.025,1.24,0,math.tau,brass,root)
        if family=='disc':
            # The disc key tip enters the output assembly before its setting
            # turn finishes. A hollow sleeve clears that tip; the solid shaft
            # starts behind it and overlaps the sleeve and cam.
            tube('Rear output sleeve / key tip clearance',1.38,1.62,.305,.42,0,math.tau,steel,rotor)
            axis('Rear output spindle',1.67,0,0,.42,.14,steel,rotor)
            washer=tube('Rear axial retaining washer',1.50,1.58,.305,1.10,0,math.tau,steel,rotor)
        else:
            axis('Rear output spindle',1.55,0,0,.19,.34,steel,rotor)
            washer=tube('Rear axial retaining washer',1.50,1.58,.18,1.10,0,math.tau,steel,rotor)
            # The flat blade projects slightly beyond the plug. Retain a real
            # slot through the washer rather than intersecting its seated tip.
            cut(washer,'Retainer key tip slot',(1.54,0,-.35),(.16,.24,.90))
        cam=cube('Quarter-turn cabinet cam',(1.75,1.48,0),(.18,3.04,.38),ivory,.025,rotor)
        axis('Cam retaining screw',1.87,0,0,.14,.08,brass,rotor)
        # Stop posts sit behind the rotating washer. Outer cast standoffs
        # connect them to the fixed rear shoulder without crossing the washer.
        cube('Locked stop support',(1.575,1.19,-.28),(.21,.08,.12),brass,.008,root)
        cube('Open stop support',(1.575,-.28,1.19),(.21,.12,.08),brass,.008,root)
        axis('Locked rotation stop',1.72,1.1,-.28,.09,.24,silver,root)
        axis('Open rotation stop',1.72,-.28,1.1,.09,.24,silver,root)
        jamb=cube('Fixed cabinet jamb',(door_x,3.05,0),(.65,.9,7.1),frame,.035)
        mount_x=door_x+.325
        mount=cube('Keeper bracket mounting foot',(mount_x+.04,3.05,0),(.08,.74,1.40),brass,.012)
        web_min=mount_x+.07;web_max=1.54
        cube('Keeper bracket web',((web_min+web_max)/2,3.15,0),(web_max-web_min,.12,1.0),brass,.012)
        keeper=cube('Fixed cabinet keeper',(1.51,2.90,0),(.18,.46,1.0),brass,.018)
        for z in [-.5,.5]:axis('Keeper bracket fixing',mount_x+.06,3.0,z,.065,.24,silver)
        output=cam;keeper_near=2.67
        parts.extend([dict(id='cam',title='Rear locking cam',description='The retained rear arm turns with the plug. Two housing-mounted stops limit its quarter-turn; the front shoulder and rear washer retain the plug axially.',object=cam,point=(0,0,0)),dict(id='keeper',title='Frame-mounted keeper',description='The keeper is carried by a bracket screwed to the continuous cabinet jamb. The cam overlaps its lip until the arm turns clear.',object=keeper,point=(0,0,0))])
    else:
        # Combination is surface mounted on the inside face. The compact warded
        # cupboard case sits in a genuine recess, backed by retained door wood.
        panel=cube('Retained cabinet door panel',(door_x,-.4875,0),(thick,6.175,5.1),wood,0,root)
        if family=='combination':
            bore(panel,(door_x,0,0),.12,.8)
            for yy in [-1.52,2.48]:
                for zz in [-1.38,1.38]:bore(panel,(door_x,yy,zz),.055,.8)
        else:
            pocket_center=(-.625+.616)/2
            cut(panel,'Recess for compact cupboard case',(pocket_center,.325,.30),(1.241,4.65,4.02))
            for o in door_wood[:2]:cut(o,'Case recess in door rail',(pocket_center,.325,.30),(1.241,4.65,4.02))
            for yy in [-1.7,2.3]:
                for zz in [-1.4,2.0]:axis('Cupboard case fixing',.66,yy,zz,.045,.25,silver,root)
        soften(panel,.015);door_wood.append(panel)
        face=cube('Cabinet edge forend',(0,2.72,.7),(1.,.10,4.2),silver,0,root);cut(face,'Bolt forend aperture',(0,2.72,.7),(.73,.3,1.14));soften(face,.012)
        if family=='warded':
            # The compact case ends at Y2.60, while the forend begins at2.67.
            # Two fixed straps bridge that gap outside the bolt's swept opening.
            # Their rear edge is flush with the case/retained-wood interface X.616.
            for z in (-1.0,2.0):
                strap=cube('Cupboard case to forend bracket',(.483,2.635,z),(.266,.17,.14),brass,.008,root)
                bore(strap,(.42,2.635,z),.028,.30,'Y')
                bore(face,(.42,2.72,z),.028,.30,'Y')
                shaft=cyl('Cupboard forend screw',.025,.22,(.42,2.66,z),silver,root,48,.003);shaft.rotation_euler.x=math.pi/2
                head=cyl('Cupboard forend screw head',.045,.025,(.42,2.7825,z),silver,root,48,.004);head.rotation_euler.x=math.pi/2
                cube('Cupboard forend screw slot',(.42,2.796,z),(.055,.004,.008),dark,.001,root)
        # One continuous jamb with an actual mortised strike and receiving cavity.
        receiver_before=set(bpy.data.objects)
        jamb_back=.825;jamb=cube('Fixed cabinet jamb',((front+jamb_back)/2,3.45,0),(jamb_back-front,1.2,7.1),frame,0)
        cut(jamb,'Strike plate mortise',(0,2.90,.7),(1.03,.12,1.83))
        cut(jamb,'Bolt receiver cavity',(0,3.35,.7),(.94,1.12,1.34));soften(jamb,.025)
        keeper=cube('Fixed strike plate',(0,2.91,.7),(1.,.10,1.8),brass,0);cut(keeper,'Keeper bolt aperture',(0,2.91,.7),(.76,.3,1.16));soften(keeper,.012)
        for x in [-.415,.415]:cube('Receiver side wall',(x,3.40,.7),(.07,.94,1.30),brass,.008)
        for z in [.085,1.315]:cube('Receiver top/bottom wall',(0,3.40,z),(.90,.94,.07),brass,.008)
        cube('Receiver closed back',(0,3.825,.7),(.90,.09,1.30),brass,.008)
        for z in [-.05,1.45]:screw_y('Strike fixing',2.86,z)
        if family=='warded':
            # A positive opening swing sweeps the door thickness toward the jamb.
            # Move the complete receiving assembly together, retaining its mortise,
            # socket and fastenings, to provide real clearance for that sweep.
            receiving=[o for o in bpy.data.objects if o not in receiver_before]
            receiver_root=empty('Warded receiving frame clearance')
            for o in receiving:
                if o.parent is None:o.parent=receiver_root
            receiver_root.location.y=.08
        output=mechanism['bolt'];keeper_near=2.94 if family=='warded' else 2.86
        parts.append(dict(id='keeper',title='Mortised strike and receiver',description='The strike is screwed into a recess in a continuous jamb. Its lined socket receives the bolt head with clearance on every side; it is separate from the moving lock case.',object=keeper,point=(0,0,0)))
    # Actual hinge leaves, alternating hollow knuckles and a fixed pin. The fixed
    # leaf is secured to a second frame stile; the moving leaf is secured to door.
    post=cube('Fixed hinge-side frame stile',(front+max(thick,.65)/2,-5.10,0),(max(thick,.65),.9,7.1),frame,.035)
    hinge=empty('User operated door hinge',(front-.09,hinge_y,0));bpy.context.view_layer.update();root.parent=hinge;root.matrix_parent_inverse=hinge.matrix_world.inverted()
    def knuckle(name,z0,z1,parent):
        # tube helper axisX; rotate toZ and position at the hinge axis.
        o=tube(name,z0,z1,.028,.07,0,math.tau,brass,parent);o.rotation_euler.y=-math.pi/2;o.location=(front-.09,hinge_y,0);return o
    for z in [-2.8,2.8]:
        fixed_leaf=cube('Fixed hinge leaf',(front-.02,hinge_y-.34,z),(.04,.50,.62),brass,.008)
        moving_leaf=cube('Moving hinge leaf',(front-.02,hinge_y+.34,z),(.04,.50,.62),brass,.008,root)
        for zz in [z-.19,z+.19]:
            knuckle('Fixed hinge knuckle',zz-.085,zz+.085,None)
            cube('Fixed knuckle-to-leaf arm',(front-.05,hinge_y-.09,zz),(.08,.11,.16),brass,.006)
        knuckle('Moving hinge knuckle',z-.085,z+.085,root)
        cube('Moving knuckle-to-leaf arm',(front-.05,hinge_y+.09,z),(.08,.11,.16),brass,.006,root)
        cyl('Fixed hinge pin',.025,.62,(front-.09,hinge_y,z),silver,None,48,.004)
        for zz in [z-.18,z+.18]:
            axis('Frame hinge screw',front+.015,hinge_y-.35,zz,.045,.18,silver)
            axis('Door hinge screw',front+.015,hinge_y+.35,zz,.045,.18,silver,root)
    return dict(hinge=hinge,output=output,keeperNear=keeper_near,doorFront=front)
