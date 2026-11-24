"""Conventional fixed-fly, three-wheel, direct-pull cabinet combination lock.

Illustrative proportions, not an S&G product replica. Pure mathematical state
functions can be inspected without Blender. See COMBINATION_REVIEW.md.
"""
import math
TAU=math.tau
RHO=.65
PIN_R=.045
CONTACT=2*math.asin(PIN_R/RHO)
WHEEL_R=1.28
GATE_HALF=.28
GATE_FLOOR=1.06
FENCE_R=.055
P=(2.1,.7)
NOSE=(.15,.95)
FENCE=(-.6,1.)
ARM=math.dist(P,NOSE)
ARM_ANGLE=math.atan2(NOSE[1]-P[1],NOSE[0]-P[0])
NOSE_ANGLE=math.atan2(NOSE[1],NOSE[0])
NOSE_R=math.hypot(*NOSE)
GATE_ANGLE=math.atan2(FENCE[1],FENCE[0])
CAM_R=1.08

def smooth(t,a,b):
 u=max(0.,min(1.,(t-a)/(b-a)));return u*u*(3-2*u)

def wrap(a):return (a+math.pi)%TAU-math.pi

def dial_stops(wrong=False):
 # Reverse far enough to collect two wheels, then just one. Passing the
 # next fly on either leg would disturb a wheel already at its number.
 far_stop = -4*TAU-.9
 middle_stop = far_stop+2*TAU+1.1
 near_stop = middle_stop-TAU-.6
 return (0.,far_stop,middle_stop,near_stop+(.65 if wrong else 0.),near_stop+1.4)

# Each pin pushes the next fixed fly only when their angular envelopes meet.
# Reversal takes up almost one revolution of lost motion; wheels are never
# assigned target angles independently of the dial.
def pickup(angles,relative,delta):
 angles[0]+=delta
 for i in range(3):
  proposed=relative[i]+delta
  bounded=max(CONTACT,min(TAU-CONTACT,proposed))
  delta=proposed-bounded;relative[i]=bounded;angles[i+1]+=delta
 return angles,relative

def pickup_pose(t,wrong=False):
 stops=dial_stops(wrong);edges=(0.,.18,.33,.46,.53)
 angles=[0.]*4;rel=[math.pi]*3
 for i in range(4):
  move=(stops[i+1]-stops[i])*smooth(t,edges[i],edges[i+1])
  pickup(angles,rel,move)
  if t<edges[i+1]:break
 return angles,rel

FINAL=pickup_pose(.53)[0]
GATES=[GATE_ANGLE-a for a in FINAL[1:]]
CAM_GATE=NOSE_ANGLE-FINAL[0]+.18-math.asin(.055/NOSE_R)

def lever_point(point,q,angle):
 dy,dz=point[0]-P[0],point[1]-P[1]
 return (P[0]-q+dy*math.cos(angle)-dz*math.sin(angle),P[1]+dy*math.sin(angle)+dz*math.cos(angle))

def drive_pose(a):
 n=(NOSE_R*math.cos(NOSE_ANGLE+a),NOSE_R*math.sin(NOSE_ANGLE+a))
 py=n[0]+math.sqrt(ARM*ARM-(n[1]-P[1])**2)
 rot=math.atan2(n[1]-P[1],n[0]-py)-ARM_ANGLE
 return P[0]-py,rot

lo,hi=0.,1.6
for _ in range(70):
 mid=(lo+hi)/2
 if drive_pose(mid)[0]<1.:lo=mid
 else:hi=mid
DRIVE_ANGLE=(lo+hi)/2

def resting_angle(radius,point):
 lo,hi=-.4,0.
 for _ in range(60):
  mid=(lo+hi)/2
  if math.hypot(*lever_point(point,0.,mid))>radius:lo=mid
  else:hi=mid
 return (lo+hi)/2
REST=resting_angle(CAM_R+.055,NOSE)
RIM_STOP=resting_angle(WHEEL_R+FENCE_R,FENCE)

