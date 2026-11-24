"""Geometry helpers shared by the installed lock scenes."""
import math

import bmesh
import bpy
from mathutils import Vector


def material(name, rgba, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def mesh_obj(name, verts, faces, mat, parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def arc_tube(name, x0, x1, r0, r1, start, end, mat, parent=None, steps=72):
    verts = []
    for x in (x0, x1):
        for radius in (r0, r1):
            for i in range(steps + 1):
                a = start + (end - start) * i / steps
                verts.append((x, radius * math.sin(a), radius * math.cos(a)))
    faces = []
    n = steps + 1
    for i in range(steps):
        for base in (0, 2*n):
            faces.append((base+i, base+i+1, base+n+i+1, base+n+i))
        for base in (0, n):
            faces.append((base+i, base+2*n+i, base+2*n+i+1, base+i+1))
    for i in (0, steps):
        faces.append((i, n+i, 3*n+i, 2*n+i))
    return mesh_obj(name, verts, faces, mat, parent)


def cylinder(name, radius, depth, location, mat, parent=None, vertices=48, bevel=.025):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft machined edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.affect = "EDGES"
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    if parent:
        obj.parent = parent
    return obj


def cube(name, location, scale, mat, bevel=.03, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("Soft edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    if parent:
        obj.parent = parent
    return obj


def rod(name, points, radius, mat, parent=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    poly = curve.splines.new("POLY")
    poly.points.add(len(points)-1)
    for p, point in zip(poly.points, points):
        p.co = (*point, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj




def camera(name,pos,target,scale):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;return o


def empty(name,loc=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=loc;o.parent=parent;return o


def soften(o,width=.02):
 mod=o.modifiers.new('Machined edge radius','BEVEL');mod.width=width;mod.segments=3
 o.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL');return o


def axis_cyl(name,x,y,z,r,depth,mat,parent=None):
 o=cylinder(name,r,depth,(x,y,z),mat,parent,96,.015);o.rotation_euler.y=math.pi/2;return o


def cut(o,name,loc,dims):
 cutter=cube(name,loc,dims,bpy.data.materials["07 Keyway"],0);bpy.context.view_layer.update();bpy.context.view_layer.objects.active=o
 m=o.modifiers.new(name,'BOOLEAN');m.operation='DIFFERENCE';m.object=cutter
 bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(cutter,do_unlink=True)


def tube(name,x0,x1,r0,r1,start,end,mat,parent=None):
 o=arc_tube(name,x0,x1,r0,r1,start,end,mat,parent,96)
 bm=bmesh.new();bm.from_mesh(o.data)
 if abs(end-start-math.tau)<1e-6:bmesh.ops.delete(bm,geom=list(bm.faces)[-2:],context='FACES_ONLY')
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 return soften(o,.012)


def keyframe(o,paths=('location','rotation_euler','scale'),f=1):
 for path in paths:o.keyframe_insert(data_path=path,frame=f)


def key_bow(name,x,y,z,parent):
 # Solid rounded head with a small, offset keyring hole; one continuous mesh.
 verts=[];faces=[];segments=96
 for yy in (y-.14,y+.14):
  for inner in (False,True):
   for i in range(segments):
    t=i*math.tau/segments;c=math.cos(t);sn=math.sin(t)
    xx=x-.36+.20*c if inner else x+.86*math.copysign(abs(c)**.5,c)
    zz=z+.24*sn if inner else z+.68*math.copysign(abs(sn)**.5,sn)
    verts.append((xx,yy,zz))
 for i in range(segments):
  j=(i+1)%segments
  for a,b in ((0,96),(192,288),(0,192),(96,288)):
   faces.append((a+i,a+j,b+j,b+i))
 o=mesh_obj(name,verts,faces,bpy.data.materials["06 Tools / coral"],parent)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 soften(o,.04)
 return o
