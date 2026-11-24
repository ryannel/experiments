"""Installed cabinet opening studies. Geometry is sourced in the whole_* modules.
Build previews first; --render renders the inspected scene. No external assets.
"""
import bpy,bmesh,math,json,sys,argparse,shutil,importlib,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
p=argparse.ArgumentParser();p.add_argument('--family',choices=['pin','wafer','disc','warded','combination'],required=True);p.add_argument('--mode',choices=['correct','wrong'],default='correct');p.add_argument('--render',action='store_true');p.add_argument('--no-preview',action='store_true');p.add_argument('--preview-frame',type=int);a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
OUT=ROOT/'generated';OUT.mkdir(parents=True,exist_ok=True);FRAMES=ROOT/'frames/whole-library'/f'{a.family}-{a.mode}';FRAMES.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'templates/lever-correct.blend'))
from geometry import arc_tube, axis_cyl, camera, cube, cut, cylinder, empty, key_bow, keyframe, material, mesh_obj, rod, soften, tube
material('02 Plug / warm steel',(.36,.40,.40,1),.75,.28) if '02 Plug / warm steel' not in bpy.data.materials else None
material('07 Keyway',(.055,.068,.07,1),.05,.72) if '07 Keyway' not in bpy.data.materials else None
materials=['01 Housing / satin brass','02 Plug / warm steel','03 Key pins / ivory','06 Tools / coral','07 Keyway','05 Springs / silver','04 Driver pins / blue','08 Shear line']
brass,plug_mat,key_mat,tool_mat,dark_mat,spring_mat,driver_mat,line_mat=[bpy.data.materials[n] for n in materials]
scene=bpy.context.scene;scene.frame_set(1)
for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
for action in list(bpy.data.actions):bpy.data.actions.remove(action)
wood=material('Cabinet door / warm oak',(.29,.17,.085,1),0,.52);frame_mat=material('Cabinet frame / pale oak',(.46,.32,.17,1),0,.55)
root=empty('Installed mechanism and door')
ctx={k:globals()[k] for k in ['empty','cube','cylinder','axis_cyl','tube','rod','mesh_obj','soften','cut','key_bow','brass','plug_mat','key_mat','tool_mat','driver_mat','spring_mat','dark_mat','line_mat']};ctx.update(root=root,wrong=a.mode=='wrong',rootEmpty=root,wrongbool=a.mode=='wrong')
mechanism=importlib.import_module('whole_'+a.family).build(ctx)
N=mechanism.get('frameCount',240);style=mechanism['style'];parts=mechanism['parts']
ctx.update(wood=wood,frame_mat=frame_mat)
from installation_parts import install
installation=install(ctx,mechanism,a.family)
if mechanism.get('finishInstallation'):mechanism['finishInstallation'](installation)
hinge=installation['hinge'];output=installation['output'];keeper_near=installation['keeperNear']
# Camera sees the exposed near side and the rear output in one stable view.
view=mechanism.get('camera',dict(position=(12,-10,6) if style=='cam' else (-5,-10,5),target=(0,-.3,.35),scale=17.5))
cam_view=camera('Installed opening overview',view['position'],view['target'],view['scale'])
for name,loc,power,size in [('Key softbox',(-6,-7,10),1250,7),('Rim softbox',(4,6,8),1000,6),('Front fill',(-8,0,3),650,5)]:
 d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((0,0,.5))-o.location).to_track_quat('-Z','Y').to_euler();d.energy=power;d.shape='DISK';d.size=size
scene.camera=cam_view;scene.frame_start=1;scene.frame_end=N;scene.render.fps=24;scene.render.resolution_x=1600;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.cycles.samples=24;scene.cycles.use_denoising=True;scene.render.use_persistent_data=True
scene.render.image_settings.file_format='PNG';scene.render.engine='CYCLES'
try:
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='METAL';prefs.get_devices()
 for d in prefs.devices:d.use=d.type=='METAL'
 scene.cycles.device='GPU'
