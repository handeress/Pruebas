import bpy, pickle, numpy as np, math, sys, random
args=dict(a.split("=") for a in sys.argv[1:])
W=int(args.get("w",1024)); SAMPLES=int(args.get("s",32)); STEREO=args.get("stereo","0")=="1"
CX,CY,CZ=float(args.get("x",12.2)),float(args.get("y",-95.0)),float(args.get("z",1.6))
AZ=float(args.get("az",225)); OUT=args.get("out","prueba.png")
d=pickle.load(open("/home/claude/pano/geo.pkl","rb"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
OFF=np.array([CX,CY,0.0])
def wood(name,base,var=0.25,rough=0.55,scale=6):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N["Principled BSDF"]; b.inputs["Roughness"].default_value=rough
    tc=N.new("ShaderNodeTexCoord"); mp=N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(scale,scale,scale)
    wv=N.new("ShaderNodeTexNoise"); wv.inputs["Scale"].default_value=3; wv.inputs["Detail"].default_value=8; wv.inputs["Roughness"].default_value=0.6
    oi=N.new("ShaderNodeObjectInfo")
    ramp=N.new("ShaderNodeValToRGB"); c0=ramp.color_ramp.elements[0]; c1=ramp.color_ramp.elements[1]
    c0.color=(*[x*(1-var) for x in base],1); c1.color=(*[min(1,x*(1+var)) for x in base],1)
    mix=N.new("ShaderNodeMath"); mix.operation='MULTIPLY_ADD'; mix.inputs[1].default_value=0.6
    L.new(tc.outputs["Object"],mp.inputs["Vector"]); L.new(mp.outputs["Vector"],wv.inputs["Vector"])
    L.new(wv.outputs["Fac"],mix.inputs[0]); L.new(oi.outputs["Random"],mix.inputs[2])
    hm=N.new("ShaderNodeMath"); hm.operation='MULTIPLY'; hm.inputs[1].default_value=0.62
    L.new(mix.outputs[0],hm.inputs[0]); L.new(hm.outputs[0],ramp.inputs["Fac"])
    L.new(ramp.outputs["Color"],b.inputs["Base Color"]); return m
def plain(name,col,rough=0.6,metal=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal; return m
def glass():
    m=bpy.data.materials.new("vidrio"); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    for n in list(N): N.remove(n)
    o=N.new("ShaderNodeOutputMaterial"); t=N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value=(0.9,0.95,0.95,1)
    g=N.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value=0.02
    fr=N.new("ShaderNodeFresnel"); fr.inputs[0].default_value=1.5
    geo=N.new("ShaderNodeNewGeometry"); inv=N.new("ShaderNodeMath"); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1
    L.new(geo.outputs["Backfacing"],inv.inputs[1]); mul=N.new("ShaderNodeMath"); mul.operation='MULTIPLY'
    L.new(fr.outputs[0],mul.inputs[0]); L.new(inv.outputs[0],mul.inputs[1])
    mx=N.new("ShaderNodeMixShader"); L.new(mul.outputs[0],mx.inputs[0]); L.new(t.outputs[0],mx.inputs[1]); L.new(g.outputs[0],mx.inputs[2])
    L.new(mx.outputs[0],o.inputs[0]); return m
# leído: colores de Revit cambiados por madera real
PINO=wood("pino",(0.55,0.32,0.13)); TECA=wood("teca",(0.26,0.11,0.035),rough=0.45)
SAPAN=wood("sapan",(0.17,0.045,0.015)); DECK=wood("piso",(0.24,0.10,0.035),rough=0.4)
TECHO=wood("machimbre",(0.50,0.30,0.12)); VID=glass()
MET=plain("metal",(0.35,0.35,0.35),0.4,1.0); NEG=plain("superboard",(0.12,0.12,0.12),0.8)
CER=plain("ceramica",(0.85,0.82,0.75),0.3); BLA=plain("blanco",(0.85,0.84,0.8),0.2)
mapa={"Hoja":PINO,"Fachada sapan":SAPAN,"Fachada Teca":TECA,"Machimbre techo":TECHO,"Machimbre pino muros":PINO,
 "Machimbre techo deposito":TECHO,"Bastidor techo":PINO,"Deck":DECK,"Vidrio":VID,"AGUA":VID,"Cerezo":TECA,
 "Entablados de madera, aglomerado":PINO,"Superboard negro":NEG,"Azulejo de cerámica":CER,"Porcelana, lino":BLA,
 "Laminado, lino, mate":BLA,"Laminado, Marfil, Mate":BLA,"Natural Acrylic Stone_Himacs_CB330C_ S28 Alpine White":BLA}
import ifcopenshell
f=ifcopenshell.open("/home/claude/ifc/suesca.ifc")
nombre={}
for st in f.by_type("IfcSurfaceStyle"):
    for r in st.Styles: nombre["IfcSurfaceStyleRendering-%d"%r.id()]=(st.Name, r)
cache={}
def mat_for(k):
    if k in cache: return cache[k]
    n,r=nombre.get(k,("default",None))
    if n in mapa: m=mapa[n]
    elif n.startswith(("00 ","01 ")): m=PINO   # columnas con color de control
    elif any(s in n for s in ("Acero","Hierro","Metal","Steel","Tirador")): m=MET
    elif r is not None and r.SurfaceColour: c=r.SurfaceColour; m=plain(n,(c.Red**2.2,c.Green**2.2,c.Blue**2.2))
    else: m=plain("def",(0.6,0.6,0.6))
    cache[k]=m; return m
for x in d:
    v=x["v"]-OFF; fa=x["f"]
    me=bpy.data.meshes.new(str(x["id"])); me.from_pydata(v.tolist(),[],fa.tolist()); me.update()
    for k in x["mats"]: me.materials.append(mat_for(k))
    if len(x["mats"]): 
        mid=x["mid"] if len(x["mid"])==len(fa) else np.zeros(len(fa),int)
        me.polygons.foreach_set("material_index",np.clip(mid,0,None).astype(np.int32))
    ob=bpy.data.objects.new(x["cls"]+"_"+str(x["id"]),me); sc.collection.objects.link(ob)
    ob.location=(0,0,0)
# terreno simple
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-1.6))
g=bpy.context.object; g.data.materials.append(plain("pasto",(0.10,0.16,0.05),0.9))
# mundo y sol
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; N=w.node_tree.nodes
sky=N.new("ShaderNodeTexSky")
try: sky.sky_type='NISHITA'
except Exception: pass
try: sky.sun_elevation=math.radians(35); sky.sun_rotation=math.radians(200)
except Exception: pass
w.node_tree.links.new(sky.outputs[0],N["Background"].inputs[0]); N["Background"].inputs[1].default_value=0.35
sun=bpy.data.lights.new("sol","SUN"); sun.energy=4; sun.angle=math.radians(1)
so=bpy.data.objects.new("sol",sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(55),0,math.radians(200+90))
# cámara
cd=bpy.data.cameras.new("cam"); cd.type='PANO'
try: cd.panorama_type='EQUIRECTANGULAR'
except Exception: cd.cycles.panorama_type='EQUIRECTANGULAR'
cam=bpy.data.objects.new("cam",cd); sc.collection.objects.link(cam); sc.camera=cam
cam.location=(0,0,CZ); cam.rotation_euler=(math.radians(90),0,math.radians(AZ-90))
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=True
sc.cycles.max_bounces=6; sc.cycles.transparent_max_bounces=32; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False
sc.render.resolution_x=W; sc.render.resolution_y=W//2; sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
sc.view_settings.exposure=float(args.get("ev",0.3))
try: sc.view_settings.look='AgX - Punchy'
except Exception: pass
if STEREO:
    sc.render.use_multiview=True; sc.render.views_format='STEREO_3D'
    cd.stereo.interocular_distance=0.064; cd.stereo.convergence_mode='PARALLEL'
    cd.stereo.use_spherical_stereo=True; cd.stereo.use_pole_merge=True
    cd.stereo.pole_merge_angle_from=math.radians(60); cd.stereo.pole_merge_angle_to=math.radians(75)
    sc.render.image_settings.views_format='STEREO_3D'
    sc.render.image_settings.stereo_3d_format.display_mode='TOPBOTTOM'
    sc.render.image_settings.stereo_3d_format.use_squeezed_frame=False
sc.render.image_settings.file_format='JPEG' if OUT.endswith(".jpg") else 'PNG'
sc.render.image_settings.quality=90
sc.render.filepath="/home/claude/pano/"+OUT
if args.get("probe")=="1":
    from mathutils import Vector
    dg=bpy.context.evaluated_depsgraph_get()
    for az in range(0,360,15):
      for el in (-30,0,40,80):
        a=math.radians(az); e=math.radians(el)
        dv=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)))
        hit,loc,nor,idx,ob,_=sc.ray_cast(dg,Vector((0,0,CZ)),dv)
        if hit:
          m=ob.material_slots[ob.data.polygons[idx].material_index].material.name if ob.material_slots else "-"
          print("AZ",az,el,ob.name,m,round((loc-Vector((0,0,CZ))).length,2))
    sys.exit()
bpy.ops.render.render(write_still=True)
print("ok",OUT)
