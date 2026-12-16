import {loadSculta} from 'sculta-3d';
import {readFileSync,writeFileSync,mkdirSync,lstatSync,existsSync,renameSync,unlinkSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join,resolve,relative,isAbsolute} from 'node:path';
import {randomUUID} from 'node:crypto';
import {sha256,evaluateSource,buildReport} from './geometry-audit.mjs';
const root = dirname(dirname(fileURLToPath(import.meta.url)));
function safePath(path) {
  if (typeof path !== 'string' || isAbsolute(path) || path.split(/[\\/]/).some(p => !p || p === '.' || p === '..')) throw Error('Unsafe audit path');
  const target = resolve(root, path), rel = relative(root, target);
  if (rel.startsWith('..') || isAbsolute(rel)) throw Error('Audit path escaped root');
  let current = root;
  for (const segment of rel.split(/[\\/]/)) { current = join(current, segment); if (existsSync(current) && lstatSync(current).isSymbolicLink()) throw Error('Linked audit path'); }
  return target;
}
function read(path) { const target = safePath(path); if (!lstatSync(target).isFile()) throw Error('Audit input is not a file'); return readFileSync(target); }
const manifestBytes = read('src/model-map.json'), rows = JSON.parse(manifestBytes).models;
const dependencies = JSON.parse(read('package.json')).dependencies;
if (dependencies['sculta-3d'] !== '0.4.6' || JSON.parse(read('node_modules/sculta-3d/package.json')).version !== dependencies['sculta-3d']) throw Error('Sculta version mismatch');
const requested = process.argv.slice(2); if (!requested.length) requested.push('Campus');
if (new Set(requested).size !== requested.length || requested.some(name => !/^[A-Za-z][A-Za-z0-9]*$/.test(name) || rows.filter(r => r.source === 'src/' + name + '.sculta').length !== 1)) throw Error('Unknown or duplicate model');
const engine = await loadSculta(), results = [], protectedInputs = [['src/model-map.json', manifestBytes], ['package.json', read('package.json')]];
for (const name of requested) {
  const row = rows.find(r => r.source === 'src/' + name + '.sculta'), source = read(row.source), model = read(row.model);
  if (sha256(source) !== row.source_sha256 || sha256(model) !== row.model_sha256) throw Error('Stale audit inputs: ' + name);
  const result = buildReport(name, source, model, row, evaluateSource(engine, source));
  protectedInputs.push([row.source, source], [row.model, model]); results.push(result);
}
// Optimistic concurrency guard: no reports are written if any audited input changed.
for (const [path, bytes] of protectedInputs) if (!read(path).equals(bytes)) throw Error('Audit inputs changed concurrently');
mkdirSync(safePath('.rebuild-check/geometry-audit'), {recursive: true});
for (const result of results) {
  const target = safePath('.rebuild-check/geometry-audit/' + result.name + '.json'), temporary = safePath('.rebuild-check/geometry-audit/' + randomUUID() + '.tmp');
  try { writeFileSync(temporary, JSON.stringify(result, null, 2) + '\n', {flag: 'wx'}); safePath('.rebuild-check/geometry-audit/' + result.name + '.json'); renameSync(temporary, target); }
  finally { if (existsSync(temporary)) unlinkSync(temporary); }
  console.log(JSON.stringify({name: result.name, strict: result.strict, byte_exact: result.byte_exact,
    mapped_intersections: result.mapped_intersections, warnings: result.warnings}));
}
