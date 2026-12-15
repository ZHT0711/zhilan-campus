import {mkdirSync} from 'node:fs';
import {dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const src=dirname(dirname(fileURLToPath(import.meta.url))),root=dirname(src);
mkdirSync(join(root,'.rebuild-check'),{recursive:true});
const output=join(root,'.rebuild-check/bootstrap.html');
const result=spawnSync(process.execPath,[join(src,'pack.cjs')],{cwd:root,stdio:'inherit',
 env:{...process.env,ZHILAN_BOOTSTRAP:'1',ZHILAN_HTML_OUTPUT:output}});
if(result.status!==0)throw Error('Bootstrap pack failed');
console.log('Prepared independent capture bootstrap');
