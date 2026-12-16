// Read-only Sculta audit. This indexes generated source; it never evaluates JS from it.
import {createHash} from 'node:crypto';
export const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const fail = message => { throw Error(message); };
const number = text => {
  if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(text.trim())) fail('Non-literal coordinate');
  const value = Number(text); if (!Number.isFinite(value)) fail('Non-finite coordinate'); return value;
};
// Split only outside strings and balanced (), [] and {}. Reject ambiguous syntax.
export function splitArguments(text, delimiter = ',') {
  const result = []; const stack = []; let quote = '', escape = false, start = 0;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quote) { if (escape) escape = false; else if (c === '\\') escape = true; else if (c === quote) quote = ''; continue; }
    if (c === '"' || c === "'") { quote = c; continue; }
    if ('([{'.includes(c)) stack.push(c);
    else if (')]}'.includes(c)) { if (stack.pop() !== '([{'.charAt(')]}'.indexOf(c))) fail('Unbalanced declaration'); }
    else if (c === delimiter && !stack.length) { result.push(text.slice(start, i).trim()); start = i + 1; }
  }
  if (quote || stack.length) fail('Unbalanced declaration');
  result.push(text.slice(start).trim()); return result;
}
function literalString(text) {
  if (!/^"(?:[^"\\]|\\.)*"$/.test(text)) fail('Non-literal group or name');
  const value = JSON.parse(text); if (!value) fail('Empty group or name'); return value;
}
function triple(text) {
  if (!text.startsWith('(') || !text.endsWith(')')) fail('Expected coordinate tuple');
  const values = splitArguments(text.slice(1, -1));
  if (values.length !== 3) fail('Expected three coordinates'); return values.map(number);
}
export function indexSource(source) {
  const declarations = new Map(); let parts = 0, instances = 0;
  for (const [offset, raw] of source.trim().split(/\r?\n/).entries()) {
    const line = raw.trim(); let item;
    if (/^p\d+\s*=/.test(line)) {
      const match = line.match(/^(p\d+)\s*=\s*(.*)$/);
      const ops = splitArguments(match[2], '|');
      const groups = ops.filter(op => /^group\(/.test(op));
      if (groups.length !== 1 || !groups[0].endsWith(')')) fail('Expected one part group');
      const moves = ops.filter(op => /^move\(/.test(op));
      item = {declaration: match[1], kind: 'part', group: literalString(groups[0].slice(6, -1)),
        source_line: offset + 1, placements: null,
        // This is the explicit final translation, not a calculated centroid or bbox.
        explicit_move: moves.length === 1 ? triple(moves[0].slice(4)) : null};
      parts++;
    } else if (line.startsWith('inst(')) {
      if (!line.endsWith(')')) fail('Incomplete instance declaration');
      const [geometry, ...args] = splitArguments(line.slice(5, -1));
      if (!geometry) fail('Missing instance geometry');
      const values = new Map();
      for (const arg of args) {
        const m = arg.match(/^([a-z_]+)\s*=\s*(.*)$/);
        if (!m || values.has(m[1]) || !['at', 'group', 'name'].includes(m[1])) fail('Unsupported instance metadata');
        values.set(m[1], m[2]);
      }
      if (values.size !== 3) fail('Incomplete instance metadata');
      const at = values.get('at');
      if (!at.startsWith('[') || !at.endsWith(']')) fail('Expected instance placement list');
      const placements = splitArguments(at.slice(1, -1)).map(triple);
      item = {declaration: literalString(values.get('name')), kind: 'instance',
        group: literalString(values.get('group')), source_line: offset + 1, placements};
      if (!/^i\d+$/.test(item.declaration)) fail('Unsupported instance name');
      instances += placements.length;
    } else if (/^(?:p\d+\b|inst\b)/.test(line)) fail('Unsupported generated declaration');
    if (item) {
      if (declarations.has(item.declaration)) fail('Duplicate declaration: ' + item.declaration);
      declarations.set(item.declaration, item);
    }
  }
  return {declarations, parts, instances};
}
function resolveObject(index, id) {
  const m = id.match(/^(p\d+)$|^(i\d+)(?:_(\d+))?$/);
  if (!m) fail('Unknown object id: ' + id);
  const declaration = index.declarations.get(m[1] || m[2]);
  if (!declaration) fail('Unresolved object id: ' + id);
  if (m[1] && declaration.kind !== 'part') fail('Object kind mismatch');
  const result = {id, declaration: declaration.declaration, group: declaration.group, source_line: declaration.source_line};
  if (m[2]) {
    // Sculta names a singleton instance iN, but a multi-placement instance iN_k.
    if (m[3] === undefined && declaration.placements.length !== 1) fail('Ambiguous instance id');
    const offset = m[3] === undefined ? 0 : Number(m[3]);
    if (!Number.isSafeInteger(offset) || offset >= declaration.placements.length) fail('Instance index outside declaration');
    result.instance_index = offset; result.placement = declaration.placements[offset];
  } else result.explicit_move = declaration.explicit_move;
  return result;
}
export function mapFindings(index, findings) {
  if (!Array.isArray(findings)) fail('Missing lint findings');
  const mapped = [], pairs = new Set();
  for (const [finding_index, finding] of findings.entries()) {
    if (!finding || typeof finding.code !== 'string') fail('Malformed lint finding');
    if (finding.code !== 'PART_INTERSECTION') continue;
    if (typeof finding.part !== 'string') fail('Missing intersection pair');
    const ids = finding.part.split('<->');
    if (ids.length !== 2 || ids[0] === ids[1]) fail('Invalid intersection pair');
    const key = [...ids].sort().join('<->');
    if (pairs.has(key)) fail('Duplicate intersection pair'); pairs.add(key);
    mapped.push({finding_index, finding: {...finding}, objects: ids.map(id => resolveObject(index, id)),
      disposition: 'unreviewed'});
  }
  return mapped;
}
export function evaluateSource(engine, sourceBytes) {
  const source = sourceBytes.toString('utf8'), index = indexSource(source), session = engine.createSession();
  try {
    const lines = source.trim().split(/\r?\n/), health = new Set(); let last;
    for (let i = 0; i < lines.length; i += 2450) {
      last = session.eval(lines.slice(i, i + 2450).join('\n'), {dialect: 'pipe', strict: true});
      if (!last.ok) fail('Strict Sculta evaluation failed');
      for (const m of last.text.matchAll(/^- ([^:\n]+):[^\n]+WT=ok NM=0 B=0 /gm)) health.add(m[1]);
    }
    const header = last?.text.match(/parts=(\d+)(?: insts=(\d+))?/);
    if (!header || health.size !== Number(header[1]) || index.parts !== Number(header[1]) || index.instances !== Number(header[2] || 0)) fail('Incomplete source or topology coverage');
    const glb = session.exportSceneBytes('glb'), lint = session.lint({includeRawBox: false});
    return {index, glb, lint, parts: index.parts, instances: index.instances};
  } finally { session.free(); }
}
export function buildReport(name, sourceBytes, storedGlb, row, evaluated) {
  const sourceHash = sha256(sourceBytes), glbHash = sha256(evaluated.glb);
  if (sourceHash !== row.source_sha256 || glbHash !== row.model_sha256 || sha256(storedGlb) !== glbHash) fail('Stale source, manifest or GLB');
  const intersections = mapFindings(evaluated.index, evaluated.lint.findings), counts = {}, groups = new Map();
  for (const finding of evaluated.lint.findings) counts[finding.code] = (counts[finding.code] || 0) + 1;
  for (const item of intersections) {
    const pair = item.objects.map(o => o.group).sort(), key = JSON.stringify(pair);
    if (!groups.has(key)) groups.set(key, {groups: pair, count: 0}); groups.get(key).count++;
  }
  if (intersections.length !== (counts.PART_INTERSECTION || 0)) fail('Intersection coverage mismatch');
  return {schema: 1, name, engine_version: '0.4.6', source: row.source, model: row.model,
    source_sha256: sourceHash, model_sha256: glbHash, strict: true, WT: 'ok', NM: 0, B: 0,
    byte_exact: true, parts: evaluated.parts, instances: evaluated.instances,
    warnings: counts, mapped_intersections: intersections.length,
    group_pairs: [...groups.values()].sort((a, b) => b.count - a.count || JSON.stringify(a.groups).localeCompare(JSON.stringify(b.groups), 'en')),
    intersections, lint: evaluated.lint,
    limits: ['All mapped intersections remain unreviewed; mapping is not clearance certification.',
      'CONTACT_CHECK_INCOMPLETE and all other original lint findings remain in this report.',
      'Placements and explicit_move are source transforms, not surveyed positions or object centroids.']};
}