def combination_state(t,wrong=False):
 angles,relative=pickup_pose(min(t,.53),wrong)
 errors=[wrap(a+gate-GATE_ANGLE) for a,gate in zip(angles[1:],GATES)]
 gate_margins=[GATE_HALF-abs(e)-math.asin(FENCE_R/math.hypot(*FENCE)) for e in errors]
 ready=min(gate_margins)>0 and t>=.53
 enter=smooth(t,.53,.60)
 rotation=REST+(0. if ready else RIM_STOP-REST)*enter if not ready else REST*(1-enter)
 drive=smooth(t,.62,.82) if ready else 0.
 q=0.
 if drive:
  da=DRIVE_ANGLE*drive;q,rotation=drive_pose(da);pickup(angles,relative,da)
 fence=lever_point(FENCE,q,rotation)
 nose=lever_point(NOSE,q,rotation)
 phase=0 if t<.18 else 1 if t<.33 else 2 if t<.46 else 3 if t<.53 else 4 if t<.62 else 5 if t<.82 else 6
 titles=['Collect the wheel pack','Park the far wheel','Park the middle wheel','Position the near wheel','Test all three gates','The cam pulls the bolt','The keeper is clear']
 texts=['Drive pins pick up the nearest wheel, then the middle and far wheels.','Reversing the dial takes up lost motion before two wheels follow. The far wheel stays where it was left.','Another reversal leaves the middle wheel parked while the nearest wheel follows.','A final reversal brings the drive-cam gate to the lever nose.','Only aligned wheel gates admit the fence far enough for the nose to engage the cam.','The cam gate carries the lever nose. The lever pivot is attached to the sliding bolt.','The bolt has withdrawn from the keeper. Opening the cabinet is a separate user action.']
 blocked=t>=.60 and not ready
 if blocked:titles[phase]='One wheel still blocks the fence';texts[phase]='The incorrect final setting leaves one gate away from the fence. The lever cannot engage deeply enough to retract the bolt.'
 return dict(insert=1.,set=min(1.,t/.53),ready=ready,blocked=blocked,motion=q,outputClear=q>=.999,bolt=q,angle=angles[0],wheelAngles=angles[1:],relativeAngles=relative,gateMargins=gate_margins,gateErrors=errors,leverAngle=rotation,fencePoint=fence,nosePoint=nose,engagement=enter if ready else 0.,title=titles[phase],text=texts[phase])

def spring_points(angle):
 pts=[(1.68,2.40,.7),(1.68,2.30,.7)]
 for j in range(1,81):
  a=j/80*(TAU*2.5+angle)
  pts.append((1.68+.10*j/80,P[0]+.20*math.cos(a),P[1]+.20*math.sin(a)))
 dy,dz=-.72,.13
 yy=P[0]+dy*math.cos(angle)-dz*math.sin(angle)
 zz=P[1]+dy*math.sin(angle)+dz*math.cos(angle)
 pts.extend(((1.78,yy,zz),(1.58,yy,zz)))
 return pts

