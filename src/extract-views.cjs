// Extract only the views initializer; never execute the viewer or its imports.
const fs=require('node:fs'),vm=require('node:vm');
const [viewer,roof,gate]=process.argv.slice(2);
const text=fs.readFileSync(viewer,'utf8');
const match=/\bconst\s+views\s*=\s*/.exec(text);
if(!match)throw Error('Missing const views initializer');
let start=match.index+match[0].length,depth=0,quote='',escape=false,end=-1;
for(let i=start;i<text.length;i++){
 const c=text[i];
 if(quote){if(escape)escape=false;else if(c==='\\')escape=true;else if(c===quote)quote='';continue;}
 if(c==='"'||c==="'"){quote=c;continue;}
 if(c==='[')depth++;else if(c===']'&&--depth===0){end=i+1;break;}
}
if(end<0)throw Error('Unclosed views');
const rows=vm.runInNewContext('('+text.slice(start,end)+')',{
 __roofcam__:JSON.parse(fs.readFileSync(roof,'utf8')).viewer,
 __gatecam__:JSON.parse(fs.readFileSync(gate,'utf8')).viewer
},{timeout:1000,contextCodeGeneration:{strings:false,wasm:false}});
if(!Array.isArray(rows)||!rows.length)throw Error('Empty views');
for(const r of rows)if(!Array.isArray(r)||r.length<6||typeof r[0]!=='string'||
 ![r[1],r[2]].every(a=>Array.isArray(a)&&a.length===3&&a.every(Number.isFinite))||
 !Number.isFinite(r[3])||typeof r[5]!=='string')throw Error('Invalid view');
process.stdout.write(JSON.stringify(rows));
