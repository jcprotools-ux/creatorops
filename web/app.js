const $ = id => document.getElementById(id);
let report = null;
export function parseCSV(text) {
  const rows=[]; let row=[], cell="", quoted=false, closed=false;
  text=text.replace(/^\uFEFF/,"");
  for(let i=0;i<text.length;i++){
    const c=text[i];
    if(quoted){if(c==='"'){if(text[i+1]==='"'){cell+='"';i++;}else{quoted=false;closed=true;}}else cell+=c;continue;}
    if(c===','||c==='\n'||c==='\r'){row.push(cell);cell="";closed=false;if(c!==','){if(c==='\r'&&text[i+1]==='\n')i++;rows.push(row);row=[];}continue;}
    if(closed)throw Error("Unexpected text after quoted field");
    if(c==='"'){if(cell)throw Error("Invalid quote");quoted=true;}else cell+=c;
  }
  if(quoted)throw Error("Unclosed quoted field");
  if(cell||row.length||closed){row.push(cell);rows.push(row);}
  const headers=(rows.shift()||[]).map(x=>x.trim().toLowerCase());
  if(!headers.length||new Set(headers).size!==headers.length)throw Error("Invalid CSV headers");
  return {headers,rows:rows.filter(r=>r.some(x=>x!=="")).map(r=>{if(r.length!==headers.length)throw Error("Inconsistent CSV columns");return Object.fromEntries(headers.map((h,i)=>[h,r[i]]));})};
}
function num(x){if(x==null||!x.trim())return null;const n=Number(x.replaceAll(",","").replace(/%$/,""));if(!Number.isFinite(n)||n<0)throw Error("Invalid metric");return n;}
export function analyze(data,mode,target,min){
  const {headers,rows}=data;
  if(mode==="metadata"){
    if(!headers.includes("title")||!headers.includes("description"))throw Error("Title and description columns required");
    const counts=new Map();for(const r of rows){const t=r.title.trim().toLowerCase();if(t)counts.set(t,(counts.get(t)||0)+1);}
    return {videos:rows.length,findings:rows.map((r,i)=>{const issues=[];if(!r.title.trim())issues.push("Missing title");if(counts.get(r.title.trim().toLowerCase())>1)issues.push("Duplicate title");if([...r.title].length>100)issues.push("Title exceeds 100 characters");if(!r.description.trim())issues.push("Missing description");if([...r.description].length>5000)issues.push("Description exceeds 5000 characters");return {row:i+2,title:r.title,issues};}).filter(r=>r.issues.length)};
  }
  if(!Number.isFinite(target)||target<=0||target>100||!Number.isInteger(min)||min<1)throw Error("Invalid thresholds");
  const id=["video_id","video id","content"].find(h=>headers.includes(h));
  const ctr=["ctr_percent","impressions click-through rate (%)","impressions click-through rate","thumbnail click-through rate (%)","thumbnail click-through rate"].find(h=>headers.includes(h));
  const impHeader=["impressions","thumbnail impressions"].find(h=>headers.includes(h));
  if(!id||!ctr||!impHeader)throw Error("Video ID, impressions and CTR columns required");
  const watchHeader=["watch_hours","watch time (hours)"].find(h=>headers.includes(h));
  const seen=new Set(), findings=[];let impressions=0,impCount=0,views=0,viewCount=0,watch=0,watchCount=0,weighted=0,covered=0,official=null;
  for(const r of rows){const key=r[id].trim();if(key.toLowerCase()==="total"||(!key&&(r.title||r["video title"]||"").trim().toLowerCase()==="total")){if(official)throw Error("Multiple totals rows");official={views:num(r.views),impressions:num(r[impHeader]),ctr_percent:num(r[ctr]),watch_hours:num(r[watchHeader])};if(official.ctr_percent>100)throw Error("CTR exceeds 100%");continue;}if(!key||seen.has(key))throw Error("Unique video IDs required");seen.add(key);const imp=num(r[impHeader]),rate=num(r[ctr]),v=num(r.views),w=num(r[watchHeader]);if(w!==null){watch+=w;watchCount++;}if(rate!==null&&rate>100)throw Error("CTR exceeds 100%");if(v!==null){views+=v;viewCount++;}if(imp!==null){impressions+=imp;impCount++;}if(imp&&rate!==null){weighted+=imp*rate;covered+=imp;}if(imp!==null&&rate!==null&&imp>=min&&rate<target)findings.push({video_id:key,title:r.title||r["video title"]||key,impressions:imp,ctr_percent:rate,hypothetical_clicks:Math.round(imp*(target-rate))/100,sample_warning:imp<1000?"Low impression volume; CTR may be unstable.":"Compare traffic sources and video age."});}
  findings.sort((a,b)=>b.hypothetical_clicks-a.hypothetical_clicks);
  const calculated={views:viewCount?views:null,impressions:impCount?impressions:null,watch_hours:watchCount?watch:null,ctr_percent:covered?weighted/covered:null};
  const warnings=official?Object.keys(calculated).filter(k=>official[k]!=null&&calculated[k]!=null&&Math.abs(official[k]-calculated[k])>((k==="ctr_percent"||k==="watch_hours")?0.01:0)).map(k=>k+": Studio total differs from video-level calculation."):[];
  return {reported_totals:official,warnings,videos:seen.size,views:viewCount?views:null,views_coverage:viewCount,impressions:calculated.impressions,watch_hours:calculated.watch_hours,watch_hours_coverage:watchCount,impressions_coverage:impCount,weighted_ctr_percent:covered?weighted/covered:null,ctr_covered_impressions:covered,target_ctr:target,minimum_impressions:min,findings};
}
if(typeof document!=="undefined"){
$("demo").onclick=()=>{const sample=$("mode").value==="metadata"?'title,description\nExample video,Sample description\nExample video,':"video_id,title,views,impressions,ctr_percent\na,Sample forest investigation,1500,50000,3\nb,Sample haunted house,900,15000,6";render(sample);};
function render(csv){report=null;$("export").disabled=true;$("results").replaceChildren();try{report=analyze(parseCSV(csv),$("mode").value,Number($("target").value),Number($("minimum").value));const root=$("results");const fmt=v=>v==null?"Unknown":Number(v).toLocaleString(undefined,{maximumFractionDigits:2});const add=(parent,tag,value,cls)=>{const el=document.createElement(tag);el.textContent=value;if(cls)el.className=cls;parent.append(el);return el;};const grid=add(root,"div","","metrics");const metrics=[["Videos analyzed",report.videos],...("views" in report?[["Views (video rows)",report.views],["Impressions (video rows)",report.impressions],["Watch hours (video rows)",report.watch_hours],["Weighted CTR",report.weighted_ctr_percent==null?"Unknown":fmt(report.weighted_ctr_percent)+"%"]]:[["Videos with issues",report.findings.length]])];for(const [label,value] of metrics){const tile=add(grid,"div","","metric");add(tile,"small",label);add(tile,"strong",typeof value==="number"?fmt(value):value??"Unknown");}if("views" in report)add(root,"p","Views available for "+report.views_coverage+" of "+report.videos+" videos. CTR covers "+fmt(report.ctr_covered_impressions)+" impressions.");if(report.reported_totals){const o=report.reported_totals;add(root,"p","Studio totals: "+fmt(o.views)+" views · "+fmt(o.impressions)+" impressions · "+fmt(o.ctr_percent)+"% CTR · "+fmt(o.watch_hours)+" watch hours");for(const warning of report.warnings)add(root,"p",warning);}add(root,"h3","Ranked findings");if(!report.findings.length)add(root,"p","No findings at these settings.");for(const [i,item] of report.findings.entries()){const el=add(root,"article","","result");add(el,"strong",(i+1)+". "+(item.title||"(Untitled)"));if(item.issues)add(el,"p",item.issues.join(", "));else{add(el,"p",fmt(item.impressions)+" impressions · "+fmt(item.ctr_percent)+"% CTR → "+fmt(report.target_ctr)+"% target");add(el,"strong","+"+fmt(item.hypothetical_clicks)+" hypothetical clicks","opportunity");add(el,"p",item.sample_warning);}}const printable=add(root,"button","Print / save PDF");printable.className="print-control";printable.onclick=()=>window.print();$("status").textContent="Analysis complete. Estimates are not growth forecasts.";$("export").disabled=false;}catch(e){$("status").textContent=e.message;}}

$("run").onclick=async()=>{try{const file=$("file").files[0];if(!file)throw Error("Choose a CSV file");if(file.size>10000000)throw Error("File exceeds 10 MB");render(await file.text());}catch(e){report=null;$("export").disabled=true;$("results").replaceChildren();$("status").textContent=e.message;}};
$("export").onclick=()=>{if(!report)return;const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:"application/json"}));const a=document.createElement("a");a.href=url;a.download="creatorops-report.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
}