def build(ctx):
 import bmesh,bpy
 get=(lambda k:ctx[k]) if isinstance(ctx,dict) else (lambda k:getattr(ctx,k))
 root,wrong=get('rootEmpty'),get('wrongbool')
 empty,cube,axis,tube,rod,mesh,soften=(get(k) for k in ('empty','cube','axis_cyl','tube','rod','mesh_obj','soften'))
 cut=get('cut')
 brass,steel,copper,blue,silver,dark,line=(get(k) for k in ('brass','plug_mat','tool_mat','driver_mat','spring_mat','dark_mat','line_mat'))
 def finish(obj):
  bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free();return soften(obj,.008)
 def plate(name,x,depth,outline,mat,parent):
  n=len(outline);verts=[(xx,y,z) for xx in (x-depth/2,x+depth/2) for y,z in outline]
  faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
  return finish(mesh(name,verts,faces,mat,parent))
 def ring_gate(name,x,depth,r,inner,center,half,floor,mat,parent):
  # Radial gate with genuinely absent material, open to the wheel perimeter.
  gate_steps=12;outer_steps=148
  polar=[(center-half,r),(center-half,floor)]
  polar += [(center-half+2*half*j/gate_steps,floor) for j in range(1,gate_steps+1)]
  polar += [(center+half,r)]
  polar += [(center+half+(TAU-2*half)*j/outer_steps,r) for j in range(1,outer_steps)]
  samples=len(polar);verts=[];faces=[]
  for xx in (x-depth/2,x+depth/2):
   for radial in (False,True):
    for aa,rr in polar:
     rr=rr if radial else inner
     verts.append((xx,rr*math.cos(aa),rr*math.sin(aa)))
  for j in range(samples):
   k=(j+1)%samples
   for aa,bb in ((0,samples),(2*samples,3*samples),(0,2*samples),(samples,3*samples)):
    faces.append((aa+j,aa+k,bb+k,bb+j))
  return finish(mesh(name,verts,faces,mat,parent))
 # Cutaway case retains its mounting plate and guide surfaces.
 case=cube('Combination sectioned mounting plate lower',(-1.02,.50,-1.56),(.10,4.10,.16),brass,.025,root)
 for yy in (-1.52,2.48):cube('Combination mounting plate edge',(-1.02,yy,0),(.10,.16,3.10),brass,.025,root)
 cube('Combination mounting plate top',(-1.02,.50,1.49),(.10,4.10,.16),brass,.025,root)
 for zz in (-.70,.70):cube('Sectioned plate / wheel-post support',(-1.02,0,zz),(.10,.19,1.32),brass,.015,root)
 cube('Combination lower case rail',(.55,.50,-1.61),(3.22,4.10,.12),brass,.025,root)
 for yy in (-1.52,2.48):
  for zz in (-1.38,1.38):
   axis('Combination mounting sleeve',-1.055,yy,zz,.12,.09,brass,root)
   axis('Combination through-bolt shaft',-1.235,yy,zz,.05,.59,silver,root)
   axis('Combination outside mounting head',-1.54,yy,zz,.10,.08,silver,root)
   tube('Combination inner mounting washer',-1.01,-.97,.052,.12,0,TAU,brass,root).location=(0,yy,zz)
   axis('Combination inner mounting nut',-.94,yy,zz,.09,.08,silver,root)
 # Retained rear case frame and guide-support upright share real connections
 # with the floor/front frame; removed cover panels expose the wheel stack.
 for zz in (-1.56,1.49):cube('Combination rear case horizontal frame',(2.10,.50,zz),(.11,4.10,.16),brass,.015,root)
 for yy in (-1.52,2.48):
  cube('Combination rear case upright',(2.10,yy,0),(.11,.16,3.10),brass,.015,root)
  cube('Combination case corner rail',(.55,yy,1.49),(3.22,.16,.16),brass,.015,root)
 guide_web=cube('Bolt guide support web',(2.10,1.45,-.06),(.11,.55,3.10),brass,.015,root)
 wall=cube('Combination case bolt-side wall',(.55,2.62,0),(3.22,.14,3.16),brass,0,root)
 post=tube('Fixed hollow wheel post',-1.03,1.48,.115,.22,0,TAU,steel,root)
 dial=empty('Numbered dial and rigid spindle',parent=root)
 shaft=axis('Dial spindle',-.875,0,0,.095,1.97,steel,dial)
 axis('Combination dial rim',-1.90,0,0,1.05,.23,steel,dial)
 axis('Combination dial face',-2.025,0,0,.91,.035,dark,dial)
 axis('Combination dial grip',-2.20,0,0,.43,.34,steel,dial)
 for j in range(50):
  a=j*TAU/50;rr=.82
  mark=cube('Dial graduation %02d'%j,(-2.049,rr*math.cos(a),rr*math.sin(a)),(.018,.085 if j%5==0 else .045,.018),line,.003,dial);mark.rotation_euler.x=a
 # Fixed index is attached to the case, not rotating with the dial.
 tube('Fixed dial bezel',-1.55,-1.50,.105,1.10,0,TAU,steel,root)
 tube('Fixed dial bearing',-1.78,-1.50,.10,.20,0,TAU,brass,root)
 tube('Fixed dial mounting neck',-1.51,-.99,.10,.115,0,TAU,brass,root)
 tube('Fixed dial mounting collar',-1.04,-.98,.10,.23,0,TAU,brass,root)
 rod('Fixed index support bracket',[(-1.55,0,1.08),(-1.55,0,1.22),(-2.07,0,1.22)],.025,brass,root)
 rod('Fixed dial opening index',[(-2.07,0,1.10),(-2.07,0,1.24)],.025,line,root)
 xs=(.65,-.05,-.75) # follower order: nearest, middle, farthest
 wheels=[]
 for i,(x,gate) in enumerate(zip(xs,GATES)):
  wheel=empty('Wheel %d / %s'%(3-i,('nearest','middle','farthest')[i]),(x,0,0),root)
  ring_gate('Wheel %d gated rim'%(3-i),0,.12,WHEEL_R,.24,gate,GATE_HALF,GATE_FLOOR,blue,wheel)
  tube('Wheel hub',-.09,.09,.225,.36,0,TAU,steel,wheel)
  fly=axis('Wheel %d fixed fly'%(3-i),.14,-RHO,0,PIN_R,.20,copper,wheel)
  # The drive pin lies on the opposite face and reaches only the next fly.
  if i<2:axis('Wheel %d pickup pin'%(3-i),-.335,RHO,0,PIN_R,.57,silver,wheel)
  for j in range(8):
   aa=j*TAU/8
   if abs(wrap(aa-gate))<.4:continue
   mark=cube('Wheel witness',(.07,.92*math.cos(aa),.92*math.sin(aa)),(.014,.13,.018),line,.003,wheel);mark.rotation_euler.x=aa
  tube('Fixed isolation washer',x-.16,x-.12,.22,.40,0,TAU,silver,root)
  wheels.append(wheel)
 cam=empty('Drive cam rigidly keyed to spindle',(1.35,0,0),dial)
 ring_gate('Drive cam with nose pocket',0,.16,CAM_R,.13,CAM_GATE,.18,NOSE_R-.055,steel,cam)
 axis('Cam pickup pin',-.335,RHO,0,PIN_R,.57,silver,cam)
 tube('Wheel pack retaining collar',1.48,1.53,.22,.33,0,TAU,silver,root)
 boltroot=empty('Sliding bolt / carries lever pivot',parent=root)
 head=cube('Tall cabinet bolt head',(0,3.2,.7),(.65,.8,1.),steel,.035,boltroot)
 cube('Bolt tail',(1.90,1.88,.7),(.18,1.32,.30),steel,.025,boltroot)
 cube('Bolt transverse neck',(.93,2.42,.7),(2.10,.22,.30),steel,.025,boltroot)
 shank=cube('Bolt head rear shank',(0,2.68,.7),(.65,.48,.20),steel,.025,boltroot)
 for yy in (1.35,1.55):
  for zz in (.48,.92):cube('Fixed bolt guide',(1.97,yy,zz),(.18,.30,.12),brass,.015,root)
 lever=empty('Rigid fence lever on bolt',(1.58,P[0],P[1]),boltroot)
 # Offset section follows the La Gard conventional topology: fence extends
 # beyond the nose, toward the open side of the peripheral wheel gates.
 outline=[(.13,.13),(-.1,.16),(-2.6,.48),(-2.87,.38),(-2.83,.17),(-2.61,.16),(-2.04,.13),(-1.93,.17),(-1.88,.25),(-.04,-.12),(.13,-.12)]
 plate('Fence lever body',0,.12,outline,copper,lever)
 pivot=axis('Lever screw and bolt pivot',.08,0,0,.13,.60,silver,lever)
 nose=axis('Integral lever nose',-.22,NOSE[0]-P[0],NOSE[1]-P[1],.055,.32,copper,lever)
 fence=axis('Fence spanning three wheel gates',-1.20,FENCE[0]-P[0],FENCE[1]-P[1],FENCE_R,2.50,copper,lever)
 # One spring leg is fixed to a boss on the translating bolt; the other
 # hooks the lever. Its coil angle changes with lever rotation, maintaining
 # both physical endpoints while the pivot travels with the bolt.
 cube('Bolt spring anchor boss',(1.62,2.40,.7),(.50,.12,.12),steel,.015,boltroot)
 spring=rod('Lever bias spring / bolt anchor to lever hook',spring_points(REST),.018,silver,boltroot)
 cube('Case stop behind raised lever',(1.58,-.83,1.44),(.30,.18,.38),brass,.008,root)
 cube('Case stop support bridge',(.28,-.83,1.59),(2.70,.18,.12),brass,.015,root)
 # Compact the complete internal stack along the spindle axis. Uniform X
 # scaling of this carrier preserves every Y/Z contact and axial pin overlap.
 # The exterior dial, mounting hardware and full-width head remain unscaled.
 compact=empty('Compact internal case carrier',(-.612,0,0),root);compact.scale.x=.4
 outside_prefixes=('Combination mounting sleeve','Combination through-bolt','Combination outside mounting','Combination inner mounting','Fixed index support','Fixed dial')
 for obj in list(root.children):
  if obj in (compact,dial) or obj.name.startswith(outside_prefixes):continue
  obj.parent=compact
 cam.parent=compact
 for obj in (head,shank):obj.location.x=1.53;obj.scale.x*=2.5
 # Rebuild the curved wire in installed coordinates to keep its section round.
 spring.parent=root;spring.data.bevel_depth=.007
 bpy.context.view_layer.update()
 # One continuous visible output avoids coplanar head/shank seams. Keep the
 # hidden shank only as a named diagnostic section for the component audit.
 bpy.context.view_layer.objects.active=head
 fusion=head.modifiers.new('Integral bolt head and shank','BOOLEAN');fusion.operation='UNION';fusion.object=shank
 bpy.ops.object.modifier_apply(modifier=fusion.name);shank.hide_render=True
 # Full-width output passages are cut after compaction, in installed space.
 cut(wall,'Case bolt passage',(0,2.62,.7),(.73,.35,1.14));soften(wall,.012)
 cut(guide_web,'Guide bridge running channel',(.228,1.45,.7),(.30,.80,.36))
 rear_rim=bpy.data.objects.get('Combination rear case upright.001')
 cut(rear_rim,'Rear cover edge bolt passage',(0,2.48,.7),(.85,.35,1.15))
 parts=[
 dict(id='dial',title='Dial, spindle and drive cam',description='The dial and cam turn together. The cam carries the first drive pin; its gate later receives the lever nose.',object=dial,point=(-1.9,0,.7)),
 dict(id='wheels',title='Three gated wheels',description='Fixed flies and drive pins transfer rotation from the nearest wheel to the farthest. Reversal first takes up lost motion, leaving previously positioned wheels still.',object=wheels[1],point=(0,.6,.8)),
 dict(id='fence',title='Fence on the bolt-mounted lever',description='One rigid fence spans all three wheels. Every gate must admit it before the adjacent nose can enter the drive-cam pocket.',object=fence,point=(0,0,0)),
 dict(id='nose',title='Nose and drive-cam gate',description='The seated nose follows the turning cam. Its rigid lever pulls the pivot and bolt along the fixed guides; the fence withdraws outward through the wheel gates.',object=nose,point=(0,0,0)),
 dict(id='bolt',title='Sliding cabinet bolt',description='The bolt directly enters this cabinet keeper. This installation has no separate handle-operated safe boltwork. Door movement begins only after keeper clearance.',object=head,point=(0,0,0)),
 dict(id='case',title='Fixed case and hollow wheel post',description='The case supports a stationary hollow post, independent wheels, isolation washers and bolt guides. The spindle turns inside the post.',object=post,point=(0,0,0))]
 def update(t):
  s=combination_state(t,wrong);dial.rotation_euler.x=s['angle'];cam.rotation_euler.x=s['angle']
  for ob,a in zip(wheels,s['wheelAngles']):ob.rotation_euler.x=a
  boltroot.location.y=-s['motion'];lever.rotation_euler.x=s['leverAngle']
  spring.location.y=-s['motion']
  for pt,co in zip(spring.data.splines[0].points,spring_points(s['leverAngle'])):pt.co=(-.612+.4*co[0],co[1],co[2],1.)
  return s
 update(0.)
 def finish_installation(installation):
  # Surface mounting places the lock behind the door face. Its forend sweeps
  # toward the jamb around the real outside-face hinge. Move the complete
  # mortised receiving assembly, keeping socket and mounting seats together.
  import bpy
  receiving=[o for o in bpy.data.objects if o.name.startswith(('Fixed cabinet jamb','Fixed strike plate','Receiver ','Strike fixing'))]
  receiver_root=empty('Combination receiving frame clearance')
  for o in receiving:
   if o.parent is None:o.parent=receiver_root
  receiver_root.location.y=.24
  installation['keeperNear']+=.24
 return dict(finishInstallation=finish_installation,update=update,parts=parts,style='bolt',bolt=head,frameCount=480,animatedCurves=[spring],camera={'position':(12,7,5),'target':(0,.6,.25),'scale':17.5})

