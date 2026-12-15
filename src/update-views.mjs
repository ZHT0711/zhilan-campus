// Regenerate camera mapping from the same viewer initializer and fit definitions as the packer.
import {writeFileSync} from 'node:fs';
import {dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const src=dirname(fileURLToPath(import.meta.url));
const result=spawnSync(process.execPath,[join(src,'extract-views.cjs'),join(src,'viewer.js'),join(src,'roof_fit.json'),join(src,'gate_fit.json')],{encoding:'utf8'});
if(result.status!==0)throw Error(result.stderr||result.stdout);
const views=JSON.parse(result.stdout);
writeFileSync(join(src,'views.json'),JSON.stringify({version:14,kind:'threejs-camera',views},null,2)+'\n');
console.log('Updated',views.length,'camera entries; regenerate captures after changing cameras or models');
