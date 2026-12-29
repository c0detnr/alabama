"""Build a local, single-file Three.js viewer from V5 GLB and camera positions."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "GAFTI-5-V5"
LABELS = {
    "koltuk-detay":"Kemer ve koltuk","telsiz":"Telsiz","harita":"Seyir masası","sahanlik":"Üst çıkış",
    "pilot": "Pilot bakışı", "koltuk": "Pilot koltuğu", "aletler": "Göstergeler",
    "sol": "Sol konsol", "sag": "Sağ konsol", "tavan": "Tavan paneli",
    "arka": "Kokpit girişi", "kopru": "Komuta köprüsü", "alcak": "Alçak bakış",
    "sol-goz": "Soldan bakış", "sag-goz": "Sağdan bakış", "giris": "Makine dairesi",
    "guc": "Güç bölmesi", "hidrolik": "Hidrolik ve soğutma", "merdiven": "Merdiven",
    "asansor": "Arka asansör", "kesit": "İki katın kesiti", "dis": "Ön görünüş",
    "arka-dis": "Arka görünüş"
}

SHELL = """<!doctype html>
<html lang="tr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GAFTI-5 / V5 • İç mekân</title>
<style>
:root{color-scheme:dark;--edge:#38423e;--ink:#edf0ec;--muted:#a7b1ad;--accent:#efbe74}
*{box-sizing:border-box}
body{height:100vh;height:100dvh;display:grid;grid-template-rows:auto 1fr auto;margin:0;overflow:hidden;background:#101514;color:var(--ink);font:14px system-ui,sans-serif}
main{min-height:0;position:relative;background:linear-gradient(#77848d,#c3c9c8 53%,#878e8e)}
canvas{display:block;cursor:grab;touch-action:none}
canvas:active{cursor:grabbing}
header,nav,footer,section,aside{display:flex;align-items:center;gap:8px}
header,footer{padding:11px 18px;justify-content:space-between}
header{border-bottom:1px solid var(--edge)}
section{font-size:19px;letter-spacing:-.6px;font-weight:750;white-space:nowrap}
section:before{content:"";width:5px;height:17px;margin:0 9px 0 3px;transform:skew(-22deg);background:var(--accent);box-shadow:8px 0 var(--accent)}
small,b{font:12px ui-monospace,monospace;letter-spacing:1px;color:var(--accent)}
button,select{height:35px;border:1px solid var(--edge);background:#1b211f;color:inherit;font:600 13px system-ui;border-radius:5px;padding:0 10px;cursor:pointer}
button:hover,select:hover{border-color:var(--muted)}
button:focus-visible,select:focus-visible{outline:2px solid var(--accent)}
#views{width:200px}
#lights{width:138px}
footer{font-size:12px;border-top:1px solid var(--edge);color:var(--muted)}
footer span:last-child{font:11px ui-monospace,monospace;letter-spacing:1px}
output,#info{position:absolute;background:#101514ef;border:1px solid var(--edge);padding:12px;border-radius:5px}
output{top:45%;left:50%;transform:translate(-50%,-50%);text-align:center}
#info{bottom:12px;left:12px;max-width:calc(100vw - 24px);overflow-wrap:anywhere}
#info span{display:block;font:12px ui-monospace,monospace;color:var(--accent);margin-top:6px}
#info button{height:24px;margin-left:14px;float:right}
@media(max-width:900px){footer span:last-child,b{display:none}header{padding:8px}footer{padding:7px 10px;font-size:11px}}
@media(max-width:690px){section,#prev,#next{display:none}#views{width:40vw}#lights{width:34vw}
button,select{padding:0 5px;font-size:12px}nav,aside,header{gap:4px}}
</style>
<header>
<section>GAFTI-5 <small>V5</small></section>
<nav aria-label="Kamera">
<button id="prev" title="Önceki bakış" aria-label="Önceki bakış">←</button>
<select aria-label="Görüş noktası" id="views"></select>
<button id="next" title="Sonraki bakış" aria-label="Sonraki bakış">→</button>
<button id="reset" title="Bakışı ve parçaları sıfırla (R)">Sıfırla</button>
</nav>
<aside><b>IŞIK</b><select aria-label="Aydınlatma" id="lights">
<option>Kapalı</option><option>Yardımcı güç</option><option selected>Operasyonel</option><option>Acil durum</option>
</select></aside>
</header>
<main><output>Model yükleniyor…</output>
<div id="info" hidden><button aria-label="Kapat">×</button><strong></strong><span></span></div></main>
<footer><span>Sürükle ve bak · Tekerlekle yaklaş · WASD ile gez · Q / E ile alçal veya yüksel · Parçaya tıkla</span>
<span>İNCELEME &nbsp; / &nbsp; TEMSİLİ VERİ</span></footer>
"""

# Reuse the exact renderer, glTF parser and math classes bundled in V3.
# The bindings live inside that bundle's closure. Only replace its startup code.
APP = r"""
;(async function(){
  const {WebGLRenderer,Scene,PerspectiveCamera,GLTFLoader,Vector3,Ray,Plane,Box3,InstancedMesh,
    DirectionalLight,PointLight,HemisphereLight,Object3D,Mesh,PlaneGeometry,ShadowMaterial,
    ACESFilmicToneMapping,PCFShadowMap}=engine;
  const $=s=>document.querySelector(s);
  const root=$('main'), list=$('#views'), mode=$('#lights'), pane=$('#info');
  const renderer=new WebGLRenderer({antialias:true,alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
  renderer.toneMapping=ACESFilmicToneMapping;
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.type=PCFShadowMap;
  const canvas=renderer.domElement;
  root.prepend(canvas);
  const camera=new PerspectiveCamera(60,1,.009,240);
  camera.rotation.order='YXZ';
  const scene=new Scene(), vec=(x,y,z)=>new Vector3(x,z,-y);
  function decode(encoded){
    if(Uint8Array.fromBase64)return Uint8Array.fromBase64(encoded);
    const data=atob(encoded), bytes=new Uint8Array(data.length);
    for(let i=0;i<data.length;i++)bytes[i]=data.charCodeAt(i);
    return bytes;
  }
  const bytes=decode($('#model').textContent);
  const model=(await new GLTFLoader().parseAsync(bytes.buffer,'')).scene;
  scene.add(model);
  model.updateMatrixWorld(true);
  const anchors=new Map(), links=[], meshes=[], materials=new Map(), outside=new Set(), original=new Map();
  const region=new Box3(new Vector3(-2.75,8.44,-4.4),new Vector3(2.75,14.4,4.8));
  model.traverse(o=>{
    if(o.userData.name)anchors.set(o.userData.name,o);
    if(o.userData.anchor)links.push(o);
    if(o.isLight)o.visible=false;
    if(o.userData.interaction_id)original.set(o,{p:o.position.clone(),q:o.quaternion.clone(),on:false});
    if(!o.isMesh)return;
    meshes.push(o);
    const m=o.material;
    o.receiveShadow=true;
    o.castShadow=!m.transparent;
    if(m.transparent)m.depthWrite=false;
    if(!materials.has(m))materials.set(m,{color:m.color.clone(),power:m.emissiveIntensity});
    if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
    const b=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
    if(!region.intersectsBox(b)||Math.abs(b.getCenter(new Vector3()).x)>3)outside.add(o);
  });
  // The legacy exporter duplicates even identical screws and keycaps. Instance
  // only byte-identical, static, opaque parts, retaining originals for picking.
  const repeats=new Map();
  for(const mesh of meshes){
    const g=mesh.geometry;
    if(mesh.material.transparent||mesh.children.length||mesh.matrixWorld.determinant()<=0||
       !g.index||g.attributes.position.count>1800||mesh.isSkinnedMesh||mesh.isInstancedMesh)continue;
    let parent=mesh;
    while(parent&&!original.has(parent))parent=parent.parent;
    if(parent||mesh.userData.anchor)continue;
    const fields=[['index',g.index],...Object.entries(g.attributes)];
    if(fields.some(([,a])=>a.isInterleavedBufferAttribute))continue;
    const id=[mesh.material.id,outside.has(mesh),...fields.map(([key,a])=>
      [key,a.itemSize,a.normalized,a.array.constructor.name,a.count])].join('|');
    if(!repeats.has(id))repeats.set(id,[]);
    const options=repeats.get(id);
    const same=options.find(parts=>fields.every(([key,a])=>{
      const ref=key==='index'?parts[0].geometry.index:parts[0].geometry.attributes[key];
      return a.array===ref.array||a.array.every((v,k)=>v===ref.array[k]);
    }));
    if(same)same.push(mesh);else options.push([mesh]);
  }
  for(const options of repeats.values())for(const parts of options){
    if(parts.length<2)continue;
    const first=parts[0], batch=new InstancedMesh(first.geometry,first.material,parts.length);
    parts.forEach((o,i)=>{batch.setMatrixAt(i,o.matrixWorld);o.layers.disable(0)});
    batch.castShadow=batch.receiveShadow=true;
    if(outside.has(first))outside.add(batch);
    scene.add(batch);
  }
  repeats.clear();
  const anchor=new Object3D(), sky=new HemisphereLight(0xe3efff,0xc3b39a,1.45);
  anchor.position.y=9;
  scene.add(anchor,sky);
  function beam(x,y,z,color){
    const l=new DirectionalLight(color,1);
    l.position.set(x,y,z);l.target=anchor;scene.add(l);return l;
  }
  const sun=beam(-14,33,18,0xffedce), fill=beam(15,16,15,0xd3e5ff), rim=beam(6,20,-15,0xd4eaff);
  sun.castShadow=true;
  Object.assign(sun.shadow.camera,{left:-18,right:18,top:18,bottom:-18,near:1,far:65});
  sun.shadow.mapSize.set(1024,1024);
  sun.shadow.normalBias=.034;sun.shadow.bias=-.00042;
  const ground=new Mesh(new PlaneGeometry(180,180),new ShadowMaterial({opacity:.24}));
  ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;scene.add(ground);
  const cabin=[[0,-2.34,13.04],[0,.68,13.45],[0,.36,10.96]].map(pos=>{
    const l=new PointLight(0xffebc8,1,3.8,1.6);
    l.position.copy(vec(...pos));scene.add(l);return l;
  });
  let orbit=false, cut=false, distance=1, lens=18, dirty=false;
  const target=new Vector3(), keys=new Set(), plane=new Plane(new Vector3(1,0,0),.015);
  // glTF stores the rest pose. Reconstruct the two Blender tracking constraints.
  function rig(){
    for(const rod of links){
      const end=anchors.get(rod.userData.anchor);
      const v=rod.parent.worldToLocal(end.getWorldPosition(new Vector3())).sub(rod.position);
      if(rod.userData.span)rod.scale.z=v.length()/rod.userData.span;
      rod.quaternion.setFromUnitVectors(vec(0,1,0),v.normalize());
    }
  }
  function render(){
    if(dirty)return;
    dirty=true;
    requestAnimationFrame(()=>{dirty=false;renderer.render(scene,camera)});
  }
  function light(){
    const i=mode.selectedIndex, open=orbit&&!cut;
    const power=open?1:[.055,.28,.82,.105][i];
    sky.intensity=1.65*power;
    sun.intensity=(open?3.25:.65)*power;
    fill.intensity=(open?1.48:.82)*power;
    rim.intensity=(open?3.8:1.03)*power;
    cabin.forEach((l,k)=>{
      l.color.set(i===3?0xff2614:i===0?0xff7f38:k===0?0xffefce:0xe8f5ff);
      l.intensity=[.032,.45,2.85,1.9][i]*(k===0?.38:1);
    });
    renderer.toneMappingExposure=open?1.16:1.46;
    root.style.background=open||cut?'':'linear-gradient(#47545a,#aab7b8 58%,#676e70)';
    for(const [m,v] of materials){
      const n=m.name;
      const screen=/^(optic|arm|hull|LCD|B5 Harita)$/i.test(n);
      const alarm=/M5 Red|acil|emergency|alarm|uyarı/i.test(n);
      let mult=alarm?[.14,.3,.52,1.65][i]:[0,.34,.86,.08][i];
      if(screen){
        mult=[0,/hull|LCD/i.test(n)?.5:0,.81,/hull/i.test(n)?.55:0][i];
        m.color.copy(v.color).multiplyScalar(mult);
      }
      if(m.emissive)m.emissiveIntensity=v.power*mult;
    }
    render();
  }
  mode.onchange=light;
  function resize(){
    const w=root.clientWidth,h=Math.max(1,root.clientHeight);
    renderer.setSize(w,h);
    camera.aspect=w/h;
    camera.fov=Math.min(120,2*Math.atan(18/lens/Math.min(1.78,camera.aspect))*180/Math.PI);
    camera.updateProjectionMatrix();render();
  }
  function choose(id){
    list.value=id;
    const [p,q,f]=views[id];
    cut=id==='kesit';
    orbit=cut||id==='dis'||id==='arka-dis';
    lens=f;
    target.copy(vec(...q));camera.position.copy(vec(...p));camera.lookAt(target);
    distance=camera.position.distanceTo(target);
    for(const o of outside)o.visible=!cut;
    renderer.clippingPlanes=cut?[plane]:[];
    ground.visible=orbit&&!cut;
    renderer.shadowMap.needsUpdate=true;
    pane.hidden=true;
    resize();light();
  }
  for(const id of Object.keys(views))list.add(new Option(labels[id]||id,id));
  list.onchange=()=>choose(list.value);
  const cycle=n=>choose(list.options[(list.selectedIndex+n+list.length)%list.length].value);
  $('#prev').onclick=()=>cycle(-1);
  $('#next').onclick=()=>cycle(1);
  $('#reset').onclick=()=>{
    for(const [o,s] of original){o.position.copy(s.p);o.quaternion.copy(s.q);s.on=false}
    rig();choose(list.value);
  };
  $('#info button').onclick=()=>pane.hidden=true;
  function inspect(x,y){
    const b=canvas.getBoundingClientRect();
    const point=new Vector3((x-b.left)/b.width*2-1,1-(y-b.top)/b.height*2,.5).unproject(camera);
    const ray=new Ray(camera.position,point.sub(camera.position).normalize());
    const hits=[], picker={ray,near:camera.near,far:camera.far};
    for(const o of meshes)if(o.visible&&!o.material.transparent)o.raycast(picker,hits);
    const hit=hits.sort((a,b)=>a.distance-b.distance).find(h=>!cut||plane.distanceToPoint(h.point)>=0);
    if(!hit){pane.hidden=true;return}
    let obj=hit.object;
    while(obj&&!original.has(obj))obj=obj.parent;
    if(obj&&/^M5 (ASAGI|YUKARI)$/.test(obj.userData.interaction_id)){
      const down=obj.userData.interaction_id==='M5 ASAGI';
      obj=obj.parent;
      original.get(obj).on=!down;
    }
    const label=hit.object.userData.name||hit.object.parent.userData.name||hit.object.name;
    $('#info strong').textContent=obj?(obj.userData.name||obj.name):label.replaceAll('_',' ');
    let detail=hit.object.material.name;
    if(obj){
      const d=obj.userData,s=original.get(obj);
      detail=d.system||d.interaction_id;
      const axis={X:vec(1,0,0),Y:vec(0,1,0),Z:vec(0,0,1)}[d.axis];
      const value=Math.abs(d.max)>=Math.abs(d.min)?+d.max:+d.min;
      if(axis&&value&&!/needle|fan|harness|gauge/.test(d.control_type)){
        const linear=/lift|button|push|slide|linear|adjust/.test(d.control_type);
        obj.position.copy(s.p);obj.quaternion.copy(s.q);
        s.on=!s.on;
        if(s.on){
          if(linear)obj.translateOnAxis(axis,value);
          else obj.rotateOnAxis(axis,value*Math.PI/180);
        }
        if(d.control_type==='lift'||d.control_type==='door')rig();
        const travel=s.on?value:0;
        detail+='  /  '+d.axis+'  '+(linear?Math.round(travel*1000)+' mm':travel+'°');
        renderer.shadowMap.needsUpdate=orbit;
        render();
      }
    }
    $('#info span').textContent=detail;pane.hidden=false;
  }
  const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
  function aim(){
    if(orbit)camera.position.copy(target).addScaledVector(camera.getWorldDirection(new Vector3()),-distance);
    render();
  }
  function zoom(step){
    if(orbit)distance=clamp(distance*Math.exp(step*.14),.2,120);
    else camera.translateZ(.095*step);
    aim();
  }
  let pointer=null;
  canvas.onpointerdown=e=>{
    canvas.setPointerCapture(e.pointerId);
    pointer={id:e.pointerId,x:e.clientX,y:e.clientY,drag:0,pan:e.button!==0||e.shiftKey};
  };
  canvas.onpointermove=e=>{
    if(pointer?.id!==e.pointerId)return;
    const dx=e.clientX-pointer.x,dy=e.clientY-pointer.y;
    pointer.x=e.clientX;pointer.y=e.clientY;pointer.drag+=Math.hypot(dx,dy);
    if(pointer.pan){
      const scale=2*Math.tan(camera.fov*Math.PI/360)*(orbit?distance:.6)/canvas.clientHeight;
      const old=camera.position.clone();
      camera.translateX(-dx*scale);camera.translateY(dy*scale);
      target.add(camera.position).sub(old);
    }else{
      const scale=camera.fov*Math.PI/180/canvas.clientHeight;
      camera.rotation.y-=dx*scale;
      camera.rotation.x=clamp(camera.rotation.x-dy*scale*(orbit?1:-1),-1.56,1.56);
    }
    aim();
  };
  canvas.onpointerup=e=>{
    if(pointer?.id===e.pointerId&&pointer.drag<5&&!pointer.pan)inspect(e.clientX,e.clientY);
    pointer=null;
  };
  canvas.onpointercancel=()=>pointer=null;
  canvas.oncontextmenu=e=>e.preventDefault();
  canvas.onwheel=e=>{e.preventDefault();zoom(clamp(e.deltaY*(e.deltaMode ? .25 : .01),-2,2))};
  let last=0;
  function travel(now){
    if(!keys.size)return;
    const speed=(orbit?4:.9)*Math.min(.07,(now-last)/1000);
    last=now;
    const old=camera.position.clone();
    camera.translateZ((keys.has('s')-keys.has('w'))*speed);
    camera.translateX((keys.has('d')-keys.has('a'))*speed);
    camera.position.y+=(keys.has('e')-keys.has('q'))*speed;
    target.add(camera.position).sub(old);
    render();requestAnimationFrame(travel);
  }
  window.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey)return;
    const k=e.key.toLowerCase();
    if(k==='r')$('#reset').click();
    if(k==='escape')pane.hidden=true;
    if(!/^[wasdqe]$/.test(k))return;
    e.preventDefault();
    if(!keys.size){last=performance.now();requestAnimationFrame(travel)}
    keys.add(k);
  });
  window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
  window.addEventListener('blur',()=>keys.clear());
  new ResizeObserver(resize).observe(root);
  const id=location.hash.slice(1);
  choose(Object.hasOwn(views,id)?id:views.pilot?'pilot':list.value);
  $('output').hidden=true;
})().catch(error=>{
  document.querySelector('output').textContent='3B görünüm açılamadı. WebGL 2 desteğini kontrol et.';
  console.error(error);
});
"""

BINDINGS = """const engine={WebGLRenderer:Mo,Scene:Gs,PerspectiveCamera:yt,GLTFLoader:Eo,
 Vector3:D,Ray:Wn,Plane:tn,Box3:Jt,InstancedMesh:Zs,DirectionalLight:Pi,PointLight:lr,HemisphereLight:sr,
 Object3D:ot,Mesh:vt,PlaneGeometry:Ri,ShadowMaterial:er,ACESFilmicToneMapping:ur,
 PCFShadowMap:Li};"""


def build(glb, views, destination):
    template = (ROOT / "GAFTI-5-V3.html").read_text(encoding="utf-8")
    start = template.index("<script>/*The MIT License")
    end = template.index('var Ju=document.querySelector("output")', start)
    copyright_note = template[template.index('/*! Bundled license information:', end):]
    ordered = {k: views[k] for k in LABELS if k in views}
    ordered.update(views)
    settings = json.dumps([ordered, LABELS], ensure_ascii=False).replace("<", r"\u003c")
    with destination.open("w", encoding="utf-8") as out:
        out.write(SHELL)
        out.write('<script id="model" type="application/octet-stream">')
        out.write(base64.b64encode(glb.read_bytes()).decode("ascii"))
        out.write('</script>')
        out.write(template[start:end])
        out.write('(()=>{' + BINDINGS + 'const [views,labels]=' + settings + ';')
        out.write(APP)
        out.write('})();})();\n' + copyright_note)
    print(destination, destination.stat().st_size, "bytes", len(ordered), "views")


if __name__ == "__main__":
    build(ROOT / (TITLE + ".glb"),
          json.loads((ROOT / "v5_views.json").read_text(encoding="utf-8")),
          ROOT / (TITLE + ".html"))
