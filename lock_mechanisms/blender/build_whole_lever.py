"""Installed vertical mortice lock: compact lever pack, bolt head/tail/stump and cutaway door.
Built from the supplied lever templates. Schematic contact profiles, not manufacturing geometry.
"""
import bpy,bmesh,math,json,sys,argparse,shutil
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
p=argparse.ArgumentParser();p.add_argument('--mode',default='correct');p.add_argument('--render',action='store_true');p.add_argument('--no-preview',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
wrong=a.mode=='wrong';N=360;OUT=ROOT/'generated';OUT.mkdir(parents=True,exist_ok=True);FRAMES=ROOT/'frames'/'whole-lever'/a.mode;FRAMES.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'templates'/f'lever-{a.mode}.blend'))
from geometry import arc_tube, axis_cyl, camera, cube, cut, cylinder, empty, key_bow, keyframe, material, mesh_obj, rod, soften, tube
brass=bpy.data.materials['01 Housing / satin brass'];plug_mat=bpy.data.materials.get('02 Plug / warm steel') or material('02 Plug / warm steel',(.36,.40,.40,1),.75,.28);key_mat=bpy.data.materials['03 Key pins / ivory'];tool_mat=bpy.data.materials['06 Tools / coral'];dark_mat=bpy.data.materials.get('07 Keyway') or material('07 Keyway',(.055,.068,.07,1),.05,.72);spring_mat=bpy.data.materials['05 Springs / silver']
driver_mat=bpy.data.materials['04 Driver pins / blue'];line_mat=bpy.data.materials['08 Shear line']
wood=material('Door / warm oak',(.29,.17,.085,1),0,.52);frame_mat=material('Jamb / pale oak',(.46,.32,.17,1),0,.55)
scene=bpy.context.scene;scene.frame_set(1)
for o in list(bpy.data.objects):
 if True:bpy.data.objects.remove(o,do_unlink=True)
source=json.loads((ROOT/'templates'/f'lever-{a.mode}-states.json').read_text())
# Stretch the existing insert/lift sequence, then hold the fully open pose.
knots=[(0,0),(.18,.24),(.40,.435),(.48,.49),(.68,.62),(.82,129/191),(1,129/191)]
def lerpmap(t,pairs):
 for (x0,y0),(x1,y1) in zip(pairs,pairs[1:]):
  if t<=x1:return y0+(y1-y0)*(t-x0)/(x1-x0)
 return pairs[-1][1]
# Coordinates: X is door thickness/key axis, Y is bolt travel, Z is vertical.
# Three closely spaced lever plates fit inside a 0.96-wide vertical case.
root=empty('Installed lock and door')
carriage=empty('Assembly bolt carriage',parent=root)
back=cube('Vertical mortice case back',(.46,.32,.15),(.09,3.96,3.65),plug_mat,.045,root)
for z in [-1.68,1.98]:cube('Mortice case horizontal rim',(0,.32,z),(.96,3.96,.09),plug_mat,.025,root)
cube('Mortice case rear edge',(0,-1.66,.15),(.96,.09,3.65),plug_mat,.025,root)
# A tall faceplate on the actual door edge, with a bolt-sized aperture.
face=cube('Door edge faceplate',(0,2.40,.15),(.96,.10,6.30),spring_mat,0,root)
cut(face,'Bolt opening',(0,2.40,.70),(.66,.35,1.18));soften(face,.025)
# Retained case tabs bridge the small case-to-faceplate seam outside all motion.
for z in [-1.68,1.98]:cube('Mortice case faceplate connecting tab',(0,2.325,z),(.88,.16,.07),plug_mat,.01,root)
for z in [-2.65,2.95]:
 screw=cylinder('Faceplate fixing screw',.09,.025,(0,2.4575,z),plug_mat,root,48,.008);screw.rotation_euler.x=math.pi/2
 shaft=cylinder('Faceplate fixing screw shank',.035,.35,(0,2.29,z),plug_mat,root,48,.004);shaft.rotation_euler.x=math.pi/2
