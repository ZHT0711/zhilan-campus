import assert from 'node:assert/strict';
import {loadSculta} from 'sculta-3d';
import {spawnSync} from 'node:child_process';
import {dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {mkdirSync,writeFileSync} from 'node:fs';
import {indexSource,mapFindings,evaluateSource,buildReport,sha256,splitArguments} from './geometry-audit.mjs';
const root = dirname(dirname(fileURLToPath(import.meta.url))), checks = [];
function test(name, run) { run(); checks.push({name, passed: true}); }
const source = Buffer.from('units("m")\np0 = box(2,2,2) | move(0,0,0) | group("A, [part]")\ninst(box(2,2,2),at=[(0.5,0,0),(6,0,0)],group="B",name="i1")\n');
const index = indexSource(source.toString());
const finding = {code: 'PART_INTERSECTION', part: 'p0<->i1_0', message: 'fixture', severity: 'warn'};
test('balanced quoted delimiters', () => assert.deepEqual(splitArguments('a("x,|[]"),b(1,[2,3])'), ['a("x,|[]")','b(1,[2,3])']));
test('index counts and exact placement', () => { assert.equal(index.parts, 1); assert.equal(index.instances, 2); assert.deepEqual(mapFindings(index, [finding])[0].objects[1].placement, [0.5,0,0]); });
test('raw finding preserved and unreviewed', () => { const item = mapFindings(index, [finding])[0]; assert.deepEqual(item.finding, finding); assert.equal(item.disposition, 'unreviewed'); });
for (const [name, part] of [['unknown id','x0<->p0'],['missing declaration','p9<->p0'],['missing instance','i9_0<->p0'],['out of range','i1_2<->p0'],['self pair','p0<->p0'],['malformed pair','p0<->i1_0<->i1_1']])
  test(name, () => assert.throws(() => mapFindings(index, [{...finding, part}])));
test('duplicate reversed finding', () => assert.throws(() => mapFindings(index, [finding, {...finding, part: 'i1_0<->p0'}])));
test('missing lint fails', () => assert.throws(() => mapFindings(index, null)));
test('unsuffixed multi-instance is ambiguous', () => assert.throws(() => mapFindings(index, [{...finding,part:'p0<->i1'}])));
test('singleton instance id maps exactly', () => { const single = indexSource(source.toString().replace('[(0.5,0,0),(6,0,0)]','[(0.5,0,0)]'));
  assert.deepEqual(mapFindings(single,[{...finding,part:'p0<->i1'}])[0].objects[1].placement,[0.5,0,0]); });
for (const [name, mutate] of [
  ['duplicate source id', s => s + '\np0 = box(1,1,1) | group("C")'],
  ['missing group', s => s.replace(' | group("A, [part]")', '')],
  ['duplicate group', s => s.replace(' | group("A, [part]")', ' | group("A") | group("B")')],
  ['coordinate expression', s => s.replace('(0.5,0,0)', '(1/2,0,0)')],
  ['nonfinite coordinate', s => s.replace('(0.5,0,0)', '(1e999,0,0)')],
  ['wrong tuple length', s => s.replace('(0.5,0,0)', '(0.5,0)')],
  ['unbalanced metadata', s => s.replace('(0.5,0,0)', '(0.5,0,0]')],
  ['duplicate metadata', s => s.replace('group="B"', 'group="B",group="C"')],
  ['unsupported metadata', s => s.replace('group="B"', 'rot=(0,0,0),group="B"')],
  ['empty placement', s => s.replace('[(0.5,0,0),(6,0,0)]', '[]')],
  ['unknown instance name', s => s.replace('name="i1"', 'name="custom"')],
  ['unquoted group', s => s.replace('group="B"', 'group=B')]])
  test(name, () => assert.throws(() => indexSource(mutate(source.toString()))));
const engine = await loadSculta(), evaluated = evaluateSource(engine, source), row = {
  source: 'fixture.sculta', model: 'fixture.glb', source_sha256: sha256(source), model_sha256: sha256(evaluated.glb)};
let report;
test('real strict Sculta intersection mapped', () => { report = buildReport('Fixture', source, evaluated.glb, row, evaluated); assert.equal(report.mapped_intersections, 1); assert.equal(report.byte_exact, true); assert.equal(report.strict, true); });
test('all real raw warnings retained', () => assert.deepEqual(report.lint, evaluated.lint));
test('stale source rejected', () => assert.throws(() => buildReport('Fixture', Buffer.concat([source, Buffer.from('\n')]), evaluated.glb, row, evaluated)));
test('stale manifest rejected', () => assert.throws(() => buildReport('Fixture', source, evaluated.glb, {...row,model_sha256:'0'.repeat(64)}, evaluated)));
test('changed stored GLB rejected', () => assert.throws(() => buildReport('Fixture', source, Buffer.from('bad'), row, evaluated)));
test('incomplete contact graph retained', () => { const extra = {code:'CONTACT_CHECK_INCOMPLETE',part:'scene',message:'fixture budget',severity:'warn'};
  const r = buildReport('Fixture', source, evaluated.glb, row, {...evaluated,lint:{...evaluated.lint,findings:[...evaluated.lint.findings,extra]}});
  assert.equal(r.warnings.CONTACT_CHECK_INCOMPLETE,1); assert.deepEqual(r.lint.findings.at(-1),extra); });
for (const args of [['../Campus'],['Campus','Campus'],['--output'],['NoSuchModel']])
  test('CLI rejects ' + args.join(' '), () => { const result = spawnSync(process.execPath,[join(root,'src/audit-geometry.mjs'),...args],{cwd:root,encoding:'utf8'}); assert.notEqual(result.status,0); assert.match(result.stderr,/Unknown or duplicate model/); });
mkdirSync(join(root,'.rebuild-check/geometry-audit'),{recursive:true});
writeFileSync(join(root,'.rebuild-check/geometry-audit/tests.json'),JSON.stringify({schema:1,passed:true,checks},null,2)+'\n');
console.log(JSON.stringify({passed:true,checks:checks.length}));
