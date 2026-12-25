"use strict";
const $ = id => document.getElementById(id);
const data = JSON.parse($("payload").textContent);
const {lines, lights, scenarios, config, models, metrics} = data;
const traits = Object.keys(models);
const N = config.draws;
const icons = {
  orbit:'<circle cx="12" cy="12" r="8"/><path d="M4 11C-5 22 25 10 22 6Q21 5 19 6"/><circle cx="18" cy="17" r="2"/>',
  bars:'<path d="M3 20h18M5 16V9h3v7M11 16V4h3v12M17 16v-5h3v5"/>',
  check:'<path d="M12 2 3 6v6q0 6 9 10 9-4 9-10V6Z M8 12l3 3 5-6"/>',
  book:'<path d="M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14"/>',
  upRight:'<path d="M5 19 19 5M6 5h13v13"/>',
  download:'<path d="M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5"/>',
  sliders:'<path d="M3 7h3m5 0h10M3 17h10m5 0h3"/><circle cx="8.5" cy="7" r="2.5"/><circle cx="15.5" cy="17" r="2.5"/>',
  reset:'<path d="M3 4v6h6M3 10a9 9 0 1 1 2 8"/>',
  down:'<path d="m6 9 6 6 6-6"/>',
  pause:'<path d="M8 5v14M16 5v14" stroke-width="4"/>',
  play:'<path d="M6 4v16l13-8Z" fill="currentColor"/>',
  info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.4"/>'
};
function icon(name) {
  return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+icons[name]+'</svg>';
}
document.querySelectorAll("[data-icon]").forEach(el => el.outerHTML = icon(el.dataset.icon));
const modelNames = {B0:"Copy 1 g", B1:"Linear interpolation", M1:"Quadratic ridge", M2:"Ridge with interactions"};
const variants = {
  primary:"Primary analysis", correlated:"Within-group correlation "+config.correlations[1],
  double_SE:"Double assumed SE", verified:"Verified SE only", weighted:"Capped inverse-variance weights",
  no_micro:"Exclude microgravity", g_minus5:"Partial gravity −5%", g_plus5:"Partial gravity +5%"
};
const planets = {Orbital:"orbital",Moon:"moon",Mars:"mars",Onboard:"onboard","Super-Earth A":"superA","Super-Earth B":"superB"};
const defaults = () => ({
  g:scenarios.Mars, line:"Ler", light:"Red", variant:"primary",
  root:models.root.selected, shoot:models.shoot.selected,
  unit:"mm", visible:new Set(traits)
});
let state = defaults(), view = "simulator";
const fmt = (x, digits=2) => x == null ? "—" : x.toFixed(digits);
const signed = (x, digits=2) => (x>0?"+":"")+fmt(x,digits);
const cap = str => str[0].toUpperCase()+str.slice(1);
const gLabel = g => g===0 ? "µg" : Number(g.toPrecision(6))+" g";
const place = () => Object.keys(scenarios).find(k => scenarios[k]===state.g) || "Custom";
const marked = (button, value) => button.setAttribute("aria-pressed",String(value));
const options = (id, items) => Object.entries(items).forEach(([key,label]) => $(id).add(new Option(label,key)));