if __name__=='__main__':
 for wrong in (False,True):
  states=[combination_state(i/2000,wrong) for i in range(2001)]
  assert all(-1e-9<=s['motion']<=1.000001 for s in states)
  assert all(CONTACT-1e-9<=r<=TAU-CONTACT+1e-9 for s in states for r in s['relativeAngles'])
  # Check every wheel throughout each leg, including lost motion on reversal.
  for start,end,moving in [(0,.18,3),(.18,.33,2),(.33,.46,1),(.46,1,0)]:
   segment=states[round(start*2000):round(end*2000)+1]
   for j in range(3):
    travel=max(s['wheelAngles'][j] for s in segment)-min(s['wheelAngles'][j] for s in segment)
    assert (travel>1e-9)==(j<moving), (wrong,start,j,travel)
  for s in states:
   angles=[s['angle'],*s['wheelAngles']]
   for j,relative in enumerate(s['relativeAngles']):
    assert abs(wrap(angles[j]-angles[j+1]+math.pi-relative))<1e-8
  assert states[-1]['outputClear'] is (not wrong)
  assert states[-1]['blocked'] is wrong
  print('wrong=',wrong,'stroke=',states[-1]['motion'],'minimum final gate margin=',min(states[-1]['gateMargins']))
 for i in range(1060,2001):
  s=combination_state(i/2000)
  for j in range(64):
   a=j*TAU/64;y=s['fencePoint'][0]+FENCE_R*math.cos(a);z=s['fencePoint'][1]+FENCE_R*math.sin(a);rr=math.hypot(y,z)
   assert rr>=WHEEL_R-1e-6 or (rr>=GATE_FLOOR and abs(wrap(math.atan2(z,y)-GATE_ANGLE))<=GATE_HALF)
  if s['motion']>0:
   n=s['nosePoint'];wall_angle=s['angle']+CAM_GATE-.18
   distance=n[1]*math.cos(wall_angle)-n[0]*math.sin(wall_angle)
   assert abs(distance-.055)<1e-8
 print('fence/gate sweep and cam nose radial-wall engagement passed')
 print('direct cam stroke angle=',DRIVE_ANGLE,'rest lever=',REST,'rim stop=',RIM_STOP)