except Exception:scene.cycles.device='CPU'
animated=[o for o in bpy.data.objects if o.type in {'MESH','CURVE','EMPTY'} and (o==hinge or o==root or o in root.children_recursive)]
states=[];curve_last={};transform_last={}
for step in range((N-1)*2+1):
 f=1+step/2;t=(f-1)/(N-1);scene.frame_set(int(f),subframe=f%1)
 hinge.rotation_euler.z=0;s=mechanism['update'](t);bpy.context.view_layer.update()
 # Test output in the closed-door frame before allowing the distinct user action.
 ymax=max((output.matrix_world@Vector(v)).y for v in output.bound_box)
 clear=ymax<keeper_near-.04
 opened=max(0,min(1,(t-.84)/.12)) if clear else 0
 opened=opened*opened*(3-2*opened);hinge.rotation_euler.z=opened*math.radians(26)
 bpy.context.view_layer.update();worldmax=max((output.matrix_world@Vector(v)).y for v in output.bound_box)
 assert not opened or worldmax<keeper_near,('Output intersects frame during swing',a.family,f,worldmax)
 assert not s.get('blocked') or (not clear and not opened),('Blocked input released output',f)
 for o in animated:
  value=tuple(o.location)+tuple(o.rotation_euler)+tuple(o.scale)
  if o.name not in transform_last or transform_last[o.name]!=value:
   if o.name in transform_last:
    old=transform_last[o.name];o.location=old[:3];o.rotation_euler=old[3:6];o.scale=old[6:];keyframe(o,f=f-.5)
    o.location=value[:3];o.rotation_euler=value[3:6];o.scale=value[6:]
   keyframe(o,f=f);transform_last[o.name]=value
  if o.type=='CURVE':
   for spline in o.data.splines:
    for j,pt in enumerate(spline.points):
     ck=(o.name,spline.path_from_id(),j);value=tuple(pt.co)
     if ck not in curve_last or curve_last[ck]!=value:
      if ck in curve_last:
       saved=pt.co.copy();pt.co=curve_last[ck];pt.keyframe_insert(data_path='co',frame=f-.5);pt.co=saved
      pt.keyframe_insert(data_path='co',frame=f);curve_last[ck]=value
 s.update(t=t,cycleT=t,doorAngle=hinge.rotation_euler.z,outputClear=clear,boltClear=clear,outputMaxY=ymax,outputWorldMaxY=worldmax,keeperNear=keeper_near,style=style)
 if opened:s.update(title='Now pull the door open',text='The user moves the door and its lock. The keeper stays on the cabinet frame. Unlocking permits this separate movement; the key or dial does not power the door.')
 elif clear:s.update(title='Unlocked; the door is still closed',text='The locking '+('cam has rotated clear of the keeper' if style=='cam' else 'bolt has withdrawn from the keeper')+'. Finish the input movement, then pull the door open.')
 s.update(wholeStage=s['title'],wholeExplanation=s['text']);s.setdefault('margins',[]);s.setdefault('offsets',[]);s.setdefault('engagement',0)
 if step%2==0:states.append(s)
# Fit the fixed camera to the whole animation, including the withdrawn key and
# opened door. This does not introduce camera motion or hide an end-pose crop.
extent=1.
for f in range(1,N+1):
 scene.frame_set(f);bpy.context.view_layer.update()
 for o in scene.objects:
  if o.type not in {'MESH','CURVE'} or o.hide_render:continue
  for v in o.bound_box:
   q=world_to_camera_view(scene,cam_view,o.matrix_world@Vector(v))
   extent=max(extent,abs(q.x-.5)*2,abs(q.y-.5)*2)
cam_view.data.ortho_scale*=extent*1.045
for f,s in enumerate(states,1):
 scene.frame_set(f);bpy.context.view_layer.update();labels=[]
 for part in parts:
  o=part['object'];q=world_to_camera_view(scene,cam_view,o.matrix_world@Vector(part.get('point',(0,0,0))))
  labels.append(dict(object=o.name,point=list(part.get('point',(0,0,0))),id=part['id'],text=part['title'],description=part['description'],px=round(q.x*1600,2),py=round((1-q.y)*900,2),view='whole',role='part'))
 s['annotations']=labels
for action in bpy.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
scene.frame_set(1);dest=OUT/f'{a.family}-{a.mode}.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dest));(OUT/f'{a.family}-{a.mode}-states.json').write_text(json.dumps(states))
source_files=['build_whole_library.py','installation_parts.py','geometry.py','whole_'+a.family+'.py']+(['whole_wafer.py'] if a.family=='pin' else [])
report=dict(sourceSha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in source_files},family=a.family,mode=a.mode,frames=N,subframeSamples=(N-1)*2+1,sceneSha256=hashlib.sha256(dest.read_bytes()).hexdigest(),checks=['Blocked input cannot clear keeper','Output clears fixed frame throughout sampled door swing'],limitations='Mechanism-specific contact checks are documented separately; the installation check alone is not an anatomy validation.')
(OUT/f'{a.family}-{a.mode}-installation-check.json').write_text(json.dumps(report,indent=2))
preview=[1,round(N*.22),round(N*.50),round(N*.68),round(N*.83),N]
cache={}
for f in (range(1,N+1) if a.render else ([a.preview_frame] if a.preview_frame else [] if a.no_preview else preview)):
 s=states[f-1];signature=json.dumps({k:v for k,v in s.items() if k not in ['t','cycleT','annotations']},sort_keys=True);path=FRAMES/f'{f:04d}.png'
 if a.render and signature in cache:shutil.copy2(cache[signature],path);continue
 scene.frame_set(f);scene.render.filepath=str(path);bpy.ops.render.render(write_still=True);cache[signature]=path;print(f'WHOLE_FRAME {a.family} {a.mode} {f}/{N}',flush=True)
