// Liste toutes les phrases parlées par ¡Brum brum! (ES/FR) -> JSON
const fs=require('fs');const html=fs.readFileSync(process.argv[2],'utf8');
const cap=s=>s.charAt(0).toUpperCase()+s.slice(1);
const a=html.indexOf('/* ---------- data ---------- */'),b=html.indexOf('const T=()');
const code="const cap=s=>s.charAt(0).toUpperCase()+s.slice(1);"+html.slice(a,b)+";return {COLORS,VEH,SHAPES,NUM,S,MIX}";
const {COLORS,VEH,SHAPES,NUM,S,MIX}=new Function(code)();
const out={};
for(const l of ['es','fr']){const t=S[l],set=new Set();const add=x=>set.add(x.trim());
 add(t.welcome);t.praise.forEach(add);add(t.again);
 COLORS.forEach(c=>{add(t.color(c[l]));add(t.colorOk(c[l]))});
 add(t.count);for(let n=1;n<=10;n++){add(t.countOk(n));add(NUM[l][n]);add(t.park(n))}
 VEH.forEach(v=>{add(t.where(v[l]));add(t.itis(v[l]));add(t.shadow(v[l]));add(v[l]);add(t.makes(v[l],v.ono[l]))});
 ['big','small','bigOk','smallOk','light','green','red','wait','lightOk','wash','washOk','mem','memOk','race','raceOk','fuel','fuelOk','sounds',
  'total','next','look','missing','order','orderOk','maze','mazeOk','mix'].forEach(k=>add(t[k]));
 SHAPES.forEach(s=>{add(t.shape(s[l]));add(cap(s[l])+'.')});
 MIX.forEach(m=>add(t.mixOk(m[l])));
 out[l]=[...set];}
fs.writeFileSync(process.argv[3],JSON.stringify(out));console.log(out.es.length,out.fr.length);
