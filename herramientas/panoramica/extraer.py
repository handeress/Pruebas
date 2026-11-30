import ifcopenshell, ifcopenshell.geom, numpy as np, pickle, sys
f=ifcopenshell.open(sys.argv[1])
s=ifcopenshell.geom.settings(); s.set("use-world-coords",True)
it=ifcopenshell.geom.iterator(s,f,4)
out=[]
if it.initialize():
  while True:
    sh=it.get(); e=f.by_id(sh.id)
    if not e.is_a("IfcOpeningElement") and not e.is_a("IfcSpace") and not e.is_a("IfcDistributionPort"):
      g=sh.geometry
      v=np.array(g.verts).reshape(-1,3); fa=np.array(g.faces).reshape(-1,3)
      mats=[m.name for m in g.materials]; mid=np.array(g.material_ids)
      out.append(dict(id=sh.id,cls=e.is_a(),tipo=(e.ObjectType or ""),name=e.Name or "",v=v,f=fa,mats=mats,mid=mid))
    if not it.next(): break
pickle.dump(out,open(sys.argv[2],"wb"))
print(len(out))
