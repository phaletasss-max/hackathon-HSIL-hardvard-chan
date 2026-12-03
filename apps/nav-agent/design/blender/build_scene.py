"""Blender 4.2+ procedural starter. Run locally via Blender, not plain Python."""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("design/output"))
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--glb", action="store_true")
    parser.add_argument("--samples", type=int, default=32, choices=(16,32,64,128))
    return parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])

def material(name, color, roughness=.35, metallic=0, transmission=0, emission=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=roughness
    p.inputs["Metallic"].default_value=metallic
    p.inputs["Transmission Weight"].default_value=transmission
    p.inputs["Emission Color"].default_value=(*color,1)
    p.inputs["Emission Strength"].default_value=emission
    return m

def attach(obj, name, mat):
    obj.name=name
    obj.data.materials.append(mat)
    return obj

def rounded_box(name, location, dimensions, radius, mat):
    bpy.ops.mesh.primitive_cube_add(size=1,location=location)
    obj=bpy.context.object
    obj.dimensions=dimensions
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bevel=obj.modifiers.new("Rounded edges","BEVEL")
    bevel.width=radius
    bevel.segments=6
    obj.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return attach(obj,name,mat)

def sphere(name, location, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=radius,location=location)
    obj=attach(bpy.context.object,name,mat)
    for face in obj.data.polygons: face.use_smooth=True
    return obj

def ring(name, radius, thickness, center, rotation, mat):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=8,major_radius=radius,minor_radius=thickness,location=center,rotation=rotation)
    obj=attach(bpy.context.object,name,mat)
    for face in obj.data.polygons: face.use_smooth=True
    return obj

def point_at(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

def area(name, loc, power, color, size, target):
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power
    data.color=color
    data.shape="DISK"
    data.size=size
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=loc
    point_at(obj,target)

def main():
    args=arguments()
    args.out=args.out.resolve()
    args.out.mkdir(parents=True,exist_ok=True)
    # Fresh generated scene; never modifies an existing .blend on disk.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1280
    scene.render.resolution_y=720
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.world=bpy.data.worlds.new("Deep emerald studio")
    scene.world.use_nodes=True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.012,.042,.038,1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.35
    glass=material("Medical teal translucent",(.035,.48,.34),.23,.12,.25)
    mint=material("Mint signal",(.32,.94,.72),.25,.05,emission=.8)
    white=material("Clinical white",(.84,.99,.93),.3,emission=.4)
    base=material("Deep emerald satin",(.015,.11,.09),.4,.25)
    floor=material("Studio floor",(.018,.055,.052),.52,.08)
    center=(0,0,1.85)
    core=rounded_box("Medical core",center,(1.65,1.65,1.65),.23,glass)
    # Cross on camera-facing -Y side; two intersecting meshes form one symbol.
    cross_v=rounded_box("Cross vertical",(0,-.85,1.85),(.23,.12,1.02),.045,white)
    cross_h=rounded_box("Cross horizontal",(0,-.85,1.85),(1.02,.12,.23),.045,white)
    # Parent under core without changing world coordinates.
    for obj in (cross_v,cross_h):
        matrix=obj.matrix_world.copy()
        obj.parent=core
        obj.matrix_world=matrix
    for i,(radius,rot) in enumerate(((1.55,(.35,.5,.0)),(1.72,(1.1,.15,.7)),(1.9,(.8,1.05,.3))),1):
        orbit=ring(f"Orbit {i}",radius,.019,center,rot,mint)
        angle=i*2.0
        local=Vector((radius*math.cos(angle),radius*math.sin(angle),0))
        pos=Vector(center)+orbit.rotation_euler.to_matrix()@local
        sphere(f"Signal node {i}",pos,.085,mint)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=1.8,depth=.16,location=(0,0,.10))
    attach(bpy.context.object,"Platform",base)
    ring("Platform signal",1.62,.023,(0,0,.20),(0,0,0),mint)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0))
    attach(bpy.context.object,"Studio floor",floor)
    bpy.ops.object.camera_add(location=(5,-8,4.2))
    camera=bpy.context.object
    camera.name="Hero camera"
    camera.data.type="ORTHO"
    camera.data.ortho_scale=6.8
    point_at(camera,(0,0,1.7))
    scene.camera=camera
    area("Key softbox",(2,-4,7),1150,(.76,1,.92),5,center)
    area("Mint rim",(-4,2,4),1050,(.27,1,.73),4,center)
    area("Fill",(4,3,3),550,(.65,.8,1),3,center)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out/"rutasana-hero.blend"))
    if args.glb:
        # Export only the core/orbits/nodes/platform; omit camera, floor and lights.
        bpy.ops.object.select_all(action="DESELECT")
        for obj in scene.objects:
            if obj.type=="MESH" and obj.name!="Studio floor":
                obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(args.out/"rutasana-hero.glb"),export_format="GLB",use_selection=True)
    if args.render:
        scene.render.filepath=str(args.out/"rutasana-hero.png")
        bpy.ops.render.render(write_still=True)
    print(f"RutaSana concept written to {args.out}")

if __name__=="__main__":
    main()
