/* Build the editable slides and notes. Run directly from the repository root. */
const fs = require('fs'), path = require('path'), os = require('os');
const { execFileSync } = require('child_process');
let PptxGenJS;
try { PptxGenJS = require('pptxgenjs'); } catch {
  PptxGenJS = require(path.join(os.homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/pptxgenjs'));
}
const edition = path.dirname(__dirname), assets = path.join(edition,'assets');
const data = JSON.parse(fs.readFileSync(path.join(assets,'figure-data.json'),'utf8'));
const figuresOnly = process.argv[2] === '--figures-only';
const ppt = new PptxGenJS();
ppt.defineLayout({name:'Figure',width:12.1,height:5.1}); ppt.layout = figuresOnly ? 'Figure' : 'LAYOUT_WIDE';
ppt.author='Jay Chiang and Daniel Chou'; ppt.subject='ECE 509 final presentation';
ppt.title='When Does Per-Host Credit Scheduling Help at a CXL-Inspired Switch Port?';
ppt.theme = {headFontFace:'Arial',bodyFontFace:'Arial',lang:'en-US'};
const C={ink:'20262D',muted:'515D66',line:'CCD5D8',wash:'F1F5F4',orange:'D55E00',rust:'983F00',soft:'FFF1DF',grey:'68767D',fai:'4D4D4D',blue:'0072B2',white:'FFFFFF'};
const policyColors=[C.grey,C.fai,C.blue,C.orange];
const rect=ppt.ShapeType.rect, oval=ppt.ShapeType.ellipse;
function shape(s,t,x,y,w,h,fill,edge=fill,extra={}){s.addShape(t,{x,y,w,h,line:{color:edge,width:.7},fill:{color:fill},...extra});}
function txt(s,t,x,y,w,h,size=22,opt={}){s.addText(String(t),{x,y,w,h,fontFace:'Arial',fontSize:size,color:C.ink,bold:false,margin:0,breakLine:false,align:'left',valign:'mid',paraSpaceAfter:0,paraSpaceBefore:0,wrap:true,...opt});}
function line(s,x,y,x2,y2,color=C.line,width=1,arrow=false){s.addShape(ppt.ShapeType.line,{x:Math.min(x,x2),y:Math.min(y,y2),w:Math.abs(x2-x),h:Math.abs(y2-y),flipH:x2<x,flipV:y2<y,line:{color,width,...(arrow?{endArrowType:'triangle'}:{})}});}
function note(s,who,words){s.addNotes(`${who}\n${words}`);}
function page(title,kicker,number){const s=ppt.addSlide();s.background={color:C.white};txt(s,kicker.toUpperCase(),.62,.28,11,.32,16,{bold:true,color:C.muted,charSpacing:1});txt(s,number,11.5,.25,1.2,.35,17,{align:'right',bold:true,color:C.muted});txt(s,title,.6,.81,12.1,1.03,34,{bold:true, valign:'mid'});return s;}
function foot(s,text){line(s,.62,6.83,12.7,6.83);txt(s,text,.62,6.93,12.02,.34,16,{color:C.muted});}
function fig(s,id,step,ox,oy){
  const T=(v,x,y,w,h,z,o)=>txt(s,v,x+ox,y+oy,w,h,z,o), S=(ty,x,y,w,h,f,e,o)=>shape(s,ty,x+ox,y+oy,w,h,f,e,o), L=(x,y,x2,y2,c,w,a)=>line(s,x+ox,y+oy,x2+ox,y2+oy,c,w,a);
  const centered={align:'center'},bold={bold:true};
  function person(x,y,color){S(oval,x+.065,y,.14,.14,color);S(ppt.ShapeType.roundRect,x+.015,y+.18,.24,.25,color);}
  if(id==='port-analogy'){
    T('At the cashier',0,.12,5.75,.5,27,bold);
    const rows=['Busy','Busy','Busy','Light'];
    for(let i=0;i<4;i++){
      const y=.92+i*.75, color=i===3?C.orange:C.grey;T(rows[i],0,y,.78,.4,17,{bold:true,color:i===3?C.rust:C.muted});
      for(let j=0;j<(i===3?8:5);j++)person(.85+j*.34,y,color);
      L(.82,y+.48,3.63,y+.48,C.line,1.25);L(3.68,y+.22,4.13,y+.22,C.line,1.2);
    }
    L(4.13,1.14,4.13,3.39,C.grey,1.4);L(4.13,2.22,4.45,2.22,C.grey,1.6,true);
    S(rect,4.52,1.61,1.26,1.22,C.wash);T('Cashier',4.55,1.91,1.2,.57,19,{...centered,...bold});
    T('… 16 lines in total',.83,4.12,4.86,.4,19,{color:C.muted});
    if(step===2){L(6.03,.12,6.03,4.62,C.line,1);T('At the switch port',6.37,.12,5.67,.5,27,bold);
      for(let i=0;i<4;i++){const y=.98+i*.75,f=i===3?C.orange:C.grey;T(i===3?'Light':'Busy',6.37,y,.68,.4,16,{color:i===3?C.rust:C.muted,bold:true});for(let j=0;j<4;j++)S(rect,7.16+.27*j,y+.04,.22,.3,f);L(8.29,y+.19,8.7,y+.19,C.line,1.2);}
      L(8.7,1.17,8.7,3.42,C.grey,1.4);L(8.7,2.22,9.0,2.22,C.grey,1.6,true);S(rect,9.03,1.61,1.24,1.22,C.wash);T('Arbiter',9.05,1.91,1.2,.57,19,{...centered,...bold});L(10.31,2.22,10.71,2.22,C.grey,1.6,true);S(rect,10.75,1.61,1.31,1.22,C.soft);T('Memory',10.77,1.91,1.27,.57,19,{...centered,...bold});T('One queue per host',6.38,4.12,5.56,.4,19,{color:C.muted});}
  } else if(id==='time-scales'){
    T('CXL-CCL used a shared memory pool for communication between GPUs on different servers.',.02,.04,12.02,.77,21,{bold:true});
    const rows=[['Page placement','TPP','Choose where a memory page lives.'],['Host pacing','MemChannel','Schedule applications in a host window.'],['Port arbitration','Our switch','Pick one waiting request each ready cycle.']];
    rows.forEach(([decision,name,action],i)=>{const y=1.0+i*1.22; if(i===2)S(rect,0,y,12.08,1.18,C.soft);else L(0,y+1.18,12.07,y+1.18);T(decision,.26,y+.16,3.43,.76,25,{bold:true,color:i===2?C.rust:C.ink});T(name,3.75,y+.16,2.54,.76,20,{bold:true,color:C.muted});T(action,6.26,y+.14,5.58,.78,21);});
  } else if(id==='grant-timeline'){
    function row(y,which){const blocks=data.grants[which],rounds=data.rounds[which];T(which?'Credits · two to one':'Round-robin',0,y,3.1,.42,22,{bold:true,color:which?C.rust:C.muted});
      const groupX=[.02,4.12,8.22], cw=.60, gap=.055;
      for(let g=0;g<3;g++){const xx=groupX[g];T(g===2?`Round ${rounds} · finish`:`Round ${g+1}`,xx,y+.50,3.6,.34,17,{color:C.muted});blocks.forEach((b,j)=>{const px=xx+j*(cw+gap),orange=b==='X';S(rect,px,y+.96,cw,.56,orange?C.orange:'DBE2E3');T(b,px,y+.96,cw,.56,18,{bold:true,align:'center',color:orange?C.white:C.ink});});if(g===1)T('…',7.53,y+.93,.52,.6,24,{color:C.muted,align:'center'});}
    }
    row(.05,0);if(step>1)row(1.96,1);if(step>2){L(0,3.78,12.1,3.78);T('Same eight requests',0,3.94,4.5,.65,23,bold);T('8 rounds  →  4 rounds',5.05,3.87,7.03,.78,32,{bold:true,color:C.rust,align:'right'});}
  } else if(id==='burst-fct'){
    T('Mean burst time (cycles) · all other light servers active',.1,0,8.8,.38,18,{color:C.muted});
    const ser=[{name:'Busy servers',values:data.hosts},{name:'Round-robin',values:data.rr}];if(step>1)ser.push({name:'CGRR',values:data.cgrr});
    s.addChart(ppt.ChartType.scatter,ser,{x:ox+.05,y:oy+.48,w:8.4,h:3.86,showLegend:false,catAxisMinVal:0,catAxisMaxVal:8,catAxisMajorUnit:1,valAxisMinVal:0,valAxisMaxVal:80,valAxisMajorUnit:20,catAxisLabelFontFace:'Arial',valAxisLabelFontFace:'Arial',catAxisLabelFontSize:17,valAxisLabelFontSize:17,catAxisLabelColor:C.muted,valAxisLabelColor:C.muted,chartColors:[C.grey,C.orange],lineDataSymbol:'circle',lineDataSymbolSize:8,lineSize:3.5,catGridLine:{style:'none'},valGridLine:{color:'DFE4E4',size:.7},catAxisLineColor:C.line,valAxisLineColor:C.line,showTitle:false,showBorder:false,showCatName:false,showValue:false});
    T('Busy servers',2.25,4.38,4.4,.37,19,{align:'center',color:C.muted});
    T('Round-robin',8.93,.32,3.0,.45,22,{bold:true,color:C.muted});T(data.rr[3].toFixed(2),8.89,.77,3.16,.86,47,{bold:true,color:C.grey});
    if(step>1){T('CGRR',8.93,2.1,3.0,.4,22,{bold:true,color:C.rust});T(data.cgrr[3].toFixed(2),8.89,2.51,3.16,.86,47,{bold:true,color:C.rust});T(data.burstCut+' lower',8.94,3.52,3.14,.47,22,{bold:true,color:C.rust});}
  } else if(id==='hardware-cost'){
    const columns=[['Area','How much silicon','area','kAU',500,data.areaRise+' vs. RR-1'],['Power','Energy per second','power','mW',16,data.powerRise+' vs. RR-1'],['Slowest path','Limits clock speed','path','ns',30,data.pathCut+' vs. CGOF']];
    columns.forEach(([title,subtitle,k,unit,max,callout],j)=>{const x=j*4.08;T(title,x,.03,3.83,.51,25,bold);T(subtitle,x,.62,3.92,.37,17,{color:C.muted});T(unit,x,1.12,3.9,.34,16,{color:C.muted});
      const vals=data[k].map((v,i)=>i===3&&step===1?null:v);
      s.addChart(ppt.ChartType.bar,[{name:title,labels:data.policies,values:vals}],{x:ox+x-.03,y:oy+1.47,w:3.97,h:2.40,barDir:'col',barGrouping:'clustered',chartColors:policyColors,showLegend:false,showValue:true,dataLabelPosition:'outEnd',dataLabelFormatCode:k==='area'?'0':'0.00',dataLabelColor:C.ink,dataLabelFontBold:true,dataLabelFontFace:'Arial',dataLabelFontSize:17,catAxisLabelPos:'none',valAxisLabelPos:'none',catAxisLineShow:true,catAxisLineColor:C.grey,valAxisLineShow:false,catGridLine:{style:'none'},valGridLine:{style:'none'},valAxisMinVal:0,valAxisMaxVal:max,showCatName:false,showTitle:false,showCatName:false,showCatAxisTitle:false,showValAxisTitle:false,gapSizePct:48,layout:{x:.006,y:.09,w:.98,h:.88}});
      data.policies.forEach((p,i)=>{if(i<3||step>1)T(p,x+i*.969,3.87,.96,.32,16,{align:'center',bold:true,color:i===3?C.rust:C.muted});});
      if(step===2)T(callout,x,4.45,3.92,.44,22,{bold:true,color:C.rust});
    });
  }
}
function reportImage(s,name,x,y,w,h){const file=path.join(assets,'report',name+'.png'), bytes=fs.readFileSync(file), ratio=bytes.readUInt32BE(16)/bytes.readUInt32BE(20);let ww=Math.min(w,h*ratio),hh=ww/ratio;s.addImage({path:file,x:x+(w-ww)/2,y:y+(h-hh)/2,w:ww,h:hh,altText:'Submitted project report excerpt: '+name});}
function metric(s,x,y,val,label,color=C.rust){txt(s,val,x,y,3.92,.92,43,{bold:true,color});txt(s,label,x,y+.99,3.95,.80,21,{valign:'top'});}
function cardLine(s,x,y,w,headline,body,color){line(s,x,y,x+w,y,color,2.2);txt(s,headline,x,y+.22,w,.53,24,{bold:true,color});txt(s,body,x,y+1.02,w,1.23,28,{bold:true,valign:'top'});}
const frames=[['port-analogy',2],['time-scales',1],['grant-timeline',3],['burst-fct',2],['hardware-cost',2]];
const counts=[1,2,1,1,3,2,2,2,1,1,1];
const sections=['Opening','The shared port','Why the queue matters','Two starting points','The grant rule','The hardware choice','Burst completion','Hardware cost','Policy choice','Takeaway','Project record'];
const sourceFoot=['','Submitted report · §1 and Figure 1(a), pp. 1, 3','CXL-CCL §2.2, Figure 1  ·  TPP  ·  MemChannel §4.3  ·  Submitted report §§3–4, p. 2','Our switch · 16 hosts · §§3–5, p. 2 and Table 2, p. 5','Aligned example · three busy servers and one light server · Figure 1(c), p. 3','One light server · eight requests · always-ready port · §6.4, p. 3','16 hosts · 20 seeds · other light servers active · Figure 2(a) and Table 3, p. 5','Whole 16-host switch with queues · pre-layout estimates · Table 2, p. 5','16 hosts · Figure 3, Figure 4 and Table 4, pp. 5–6','Scope and limitations · §§9–10, p. 6','Submitted report · AI Use Acknowledgment, p. 6 · Development and presentation records'];
function cover(title){const s=ppt.addSlide();s.background={color:C.white};txt(s,'ECE 509 / CS 598 HPN',.69,.54,10,.38,18,{color:C.muted,bold:true,charSpacing:1});txt(s,'01',11.9,.5,.7,.39,17,{color:C.muted,align:'right',bold:true});
  txt(s,title,.63,1.36,8.17,3.38,42,{bold:true,valign:'mid'});
  txt(s,'Jay Chiang   ·   Daniel Chou',.70,5.33,8.28,.55,24,{bold:true});txt(s,'High-speed and Programmable Networks\nDecember 9, 2026',.70,6.04,8.8,.83,19,{color:C.muted});
  for(let i=0;i<4;i++){const yy=2.08+i*.61,f=i===3?C.orange:C.grey;for(let j=0;j<(i===3?2:3);j++)shape(s,rect,9.12+.40*j,yy,.31,.28,f);line(s,10.34,yy+.14,10.82,yy+.14,C.line,1.2);}line(s,10.82,2.22,10.82,4.05,C.grey,1.4);line(s,10.82,3.1,12.20,3.1,C.grey,2,true);shape(s,rect,11.16,2.96,.31,.28,C.orange);shape(s,rect,11.56,2.96,.31,.28,C.orange);return s;
}
function mainSlide(n,step,title){if(n===1)return cover(title); const s=page(title,sections[n-1],String(n).padStart(2,'0'));foot(s,n===7&&step===2?'Isolated control · slope reduction: 53.3% predicted, 53.2% observed (95% CI 52.8–53.6%) · §8.3, p. 5':sourceFoot[n-1]);
  const id={2:'port-analogy',3:'time-scales',5:'grant-timeline',7:'burst-fct',8:'hardware-cost'}[n];if(id){fig(s,id,step,.62,1.87);return s;}
  if(n===4){cardLine(s,.66,2.31,5.67,'Round-robin · RR-1','One request per visit',C.grey);cardLine(s,7.00,2.31,5.66,'Our FAI-inspired baseline · FAI-10','Ten requests per class turn',C.fai);txt(s,'17.94 → 72.56 cycles',.66,4.49,5.95,.72,31,{bold:true});txt(s,'One → eight busy servers',.66,5.28,5.85,.6,20,{color:C.muted});txt(s,'38% more area',7,4.49,5.65,.72,31,{bold:true});txt(s,'Oldest first within each class',7,5.28,5.65,.6,20,{color:C.muted});}
  if(n===6){txt(s,'Same credits. Which eligible line goes next?',.7,2.04,11.8,.5,23,{color:C.muted});cardLine(s,.7,2.99,5.56,'CGOF · oldest first','Compare arrival times',C.blue);if(step===2){cardLine(s,6.86,2.99,5.73,'CGRR · round-robin','Follow a rotating pointer',C.rust);shape(s,rect,.7,5.34,11.9,.93,C.soft);txt(s,'Approximate burst time',.93,5.52,4.32,.53,21,{bold:true});txt(s,'8(H + 1)   →   4(H + 2) cycles',5.20,5.44,7.10,.68,27,{bold:true,color:C.rust,align:'right'});}}
  if(n===9){const rows=[['Several busy servers, delay targets','CGRR','2.0× busy load at capacity'],['One busy server, fast returns','Round-robin','CGRR trails by 7.7%¹'],['Rare, isolated bursts','FAI-10','A long turn clears a burst']];rows.forEach(([traffic,policy,result],i)=>{const y=2.05+i*1.14;if(!i)shape(s,rect,.63,y,12.05,.98,C.soft);else line(s,.66,y+1,12.66,y+1);txt(s,traffic,.88,y+.10,4.72,.75,22,{bold:true});txt(s,policy,5.65,y+.10,2.18,.75,22,{bold:true,color:i?C.ink:C.rust});txt(s,result,7.96,y+.1,4.42,.75,20);});txt(s,'¹ Weighted speedup, one busy server and 40 compute cycles.',.76,5.74,11.7,.51,18,{color:C.muted});}
  if(n===10){txt(s,'One extra turn for the light line',.67,2.08,12.0,.89,40,{bold:true,color:C.rust});txt(s,'when several busy lines keep the cashier occupied.',.68,3.05,11.90,1.2,32,{bold:true,valign:'top'});line(s,.7,4.85,12.66,4.85);txt(s,'At 16 hosts, classes were preset. Hardware estimates are before layout.',.71,5.13,11.75,.85,23,{color:C.muted});}
  if(n===11){const rr=[['Hardware','Claude Code + RTL Agent Team built and verified the hardware. Codex coordinated and reviewed it.'],['Report','AI assisted with verification scripts, experiment organization and report edits.'],['Presentation','Grok helped with the outline. Codex / GPT-6.2 Astra built this edition. Coordinating Codex checked sources and deliverables.']];rr.forEach(([a,b],i)=>{const y=1.97+i*1.15;line(s,.66,y,12.61,y);txt(s,a,.69,y+.12,2.34,.78,21,{bold:true,color:C.rust});txt(s,b,3.03,y+.1,9.46,.88,20);});txt(s,'The team owns the results and final review.',.69,5.71,11.94,.68,24,{bold:true});}return s;
}
function closing(){const s=page('Extra turns help when several busy servers compete','Questions','');txt(s,'At 16 hosts',.7,2.10,12,.45,22,{color:C.muted});metric(s,.72,3.09,'46.9%','less burst time\nvs. round-robin');metric(s,4.85,3.09,'+6.24%','area vs. round-robin');metric(s,8.96,3.09,'−48%','slowest path vs. the\noldest-first credit design');foot(s,'Eight busy servers in the burst test · 16-host hardware comparison · Tables 2–3, p. 5');note(s,'Speaker B','[Silent closing slide. Stop clicking. Leave this slide visible for questions. Open a backup only when a question calls for it.]');}
const backups=[
 ['Why give a light server two turns?','equation-2-detail','B requests per burst, w turns per light server, H busy servers.','Larger w lengthens each busy server’s wait. Ratios above 2:1 were not built.','§6.4 · Equation (2), p. 3'],
 ['FAI-10 finishes sooner. Why use CGRR?','table-3','At eight busy servers, FAI-10 averages 15.01 cycles but leaves longer busy gaps.','High-load sweep: 50–70% of seeds pass both targets with FAI-10. Its path is 23.84 ns.','Tables 2–3 and §8.4, p. 5'],
 ['Would the classifier learn the preset classes?','class-thresholds','CGRR light servers received 2.30–5.63% each, below the 6.25% demotion threshold.','In every closed-loop setting, light shares exceeded the 1.875% promotion threshold. Preset classes do not establish convergence.','§9, limitation 1, p. 6 · class thresholds in Eq. (1), p. 3'],
 ['Why does CGRR lose with one busy server?','figure-4-one-busy','At 40 compute cycles, new light servers wake with unspent credits and delay the next refill.','Earlier bursts stay interleaved. CGRR trails round-robin by 7.7% in weighted speedup.','§8.5 and Figure 4, p. 6 · detail of the first closed-loop setting'],
 ['Is 40 MHz too slow? Was the switch laid out?','table-2','All designs used the same relaxed 25 ns target. Compare the reported path delays.','Timing and activity-based power are pre-layout estimates.','§7, p. 4 · Table 2, p. 5 · §9, limitation 3, p. 6'],
 ['Where did the latency targets hold?','figure-3-request','Request delay ≤ 40 cycles.\nBurst completion ≤ 48 cycles.\nBoth at the 99th percentile.','Four busy servers: 2.0× RR-1’s load on seed means, 2.7× with at least 18 of 20 seeds passing.','§8.4 and Figure 3(a), p. 5 · model capacity 0.806 busy requests/cycle'],
 ['Isn’t this weighted round-robin?','fair-queueing','Yes. Each completed, equal-cost request spends a turn. The classifier supplies the weight.','The comparison measures grant behavior and whole-switch hardware cost under the same traffic.','§4, p. 2 and §§6.2–6.3, p. 3 · fair-queueing discussion'],
];
function appendBackups(){const divider=page('Backup','Questions','');txt(divider,'Evidence for discussion',.65,2.77,12.1,1.15,44,{bold:true,color:C.rust});txt(divider,'Turn budgets  /  Classifier  /  Application traffic  /  Hardware cost',.69,4.35,12,.81,24,{color:C.muted});note(divider,'Speaker B','[Navigation only. Select the question from the Q&A sheet.]');
  backups.forEach(([q,image,a,b,src],i)=>{const s=page(q,'Backup · project evidence','B'+(i+1));foot(s,src);if(i===0||i===2){reportImage(s,image,1.09,2.00,11.13,1.90);line(s,.70,4.23,12.57,4.23);txt(s,a,.71,4.49,11.92,.58,23,{bold:true});txt(s,b,.71,5.27,11.92,.95,22);}
    else if(i===3){reportImage(s,image,.75,1.83,5.63,4.67);txt(s,'−7.7%',6.64,1.98,5.82,.94,43,{bold:true,color:C.rust});txt(s,'CGRR weighted speedup vs. round-robin',6.67,3.02,5.78,.85,22,{bold:true});txt(s,a,6.67,4.12,5.69,1.62,22);}
    else if(i===5){reportImage(s,image,.60,1.86,7.80,4.75);txt(s,a,8.58,1.98,4.1,2.18,22,{bold:true,valign:'top'});txt(s,b,8.58,4.29,4.06,2.06,21,{valign:'top'});}
    else{reportImage(s,image,.66,1.84,7.35,4.70);txt(s,a,8.27,2.02,4.32,2.05,22,{bold:true,valign:'top'});txt(s,b,8.27,4.31,4.32,1.95,20,{valign:'top'});}
    note(s,'Speaker B',`${a}\n${b}\n[Source: ${src}. See qa-notes.md for the spoken answer.]`);
  });}
async function run(){
  if(figuresOnly){for(const [id,num] of frames)for(let k=1;k<=num;k++){let s=ppt.addSlide();s.background={color:C.white};fig(s,id,k,0,0);}await ppt.writeFile({fileName:process.argv[3]});return;}
  const text=fs.readFileSync(path.join(edition,'script.md'),'utf8').split('\n<!-- Timing generated')[0];
  const parts=[...text.matchAll(/^## (\d+) \| ([\d:]+) \| ([^\r\n]+)\r?\n([\s\S]*?)(?=^## |$(?![\s\S]))/gm)];
  if(parts.length!==11)throw Error('Expected eleven script sections');
  const countWords = t=>(t.match(/[\p{L}\p{N}]+(?:[’'-][\p{L}\p{N}]+)*/gu)||[]).length;
  const timing=[], optional=[], canonical=[text.split(/^## /m)[0].trimEnd()];let all=0;
  for(const [,num,budget,title,body] of parts){const n=Number(num),raw=body.replace(/^\*Spoken words:.*\r?\n?/gm,'').trim(),paragraphs=raw.split(/\r?\n\[CLICK\]\r?\n/);if(paragraphs.length!==counts[n-1])throw Error('Wrong build count '+num);
    const spoken=raw.split(/\r?\n/).filter(t=>!t.startsWith('[')).join(' '),words=countWords(spoken);all+=words;timing.push({n,budget,words});canonical.push(`## ${n} | ${budget} | ${title}\n\n*Spoken words: ${words}.*\n\n${raw}`);for(const m of raw.matchAll(/^\[Optional\]\r?\n([^\r\n]+)/gm))optional.push({n,s:m[1],seconds:countWords(m[1])*60/130});
    for(const [idx,bodyText] of paragraphs.entries()){const s=mainSlide(n,idx+1,title);note(s,n<=6?'Speaker A':'Speaker B',bodyText.trim());}
  }
  if(all>880)throw Error('Script exceeds 880 words');
  const display=s=>`${Math.floor(Math.round(s)/60)}:${String(Math.round(s)%60).padStart(2,'0')}`;
  const script=canonical.join('\n\n');
  let tail='\n\n<!-- Timing generated -->\n## Timing at 130 words per minute\n\n| Slide | Planned time including pauses | Words | Speech only |\n|---|---:|---:|---:|\n';for(const r of timing)tail+=`| ${r.n} | ${r.budget} | ${r.words} | ${display(r.words*60/130)} |\n`;
  tail+=`| **Total** | **6:55** | **${all}** | **${display(all*60/130)}** |\n\nThe ${Math.round(415-all*60/130)} seconds between the speech estimate and the planned finish cover clicks, pointing, pronunciation, and the handoff. The silent closing frame stays up for questions.\n\n## Running late\n\nDrop these marked optional sentences in this order.\n\n`;
  optional.forEach(o=>{tail+=`- Slide ${o.n} — “${o.s}” Saves about ${o.seconds.toFixed(1)} seconds.\n`;});fs.writeFileSync(path.join(edition,'script.md'),script+tail);
  closing();appendBackups();const output=path.join(__dirname,'ECE509_Final_Presentation.pptx');await ppt.writeFile({fileName:output});
  execFileSync(process.env.PYTHON||'python',[path.join(assets,'make_figures.py'),'--export'],{stdio:'inherit'});console.log(`26 physical slides, 11 main sections, ${all} words, ${display(all*60/130)} speech.`);
}
run().catch(e=>{console.error(e);process.exitCode=1;});