// Decode only the active draw set. Every query reuses the same control draws.
function samplesFor(model, key) {
  if (typeof model.samples[key] === "string") {
    const bytes = Uint8Array.from(atob(model.samples[key]), c=>c.charCodeAt(0));
    const floats = new Float64Array(bytes.buffer);
    if (new Uint8Array(new Uint16Array([1]).buffer)[0] !== 1) {
      const view = new DataView(bytes.buffer);
      for (let i=0; i<floats.length; i++) floats[i] = view.getFloat64(i*8,true);
    }
    model.samples[key] = floats;
  }
  return model.samples[key];
}
function interval(draws) {
  const sorted = draws.slice().sort();
  function q(p) {
    const x = (sorted.length-1)*p, i = Math.floor(x);
    return sorted[i]+(x-i)*(sorted[i+1]-sorted[i]);
  }
  return [q(.025), q(.975)];
}
function response(trait, line) {
  const m = models[trait], method = state[trait];
  const group = lines.indexOf(line)*lights.length + lights.indexOf(state.light);
  const [design,noise] = m.settings[state.variant];
  const spec = m.designs[design];
  const points = [];
  spec.indices.forEach((i,k) => {
    if (m.groups[i]===group) points.push({i,g:spec.g[k],y:m.means[i]});
  });
  points.sort((a,b)=>a.g-b.g);
  const ref = points.find(p=>p.g===1);
  const control = ref.y;
  const first = points[0].g;
  const basis = spec[method]?.[group];
  const atKnots = basis?.map(row=>row.reduce((s,w,k)=>s+w*m.means[spec.indices[k]],0));
  // Lagrange basis at 0, 0.5 and 1 for the exact fitted ridge polynomial.
  const factors = g => [(1-g)*(1-2*g),4*g*(1-g),g*(2*g-1)];
  function neighbors(g) {
    const b = points.find(p=>p.g>=g);
    const a = points.findLast(p=>p.g<=g);
    return [a,b,a===b ? 0 : (g-a.g)/(b.g-a.g)];
  }
  function fitted(g) {
    if (g<first || g>1) return null;
    if (method==="B0") return control;
    if (method==="B1") {
      const [a,b,t] = neighbors(g);
      return a.y+(b.y-a.y)*t;
    }
    return factors(g).reduce((s,f,k)=>s+f*atKnots[k],0);
  }
  function value(g) {
    return points.find(p=>p.g===g)?.y ?? fitted(g);
  }
  const base = {trait,line,method,points,control,first,ref:m.ids[ref.i],safe:m.safe[ref.i],fitted,value};
  const g = state.g;
  if (g<first || g>1) return {...base,status:"withheld",reason:g>1
    ? "Flight data end at 1 g. Growth above 1 g is withheld."
    : "This analysis starts at "+gLabel(first)+" for "+line+" "+trait+"s."};
  const [a,b,t] = neighbors(g);
  const measured = a===b;
  const status = measured ? "measured" : method==="B0" ? "baseline" : "interpolated";
  const estimate = value(g);
  const draws = samplesFor(m,noise), sims = new Float64Array(N);
  let assumed = false;
  function include(i,w) {
    if (!w) return;
    if (Math.abs(w)>1e-12 && m.assumed[i]) assumed = true;
    for (let j=0;j<N;j++) sims[j] += w*draws[i*N+j];
  }
  if (measured) include(a.i,1);
  else if (method==="B0") include(ref.i,1);
  else if (method==="B1") {
    include(a.i,1-t);
    include(b.i,t);
  } else {
    const f = factors(g);
    spec.indices.forEach((i,k)=>include(i,f[0]*basis[0][k]+f[1]*basis[1][k]+f[2]*basis[2][k]));
  }
  const result = {...base,estimate,status,assumed,range:interval(sims),change:estimate-control,
                  inputs:measured ? m.ids[a.i] : gLabel(a.g)+" – "+gLabel(b.g)};
  if (base.safe) {
    result.retained = 100*estimate/control;
    result.ratios = sims.map((v,j)=>100*(v/draws[ref.i*N+j]));
    result.pctRange = interval(result.ratios);
  } else result.reason = "Retention withheld because the control is too close to zero.";
  return result;
}
const pct = n => n==null ? "—" : fmt(n,1)+"%";
const range = (arr,percent=false) => arr ? arr.map(v=>percent?pct(v):fmt(v)).join(" – ") : "—";
function table(head, rows) {
  return '<div class="scroll"><table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join("")+
    '</tr></thead><tbody>'+rows.map(({cells,cls=""})=>'<tr class="'+cls+'">'+cells.map(v=>'<td>'+v+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
}
function resultsTable(rows,compare=false) {
  return table([...(compare?["Line"]:[]),"Trait","Evidence","Growth (mm)","95% range","1 g (mm)","Δ (mm)","Retained","95% range"],
    rows.map(r=>({cls:r.trait,cells:[
      ...(compare?[r.line]:[]),"<b></b>"+cap(r.trait),
      cap(r.status)+(r.status==="withheld"||r.status==="measured"?"":" · "+r.method),
      fmt(r.estimate)+(r.assumed?"*":""),range(r.range),fmt(r.control),
      r.change==null?"—":signed(r.change),pct(r.retained),range(r.pctRange,true)
    ]})));
}
function limits(rows) {
  return [...new Set(rows.map(r=>r.reason).filter(Boolean)),
    rows.some(r=>r.assumed)?"* Some root standard errors were ambiguous. These ranges use an assumed SE.":"",
    "Ranges reflect "+N.toLocaleString("en-US")+" sensitivity draws. They omit model error. The selected methods covered only 8 of 36 held-out means per trait in the primary analysis."
  ].filter(Boolean).join(" ");
}
function scene(rows) {
  const destination = place();
  $("place").textContent = destination;
  $("place").classList.toggle("long",destination.length>8);
  $("strength").textContent = gLabel(state.g);
  const statuses = new Set(rows.map(r=>r.status));
  $("status").textContent = statuses.size===1 ? rows[0].status : statuses.has("withheld") ? "Partial data" : "Mixed evidence";
  $("status").classList.toggle("warn",statuses.has("withheld"));
  $("globe").className = "planet "+(planets[destination]||"custom");
  $("readouts").innerHTML = rows.map(r=>{
    const delta = r.retained==null ? "" : signed(r.retained-100,1)+"%";
    return '<div class="readout '+r.trait+'"><div class="label">'+cap(r.trait)+' growth</div>'+
      '<div class="number">'+fmt(r.estimate)+' <small>mm</small></div><div class="change">'+
      (delta?'<strong>'+delta+'</strong> vs 1 g':r.estimate==null?'Withheld':'Ratio withheld')+'</div></div>';
  }).join("");
  $("summary").innerHTML = resultsTable(rows);
  $("limits").textContent = limits(rows);
}

// Use the fitted line between observations, preserving exact measurements as points.
let selected = [], chartCoords;
function plot() {
  if (view!=="simulator") return;
  const svg = $("curve"), w=svg.clientWidth, h=svg.clientHeight;
  const percent = state.unit==="pct";
  const rows = selected.filter(r=>state.visible.has(r.trait));
  const scale = (r,v) => percent ? (r.safe?100*v/r.control:null) : v;
  const paths = rows.filter(r=>!percent||r.safe).map(r=>{
    const xs = new Set([...r.points.map(p=>p.g),...Array.from({length:101},(_,i)=>i/100).filter(g=>g>=r.first)]);
    return {r,coords:[...xs].sort((a,b)=>a-b).map(g=>[g,scale(r,r.fitted(g))])};
  });
  const values = paths.flatMap(({r,coords})=>[...coords.map(p=>p[1]),...r.points.map(p=>scale(r,p.y))]);
  const step = (percent?[25,50,100,200,500]:[.25,.5,1,2]).find(v=>v*5>=Math.max(...values));
  const count = Math.max(3, Math.ceil(Math.max(...values)/step));
  const max = step*count;
  const left=percent?43:34, right=w-13, top=36, bottom=h-23;
  const x = g=>left+g*(right-left), y = v=>bottom-v/max*(bottom-top);
  chartCoords = {left,right};
  let out="";
  for(let k=0;k<=count;k++){
    const pos=y(k*step);
    out+='<path stroke="#e0e8eb" stroke-dasharray="'+(k?"4 4":"none")+'" d="M'+left+' '+pos+'H'+right+'"/>'+
      '<text x="'+(left-9)+'" y="'+(pos+4)+'" text-anchor="end">'+(k*step)+(percent?"%":"")+'</text>';
  }
  const ticks = w<480 ? 5:10;
  for(let i=0;i<=ticks;i++) out+='<text text-anchor="middle" x="'+x(i/ticks)+'" y="'+(h-2)+'">'+(i?(i/ticks).toFixed(1):"µg")+'</text>';
  if(state.g<=1){
    const gx=x(state.g), label=gLabel(state.g), width=Math.max(56,label.length*7+16);
    const tag=Math.min(Math.max(gx,width/2),w-width/2);
    out+='<path stroke="#5a7080" stroke-dasharray="4 4" d="M'+gx+' 26V'+bottom+'"/>'+
      '<rect x="'+(tag-width/2)+'" y="1" width="'+width+'" height="24" rx="6" fill="#203944"/>'+
      '<text class="tag" text-anchor="middle" x="'+tag+'" y="17">'+label+'</text>';
  }
  for(const {r,coords} of paths){
    const c='var(--'+r.trait+')';
    const d=coords.map(([g,v])=>x(g).toFixed(2)+" "+y(v).toFixed(2)).join("L");
    out+='<defs><linearGradient id="area'+r.trait+'" x2="0" y2="1"><stop stop-color="'+c+'" stop-opacity=".12"/><stop offset="1" stop-color="'+c+'" stop-opacity=".01"/></linearGradient></defs>'+
      '<path fill="url(#area'+r.trait+')" d="M'+d+'V'+bottom+'H'+x(r.first)+'Z"/>'+
      '<path stroke="'+c+'" fill="none" stroke-width="2.7" stroke-linejoin="round" d="M'+d+'"/>';
    for(const p of r.points) out+='<circle cx="'+x(p.g)+'" cy="'+y(scale(r,p.y))+'" r="4.4" stroke="'+c+'" fill="white" stroke-width="2.2"/>';
    if(r.estimate!=null) {
      out+='<g fill="'+c+'" transform="translate('+x(state.g)+' '+y(scale(r,r.estimate))+')">'+
        '<circle r="11" opacity=".17"/><circle r="6" stroke="white" stroke-width="2"/></g>';
    }
  }
  svg.innerHTML=out;
  svg.setAttribute("aria-label",rows.map(r=>cap(r.trait)+" measurements in mm, "+r.points.map(p=>gLabel(p.g)+" "+fmt(p.y)).join(", ")).join(". "));
  $("chartNote").textContent = [...new Set(selected.map(r=>r.reason).filter(Boolean)),"Select a gravity on the chart. At measured levels the observation takes precedence over the fitted curve."].join(" ");
}
function cursor(e) {
  const x=e.clientX-$("curve").getBoundingClientRect().left;
  const {left,right}=chartCoords;
  let g=Math.min(1,Math.max(0,(x-left)/(right-left)));
  const snap = selected.flatMap(r=>r.points.map(p=>p.g)).find(v=>Math.abs(v-g)*(right-left)<5);
  return {x,g:snap??Number(g.toFixed(3))};
}
$("curve").onpointermove=e=>{
  const {x,g}=cursor(e), tip=$("tooltip");
  tip.innerHTML="<strong>"+gLabel(g)+"</strong>"+selected.filter(r=>state.visible.has(r.trait)).map(r=>{
    const v=r.value(g), unit=state.unit==="pct" ? pct(r.safe&&v!=null?v*100/r.control:null) : fmt(v)+" mm";
    return "<br>"+cap(r.trait)+" · "+(v==null?"Withheld":unit);
  }).join("");
  tip.hidden=false;
  tip.style.left=Math.max(0,x>chartCoords.right/2?x-tip.offsetWidth-12:x+12)+"px";
};
$("curve").onpointerleave=()=> $("tooltip").hidden=true;
$("curve").onclick=e=>setGravity(cursor(e).g);

function comparison(rows) {
  $("compareLabel").textContent=place()+" · "+gLabel(state.g)+" · "+state.light;
  const measured=rows.filter(r=>r.retained!=null);
  const min=Math.min(0,...measured.map(r=>r.pctRange[0]));
  const max=Math.max(100,...measured.flatMap(r=>[r.retained,r.pctRange[1]]));
  const pos=v=>100*(v-min)/(max-min);
  $("bars").innerHTML=traits.map(trait=>'<div class="barName '+trait+'">'+cap(trait)+'</div>'+
    rows.filter(r=>r.trait===trait).map(r=>{
      const [a,b] = r.pctRange||[0,0];
      return '<div class="barRow '+trait+'"><button data-line="'+r.line+'" aria-pressed="'+(r.line===state.line)+'">'+r.line+'</button>'+
        '<div class="track" style="--ref:'+pos(100)+'%">'+(r.retained==null?"":'<div style="left:'+pos(0)+'%;width:'+(pos(r.retained)-pos(0))+'%"></div>'+
        '<span style="left:'+pos(a)+'%;width:'+(pos(b)-pos(a))+'%"></span>')+'</div><strong>'+pct(r.retained)+'</strong></div>';
    }).join("")).join("");
  $("bars").querySelectorAll("button").forEach(btn=>btn.onclick=()=>{state.line=btn.dataset.line;render();});
  $("pairs").innerHTML="";
  if(["Moon","Mars"].includes(place())) {
    const pairRows=[];
    for(const trait of traits) {
      const candidates=measured.filter(r=>r.trait===trait);
      candidates.forEach((a,i)=>candidates.slice(i+1).forEach(b=>{
        const diff=a.ratios.map((v,k)=>Math.abs(v-100)-Math.abs(b.ratios[k]-100));
        const [lo,hi]=interval(diff);
        pairRows.push({cells:[cap(trait),a.line+" vs "+b.line,range([lo,hi]),hi<0?a.line:lo>0?b.line:"Unresolved"]});
      }));
    }
    $("pairs").innerHTML="<h3>Which line stays closer to 1 g growth?</h3>"+
      table(["Trait","Pair","95% difference (pp)","Closer line"],pairRows)+
      '<p class="fine">We subtract the second line’s absolute distance from 100% from the first line’s distance in each paired draw. Differences spanning zero remain unresolved.</p>';
  }
  $("allLines").innerHTML=resultsTable(rows,true);
  $("compareNote").textContent=limits(rows);
}
function validation() {
  const subset=metrics.filter(r=>r.variant===$("testVariant").value);
  const folds=[...new Set(subset.map(r=>r.held_out_g))];
  $("scores").innerHTML=traits.map(trait=>{
    const entries=Object.keys(modelNames).map(model=>{
      const rows=subset.filter(r=>r.trait===trait && r.model===model);
      const valid=rows.filter(r=>r.mae_mm!=null);
      const avg=k=>valid.reduce((s,r)=>s+r[k],0)/valid.length;
      const total=valid.reduce((s,r)=>s+r.n,0);
      const covered=valid.reduce((s,r)=>s+Math.round(r.coverage*r.n),0);
      const chosen=models[trait].selected===model;
      return {cls:chosen?"selected":"",cells:[model+(chosen?" ✓":""),...rows.map(r=>fmt(r.mae_mm,3)),
        fmt(avg("mae_mm"),3),signed(avg("bias_mm"),3),fmt(Math.max(...valid.map(r=>r.largest_mm)),3),
        fmt(avg("retention_mae_pp"),1),covered+" / "+total]};
    });
    return "<h3>"+cap(trait)+" growth</h3>"+table(["Model",...folds.map(gLabel),"MAE (mm)","Bias (mm)","Worst (mm)","MAE (pp)","Covered"],entries);
  }).join("");
  $("scores").querySelectorAll("td:nth-child(6)").forEach(cell=>cell.style.setProperty("--width",100*Number(cell.textContent)+"%"));
  $("methods").innerHTML='<h2>Model settings</h2><p class="fine">B0 copies the matched control. B1 connects neighboring observations. M1 fits a quadratic gravity curve with line and light effects. M2 adds gravity interactions with line and light. A regression must beat both baselines on average and the stronger baseline on at least three folds.</p>'+
    '<p class="fine">Release '+config.model_version+' · Ridge penalty '+config.alpha+' · Weight cap '+config.weight_cap+' × median · '+N+' draws · Root seed '+config.seed+' · Shoot seed '+(config.seed+1)+'</p>';
}

// Animated orbital paths are illustrative. No time course was measured.
const sky=$("sky"), ctx=sky.getContext("2d");
let seed=174, last=0, elapsed=0, frame;
const random=()=> (seed=seed*16807%2147483647)/2147483647;
const stars=Array.from({length:450},()=>[random(),random(),random()**3+.25,random()*6.28]);
const reduce=matchMedia("(prefers-reduced-motion: reduce)");
let paused=reduce.matches;
function paint() {
  const w=sky.clientWidth,h=sky.clientHeight;
  ctx.clearRect(0,0,w,h);
  ctx.fillStyle="#c3e7ff";
  for(const [x,y,size,phase] of stars){
    ctx.globalAlpha=.42+.28*Math.sin(phase+elapsed*.86);
    ctx.beginPath();
    ctx.arc(x*w,y*h,size,0,Math.PI*2);
    ctx.fill();
  }
  ctx.save();
  ctx.translate(w*.51,h*.51);
  ctx.rotate(-.22);
  for(let i=0;i<3;i++){
    const a=w*(.155+i*.045),b=h*(.32+i*.085);
    ctx.strokeStyle="#add8e4";
    ctx.globalAlpha=.12;
    ctx.setLineDash(i===1?[2,5]:[]);
    ctx.beginPath();
    ctx.ellipse(0,0,a,b,0,0,Math.PI*2);
    ctx.stroke();
    const t=elapsed*(.23+i*.06)+i*2.5+1;
    ctx.globalAlpha=.86;
    ctx.shadowBlur=7;
    ctx.shadowColor="#9bfadd";
    ctx.beginPath();
    ctx.arc(a*Math.cos(t),b*Math.sin(t),i===1?1.8:2.6,0,Math.PI*2);
    ctx.fill();
    ctx.shadowBlur=0;
  }
  ctx.restore();
  ctx.globalAlpha=1;
}
function animate(now) {
  if(now-last>33) {
    elapsed+=Math.min(now-last,60)/1000;
    last=now;
    paint();
  }
  frame=requestAnimationFrame(animate);
}
function motion(){
  cancelAnimationFrame(frame);
  $("motion").innerHTML=icon(paused?"play":"pause");
  $("motion").title=(paused?"Play":"Pause")+" animation";
  $("motion").setAttribute("aria-label",$("motion").title);
  if (!paused && view==="simulator" && !document.hidden) frame=requestAnimationFrame(animate);
}
$("motion").onclick=()=>{paused=!paused;motion();};
reduce.onchange=()=>{paused=reduce.matches;motion();};
document.addEventListener("visibilitychange",motion);
const resize = new ResizeObserver(()=>{
  if(view!=="simulator") return;
  const dpr=Math.min(devicePixelRatio,2);
  sky.width=sky.clientWidth*dpr;
  sky.height=sky.clientHeight*dpr;
  ctx.scale(dpr,dpr);
  paint();
  plot();
});
resize.observe(sky);
resize.observe($("curve"));

// Sweep across gravity, pausing at measured levels and destination presets.
let timer;
function stopSweep() {
  clearTimeout(timer);
  timer=null;
  $("sweep").innerHTML=icon("play")+"Play sweep";
  $("readouts").setAttribute("aria-live","polite");
}
$("sweep").onclick=()=>{
  if(timer) return stopSweep();
  const start=Math.max(...selected.map(r=>r.first));
  const stops=new Set([...Object.values(scenarios),...selected.flatMap(r=>r.points.map(p=>p.g))]);
  const steps=[...new Set([...stops,...Array.from({length:201},(_,k)=>k/200)])]
    .filter(g=>g>=start && g<=1).sort((a,b)=>a-b);
  $("sweep").innerHTML=icon("pause")+"Stop sweep";
  $("readouts").setAttribute("aria-live","off");
  function next(){
    const g=steps.shift();
    setGravity(g);
    if(!steps.length) return stopSweep();
    timer=setTimeout(next,stops.has(g)?650:40);
  }
  next();
};
function interruptSweep(event) {
  if(timer && !event.target.closest("#sweep")) stopSweep();
}
document.addEventListener("click",interruptSweep,true);
document.addEventListener("input",interruptSweep,true);
document.addEventListener("focusin",interruptSweep);

function render() {
  $("title").textContent={simulator:"Seedling growth simulator",comparison:"Plant line comparison",validation:"Model validation"}[view];
  document.querySelectorAll("[data-view]").forEach(b=>marked(b,b.dataset.view===view));
  $("experiment").hidden=view==="validation";
  for(const name of ["simulator","comparison","validation"]) $(name).hidden=view!==name;
  if(view==="validation") return validation();
  $("tooltip").hidden=true;
  $("gravity").value=state.g;
  $("slider").value=state.g;
  $("slider").style.setProperty("--fill",Math.min(100,state.g*50)+"%");
  $("slider").setAttribute("aria-valuetext",gLabel(Number($("slider").value)));
  for(const k of ["line","light","unit","trait","destination"]) {
    document.querySelectorAll("[data-"+k+"]").forEach(b=>marked(b,k==="trait"?state.visible.has(b.dataset.trait):
      b.dataset[k]===(k==="destination"?place():state[k])));
  }
  $("variant").value=state.variant;
  for(const trait of traits) $(trait+"Model").value=state[trait];
  const custom=traits.some(t=>state[t]!==models[t].selected)||state.variant!=="primary";
  $("customNote").hidden=!custom;
  $("customNote").textContent=variants[state.variant]+" · Root "+state.root+" · Shoot "+state.shoot;
  $("settingsNote").textContent="The study selected "+models.root.selected+" for roots and "+models.shoot.selected+" for shoots. Alternative fits are exploratory.";
  selected=traits.map(trait=>response(trait,state.line));
  if(view==="comparison") comparison(lines.flatMap(line=>traits.map(t=>response(t,line))));
  else {scene(selected);plot();}
}
function setGravity(g){
  $("massResult").textContent="";
  $("gravity").setCustomValidity("");
  state.g=g;
  render();
}
function setup(){
  $("destinations").innerHTML=Object.keys(scenarios).map(name=>
    '<button data-destination="'+name+'" title="'+name+' · '+gLabel(scenarios[name])+'"><span class="planet '+planets[name]+'"></span>'+name+'</button>').join("");
  document.querySelectorAll("[data-destination]").forEach(b=>b.onclick=()=>setGravity(scenarios[b.dataset.destination]));
  for(const [key,arr] of Object.entries({line:lines,light:lights})){
    $(key).innerHTML=arr.map(name=>'<button data-'+key+'="'+name+'">'+(key==="light"?'<span class="dot"></span>':"")+name+'</button>').join("");
    $(key).querySelectorAll("button").forEach(b=>b.onclick=()=>{state[key]=b.dataset[key];render();});
  }
  document.querySelectorAll("[data-unit]").forEach(b=>b.onclick=()=>{state.unit=b.dataset.unit;render();});
  document.querySelectorAll("[data-trait]").forEach(b=>b.onclick=()=>{
    const t=b.dataset.trait;
    if(!state.visible.has(t)) state.visible.add(t);
    else if(state.visible.size>1) state.visible.delete(t);
    else state.visible=new Set(traits);
    render();
  });
  document.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>{view=b.dataset.view;render();motion();});
  options("variant",variants);
  options("testVariant",Object.fromEntries(Object.entries(variants).filter(([k])=>metrics.some(r=>r.variant===k))));
  $("testVariant").onchange=validation;
  $("variant").onchange=e=>{state.variant=e.target.value;render();};
  for(const t of traits){
    options(t+"Model",Object.fromEntries(Object.entries(modelNames).map(([k,v])=>[k,k+" · "+v])));
    $(t+"Model").onchange=e=>{state[t]=e.target.value;render();};
  }
  $("slider").oninput=e=>setGravity(e.target.valueAsNumber);
  $("gravity").onchange=e=>{
    const input=e.target;
    if(!input.validity.valid){input.reportValidity();input.value=state.g;return;}
    setGravity(input.valueAsNumber);
  };
  $("gravity").onkeydown=e=>{if(e.key==="Enter") e.target.blur();};
  $("planetForm").onsubmit=e=>{
    e.preventDefault();
    const mass=$("mass").valueAsNumber, radius=$("radius").valueAsNumber;
    const g=mass/radius**2;
    if(!(g>0 && Number.isFinite(g))) {
      $("massResult").textContent="Use positive, finite mass and radius.";
      return;
    }
    setGravity(Number(g.toPrecision(14)));
    $("massResult").textContent="Applied "+gLabel(state.g);
  };
  $("reset").onclick=()=>{
    state=defaults();
    $("planetForm").reset();
    $("advanced").open=false;
    setGravity(state.g);
  };
  $("export").onclick=download;
  render();
  motion();
}
function download(){
  let rows;
  if(view==="validation") rows=metrics.filter(r=>r.variant===$("testVariant").value);
  else {
    const arms=view==="comparison"?lines:[state.line];
    rows=arms.flatMap(line=>traits.map(t=>{
      const r=response(t,line);
      return {scenario:place(),gravity_label:gLabel(state.g),target_g:state.g===0?null:state.g,
        line,light_schedule:state.light,trait:t,exposure_h:48,platform:"ISS EMCS",variant:state.variant,
        model_version:config.model_version,model:r.status==="measured"?"observation":r.method,
        evidence_status:r.status,reason:r.reason,control_id:r.ref,control_mm:r.control,estimate_mm:r.estimate,
        lower:r.range?.[0],upper:r.range?.[1],change_mm:r.change,retained_pct:r.retained,
        retained_low:r.pctRange?.[0],retained_high:r.pctRange?.[1],assumed_se:r.assumed,
        interval_type:r.range?"95% sensitivity":"none"};
    }));
  }
  const csv=[Object.keys(rows[0]),...rows.map(Object.values)].map(cells=>cells.map(c=>'"'+String(c??"").replaceAll('"','""')+'"').join(",")).join("\r\n");
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob(["\ufeff"+csv],{type:"text/csv;charset=utf-8"}));
  a.download="gravilab-"+view+".csv";
  a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
setup();