# Conventional direct-bit/talon teaching model. See MECHANISM_REVIEW.md for sources.
# The head and the guide-studded tail constrain horizontal bolt travel.
bolt=cube('Assembly bolt body',(0,2.70,.70),(.58,.60,1.10),key_mat,.025,carriage)
tail=cube('Bolt tail',(.32,.95,.78),(.12,2.90,.66),key_mat,0,carriage)
cut(tail,'Tail guide slot',(.32,.02,.92),(.30,1.02,.17));soften(tail,.012)
axis_cyl('Bolt guide stud',.35,-.30,.92,.078,.25,spring_mat,root)
axis_cyl('Bolt guide retaining washer',.225,-.30,.92,.12,.035,brass,root)
# The head runs in the forend; a guide stud in the tail slot prevents rotation.
stump=cube('Assembly bolt stump',(-.01,1.30,.70),(.74,.13,.10),key_mat,.006,carriage)
axis_cyl('Lever pivot axle',0,-1,.70,.10,.90,spring_mat,root)
cube('Pivot mounting boss',(.39,-1,.70),(.13,.34,.34),plug_mat,.025,root)
levers=[]
key_heights=[.84,.775,.71];nominal_heights=key_heights.copy()
if wrong:key_heights[2]+=.11
# Each lever belly is a circular contact surface centered on the key when aligned.
# A narrow enclosed gate connects a deep locked pocket to the withdrawn position.
for i,x in enumerate([-.24,-.06,.12]):
 lr=empty(f'Lever {i+1}',(x,-1,.70),root)
 plate=cube(f'Lever plate {i+1}',(0,1.12,-.06),(.10,2.65,1.04),driver_mat,0,lr)
 cut(plate,'Gate passage',(x,.77,.70),(.25,1.02,.13))
 cut(plate,'Locked pocket',(x,1.30,.70),(.25,.25,.76))
 # Cut the curved belly with a cylinder through the plate thickness.
 cutter=axis_cyl('Belly cutter',x,0,-.50,math.hypot(nominal_heights[i],.07)+.002,.30,dark_mat)
 for mod in list(cutter.modifiers):cutter.modifiers.remove(mod)
 bpy.context.view_layer.update();bpy.context.view_layer.objects.active=plate
 mod=plate.modifiers.new('Circular key belly','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
 bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True);soften(plate,.006)
 cutter=axis_cyl('Pivot bore cutter',x,-1,.70,.173,.30,dark_mat)
 for mod in list(cutter.modifiers):cutter.modifiers.remove(mod)
 bpy.context.view_layer.update();bpy.context.view_layer.objects.active=plate
 mod=plate.modifiers.new('Pivot bushing bore','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
 tube(f'Lever pivot bushing {i+1}',-.065,.065,.105,.17,0,math.tau,brass,lr)
 leaf=rod(f'Lever spring {i+1}',[(x,-1.42,1.54),(x,-.65,1.50),(x,.12,1.16)],.014,spring_mat,root)
 levers.append((i,lr,leaf,plate))
# Fixed spring clamp and end stop are attached to the case, not floating in space.
cube('Spring anchor bracket',(.05,-1.42,1.54),(.82,.20,.18),plug_mat,.02,root)
axis_cyl('Spring clamp screw',-.39,-1.42,1.54,.06,.06,brass,root)
axis_cyl('Lever rest stop',0,-.90,.062,.04,.90,plug_mat,root)
# One connected stepped bit: three lifting steps and one bolt-driving step.
key=empty('Assembly bit key',(0,0,-.50),root)
axis_cyl('Key shaft',-1.12,0,0,.075,3.10,tool_mat,key)
key_bow('Key bow',-3.10,0,0,key)
xs=[-.33,-.15,.03,.21,.41];hs=key_heights+[.90]
profile=[(xs[0],0),(xs[-1],0),(xs[-1],hs[-1])]
for j in range(3,-1,-1):
 profile.append((xs[j],hs[j]))
 if j:profile.append((xs[j],hs[j-1]))
n=len(profile);verts=[(x,y,z) for y in [-.07,.07] for x,z in profile]
faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
bit=mesh_obj('Key stepped bit',verts,faces,tool_mat,key)
bm=bmesh.new();bm.from_mesh(bit.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(bit.data);bm.free();soften(bit,.003)
# Key pin seats in a fixed back bearing; the front cover is cut away, retaining a keyhole island.
tube('Key back bearing',.42,.455,.078,.16,0,math.tau,brass,root).location.z=-.50
cutter=axis_cyl('Back bearing bore',.46,0,-.50,.083,.25,dark_mat)
for mod in list(cutter.modifiers):cutter.modifiers.remove(mod)
bpy.context.view_layer.update();bpy.context.view_layer.objects.active=back
mod=back.modifiers.new('Key bearing bore','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
entry=cube('Keyhole cover island',(-.49,0,-.91),(.08,.45,1.23),plug_mat,0,root)
cut(entry,'Bit entry slit',(-.49,0,-.95),(.25,.16,1.01))
cutter=axis_cyl('Round keyhole cutter',-.49,0,-.50,.082,.25,dark_mat)
for mod in list(cutter.modifiers):cutter.modifiers.remove(mod)
bpy.context.view_layer.update();bpy.context.view_layer.objects.active=entry
mod=entry.modifiers.new('Key pin entry','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True);soften(entry,.008)
entry_support=cube('Keyhole cover support',(-.49,0,-1.57),(.08,.45,.20),plug_mat,.012,root)
for obj in [entry,entry_support]:
 for mod in list(obj.modifiers):obj.modifiers.remove(mod)
bpy.context.view_layer.update();bpy.context.view_layer.objects.active=entry
mod=entry.modifiers.new('Continuous retained cover','BOOLEAN');mod.operation='UNION';mod.object=entry_support;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(entry_support,do_unlink=True);soften(entry,.008)
# A notch in the lower edge of the tail receives the SAME radial bit, not a remote crank.
# The left-hand talon face is driven by the bit's leading edge after lever alignment.
talon=cube('Bolt talon',(.32,.20,.04),(.12,1.02,.90),key_mat,0,carriage)
cut(talon,'Key notch',(.32,.35975,-.05),(.30,.8605,1.00));soften(talon,.003)
# Fuse the talon into the tail so their connection is a single solid, without coplanar seams.
for obj in [tail,talon]:
 for mod in list(obj.modifiers):obj.modifiers.remove(mod)
bpy.context.view_layer.update();bpy.context.view_layer.objects.active=tail
mod=tail.modifiers.new('Integral bolt talon','BOOLEAN');mod.operation='UNION';mod.object=talon;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(talon,do_unlink=True);soften(tail,.003)
# notch left face at Y=-.07; contact travel includes the finite bit thickness.
drive_height=.90;drive_halfwidth=.07;drive_end=.72
# Direct drive contact at the tip corner: Y=-h*sin(theta)-w*cos(theta).
end_angle=math.asin((drive_end+drive_halfwidth)/math.hypot(drive_height,drive_halfwidth))-math.atan2(drive_halfwidth,drive_height)
# Installed context: wood is removed only around the case on the facing side.
# The door is shown as a local cutaway section, with a hinge at the left.
hinge_y=-4.60
cube('Door wood hinge stile',(0,-3.14,.15),(1.14,2.92,6.6),wood,.055,root)
for z in [-2.49,2.64]:cube('Door wood above below cutaway',(0,.36,z),(1.14,4.08,1.48),wood,.055,root)
# Far skin of the door establishes that the mortice is enclosed in its thickness.
cube('Door far face',(.58,.35,.15),(.10,4.10,3.65),wood,.025,root)
# True mortice and faceplate rebate in every retained door piece. The case
# stays inside a clearance pocket; its screws engage retained wood beyond it.
for timber in [o for o in root.children if o.type=='MESH' and wood in list(o.data.materials)]:
 for mod in list(timber.modifiers):timber.modifiers.remove(mod)
 cut(timber,'Case mortice clearance',(0,.31,.15),(1.04,4.08,3.80))
 cut(timber,'Faceplate rebate',(0,2.40,.15),(.99,.13,6.34))
 soften(timber,.025)
# Fixed jamb and countersunk strike fixings. A .12 reveal clears the swept
# faceplate around the physical outside-face hinge, not just the closed pose.
for z,h in [(-1.70,2.90),(2.53,1.84)]:cube('Fixed jamb wood',(0,3.06,z),(1.25,.94,h),frame_mat,.045)
cube('Fixed jamb pocket back',(.59,3.06,.70),(.12,.94,1.90),frame_mat,.025)
strike=cube('Fixed strike plate',(0,2.61,.70),(1.02,.08,2.10),brass,0)
cut(strike,'Strike aperture',(0,2.61,.70),(.70,.35,1.24))
for z in [-.31,1.71]:
 bore=cylinder('Temporary strike fixing bore',.075,.16,(0,2.61,z),plug_mat,None,48,0);bore.rotation_euler.x=math.pi/2
 mod=strike.modifiers.new('Countersunk fixing seat','BOOLEAN');mod.operation='DIFFERENCE';mod.object=bore
 bpy.context.view_layer.objects.active=strike;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(bore,do_unlink=True)
 screw=cylinder('Strike fixing screw',.07,.025,(0,2.583,z),plug_mat,None,48,.003);screw.rotation_euler.x=math.pi/2
 shank=cylinder('Strike fixing screw shank',.035,.30,(0,2.72,z),plug_mat,None,32,.002);shank.rotation_euler.x=math.pi/2
soften(strike,.012)
for z in [.04,1.36]:cube('Keeper pocket wall',(0,3.06,z),(.76,.86,.08),brass,.018)
cube('Keeper pocket end',(0,3.49,.70),(.76,.08,1.40),brass,.018)
keepers=[strike]
# Physical hinge: leaves fastened to door/frame, alternating hollow knuckles,
# and a fixed pin on the outside face. All moving hardware shares door ownership.
front=-.57;hinge_x=front-.09
cube('Fixed hinge-side frame stile',(0,-5.10,.15),(1.14,.90,6.60),frame_mat,.025)
def hinge_knuckle(name,z0,z1,parent):
 o=tube(name,z0,z1,.028,.07,0,math.tau,brass,parent);o.rotation_euler.y=-math.pi/2;o.location=(hinge_x,hinge_y,0);return o
for z in [-2.5,2.65]:
 cube('Fixed hinge leaf',(front-.02,hinge_y-.34,z),(.04,.50,.62),brass,.008)
 cube('Moving hinge leaf',(front-.02,hinge_y+.34,z),(.04,.50,.62),brass,.008,root)
 for zz in [z-.19,z+.19]:
  hinge_knuckle('Fixed hinge knuckle',zz-.085,zz+.085,None)
  cube('Fixed knuckle-to-leaf arm',(front-.05,hinge_y-.09,zz),(.08,.11,.16),brass,.006)
 hinge_knuckle('Moving hinge knuckle',z-.085,z+.085,root)
 cube('Moving knuckle-to-leaf arm',(front-.05,hinge_y+.09,z),(.08,.11,.16),brass,.006,root)
 cylinder('Fixed hinge pin',.025,.62,(hinge_x,hinge_y,z),spring_mat,None,48,.004)
 for zz in [z-.18,z+.18]:
  axis_cyl('Frame hinge screw',front+.015,hinge_y-.35,zz,.045,.18,spring_mat)
  axis_cyl('Door hinge screw',front+.015,hinge_y+.35,zz,.045,.18,spring_mat,root)
hinge=empty('Door hinge',(hinge_x,hinge_y,0));bpy.context.view_layer.update();root.parent=hinge;root.matrix_parent_inverse=hinge.matrix_world.inverted()
cam=camera('Whole opening camera',(-12,7,4.5),(-.15,-.35,.1),15.0)
# Same material palette and large softboxes as the original library.
for name,loc,power,size in [('Key softbox',(-6,-7,10),1250,7),('Rim softbox',(4,6,8),1000,6),('Front fill',(-8,0,3),650,5)]:
 d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,.5,.5))-o.location).to_track_quat('-Z','Y').to_euler();d.energy=power;d.shape='DISK';d.size=size
scene.camera=cam;scene.frame_start=1;scene.frame_end=N;scene.render.fps=24;scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.use_persistent_data=True
try:
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='METAL';prefs.get_devices()
 for d in prefs.devices:d.use=d.type=='METAL'
 scene.cycles.device='GPU'
except Exception:scene.cycles.device='CPU'
states=[];blocked_angle=None
for substep in range((N-1)*4+1):
 f=1+substep/4
 t=(f-1)/(N-1);old=lerpmap(t,knots);s=dict(source[round(old*191)]);scene.frame_set(int(f),subframe=f%1)
 # The key rotates from teeth-down through the lever bellies, then drives the talon.
 insert=min(1,t/.18);lift=max(0,min(1,(t-.18)/.22));requested=max(0,min(1,(t-.48)/.20))*end_angle
 theta=-math.pi*(1-lift)
 def lever_angle(i,theta):
  # Find the lowest spring-loaded angle for which the bit fits the circular belly.
  h=key_heights[i];r=math.hypot(nominal_heights[i],.07)+.002
  points=[(yy*math.cos(theta)-zz*math.sin(theta),-.50+yy*math.sin(theta)+zz*math.cos(theta)) for yy,zz in [(-.07,0),(.07,0),(.07,h),(-.07,h)]]
  def intersects(aa):
   poly=[((y+1)*math.cos(aa)+(z-.70)*math.sin(aa),-(y+1)*math.sin(aa)+(z-.70)*math.cos(aa)) for y,z in points]
   # Clip the entire key rectangle to the plate outline. Checking only its tip
   # misses an edge crossing at the transition into the curved belly.
   for axis,bound,sign in [(0,-.205,1),(0,2.445,-1),(1,-.58,1),(1,.46,-1)]:
    result=[]
    for q,v in zip(poly,poly[1:]+poly[:1]):
     iq=(q[axis]-bound)*sign>=0;iv=(v[axis]-bound)*sign>=0
     if iq:result.append(q)
     if iq!=iv:
      u=(bound-q[axis])/(v[axis]-q[axis]);result.append(tuple(q[j]+u*(v[j]-q[j]) for j in range(2)))
    poly=result
    if not poly:return False
   return any((yy-1)**2+(zz+1.2)**2>(r-.0008)**2 for yy,zz in poly)
  rest=-.12
  if insert<1 or not intersects(rest):return rest
  lo=rest;hi=.40
  assert not intersects(hi),('No feasible lift',i,theta)
  for _ in range(40):
   mid=(lo+hi)/2
   if intersects(mid):lo=mid
   else:hi=mid
  return hi
 def gate_margin(aa,travel):
  vals=[-(y+1)*math.sin(aa)+(z-.70)*math.cos(aa) for y in [1.235-travel,1.365-travel] for z in [.65,.75]]
  return .065-max(abs(v) for v in vals)
 def pose(turn):
  aa=[lever_angle(i,turn) for i in range(3)]
  travel=max(0,drive_height*math.sin(turn)+drive_halfwidth*math.cos(turn)-drive_halfwidth-.0005) if lift==1 else 0
  # A returning lever rests on the stump's top surface after entering the gate.
  if travel>0:
   for i,v in enumerate(aa):
    if v<0 and gate_margin(v,travel)<.0005:
     lo=v;hi=0
     for _ in range(35):
      mid=(lo+hi)/2
      if gate_margin(mid,travel)<.0005:lo=mid
      else:hi=mid
     aa[i]=hi
  return aa,travel
 def stump_fits(angles,travel):
  # Test the whole rectangular stump boundary in each lever's pocket/gate union.
  for aa in angles:
   for u in range(9):
    for y,z in [(1.235-travel+.13*u/8,.65),(1.235-travel+.13*u/8,.75),(1.235-travel,.65+.1*u/8),(1.365-travel,.65+.1*u/8)]:
     yy=(y+1)*math.cos(aa)+(z-.70)*math.sin(aa)
     zz=-(y+1)*math.sin(aa)+(z-.70)*math.cos(aa)
     pocket=2.1755<=yy<=2.4245 and abs(zz)<=.3795
     gate=1.2605<=yy<=2.2795 and abs(zz)<=.0646
     if not (pocket or gate):return False
  return True
 blocked=False
 if lift==1:
  theta=min(requested,blocked_angle) if blocked_angle is not None else requested
  blocked=blocked_angle is not None and requested>blocked_angle
  solved,travel=pose(theta)
  if not stump_fits(solved,travel):
   lo=0;hi=theta
   for _ in range(35):
    mid=(lo+hi)/2;aa,dist=pose(mid)
    if stump_fits(aa,dist):lo=mid
    else:hi=mid
   theta=lo;blocked_angle=theta;solved,travel=pose(theta);blocked=True
 else:solved,travel=pose(theta)
 ready=insert==1 and min(gate_margin(v,travel) for v in solved)>0
 key.rotation_euler.x=theta;key.location.x=-2.5*(1-insert);carriage.location.y=-travel
 for i,lr,leaf,plate in levers:
  aa=solved[i];lr.rotation_euler.x=aa;keyframe(lr,f=f)
  pts=leaf.data.splines[0].points
  pts[2].co.y=-1+1.12*math.cos(aa)-.46*math.sin(aa);pts[2].co.z=.7+1.12*math.sin(aa)+.46*math.cos(aa)+.014
  pts[1].co.z=1.50+(pts[2].co.z-1.174)*.45
  for pt in [pts[1],pts[2]]:pt.keyframe_insert(data_path='co',frame=f)
 s.update(insert=insert,set=lift,motion=travel/drive_end,offsets=solved,ready=ready)
 angle=max(0,theta);motion=travel/drive_end
 opened=max(0,min(1,(t-.72)/.10)) if ready else 0;hinge.rotation_euler.z=opened*math.radians(28)
 for obj in [key,carriage,hinge]:keyframe(obj,f=f)
 clear=3.0-travel<2.57
 # The head never enters the lever stack; the tail remains inside the case.
 head_rear=2.4-travel;lever_front=1.445
 assert head_rear>lever_front
 assert -.50-travel> -1.615
 assert .58 < .96 < 1.14
 # The moving stump is much smaller than the bolt head in the door plane.
 assert .10 < 1.10 and .13 < .60
 assert not opened or (clear and s['ready'])
 if wrong:assert travel<.12 and opened==0
 bpy.context.view_layer.update()
 drive_gap=(-.0705-travel)-(-drive_height*math.sin(theta)-drive_halfwidth*math.cos(theta)) if motion>0 else None
 if motion>0:
  assert abs(drive_gap)<1e-6
  assert stump_fits(solved,travel),('Stump outside gate/pocket',f,solved,travel)
 bolt_max_y=max((bpy.data.objects['Assembly bolt body'].matrix_world@Vector(v)).y for v in bpy.data.objects['Assembly bolt body'].bound_box)
 if opened:assert bolt_max_y<2.57,('Bolt swung into keeper',f,bolt_max_y)
 s.update(t=old,cycleT=t,doorAngle=hinge.rotation_euler.z,driveAngle=angle,bolt=travel,boltTip=3.0-travel,keeperNear=2.57,boltClear=clear,boltWorldMaxY=bolt_max_y,driveGap=drive_gap,gateMargins=[gate_margin(v,travel) for v in solved],blocked=blocked,keyAngle=theta,headLeverClearance=head_rear-lever_front,tailRear=-.50-travel,caseRear=-1.615,caseThickness=.96,doorThickness=1.14,boltHeight=1.10,boltThickness=.58,stumpHeight=.10)
 if wrong and t>.4:stage='The wrong key cannot withdraw the bolt';explain='The stump meets the side of lever 3’s misaligned gate after taking up the small pocket clearance. That contact stops the key and bolt; the head remains inside the fixed keeper.'
 elif t<.18:stage='Insert the key';explain='The bolt extends into the brass keeper on the fixed frame. The tall bolt head holds the door shut; the lock case sits inside the door thickness.'
 elif t<.40:stage='Turn the key to lift the levers';explain='The key raises each lever until its gate lines up with the stump attached to the bolt. The bolt still holds the door shut.'
 elif t<.48:stage='The gates permit bolt movement';explain='Only the small stump passes through the lever gates. It is attached to the flat bolt tail; the much larger bolt head stays at the door edge.'
 elif t<.68:stage='Keep turning: the key drives the bolt';explain='The end step of the same coral key bit bears on the notch in the ivory bolt tail. This contact moves the flat bolt tail, its small stump, and the tall bolt head together. The head retracts horizontally into the door edge.'
 elif t<.72:stage='The bolt is clear; the door is still closed';explain='The lock has released the door. Neither aligning the levers nor turning the key swings the door automatically.'
 else:stage='Now pull the door open';explain='The user moves the cutaway door, carrying the lock and key with it. The brass keeper, frame and hinge supports stay fixed. The bolt remains withdrawn.'
 s.update(wholeStage=stage,wholeExplanation=explain)
 if substep%4==0:states.append(s)
# Label actual geometry in the single view, including the newly exposed drive.
for f,s in enumerate(states,1):
 scene.frame_set(f);bpy.context.view_layer.update();labels=[]
 for label,name,point,xy in [('Lever stack','Lever plate 1',(0,0,0),(50,500)),('Return springs','Lever spring 1',(-.24,-.7,1.5),(50,600)),('Key turns inside case','Key stepped bit',(0,0,0),(1160,740)),('Flat bolt tail','Bolt tail',(0,1,0),(45,180)),('Small stump through gates','Assembly bolt stump',(-.37,0,0),(45,430)),('Tall bolt head','Assembly bolt body',(0,0,0),(45,300)),('Fixed strike / jamb','Fixed strike plate',(0,0,0),(45,70)),('Vertical mortice case','Mortice case rear edge',(0,0,0),(1160,200))]:
  o=bpy.data.objects[name];q=world_to_camera_view(scene,cam,o.matrix_world@Vector(point))
  if q.z>0 and 0<=q.x<=1 and 0<=q.y<=1:labels.append(dict(text=label,object=name,point=list(point),x=xy[0],y=xy[1],px=round(q.x*1600,2),py=round((1-q.y)*900,2),view='whole',role='part'))
 s['annotations']=labels
for action in bpy.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
scene.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(OUT/f'lever-{a.mode}.blend'));(OUT/f'lever-{a.mode}-states.json').write_text(json.dumps(states))
cache={}
for f in (range(1,N+1) if a.render else ([] if a.no_preview else [1,65,95,120,145,205,245,310])):
 s=states[f-1];signature=json.dumps([s[k] for k in ['insert','set','motion','doorAngle','offsets']]);path=FRAMES/f'{f:04d}.png'
 if a.render and signature in cache:shutil.copy2(cache[signature],path);continue
 scene.frame_set(f);scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);cache[signature]=path;print(f'WHOLE_FRAME {a.mode} {f}/{N}',flush=True)
