import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import * as THREE from 'three';
import { shadowPlan, shadowEligible, makeEnvironmentPixels } from './visual-lighting.mjs';

// Standalone, read-only assertions: node src/check-visual-lighting.mjs
const require = createRequire(import.meta.url);
const checks = [];
function test(name, run) {
  try {
    run();
    checks.push({ name, passed: true });
  } catch (error) {
    checks.push({ name, passed: false, error: error.stack ?? String(error) });
  }
}
function near(actual, expected) {
  assert.ok(Number.isFinite(actual), `Expected finite value, got ${actual}`);
  assert.ok(Math.abs(actual - expected) <= 1e-10, `${actual} != ${expected}`);
}
function checkPlan(eye, target, aspect = 1) {
  const beforeEye = [...eye], beforeTarget = [...target];
  const distance = Math.hypot(...eye.map((value, index) => value - target[index]));
  const plan = shadowPlan(eye, target, aspect);
  assert.equal(plan.enabled, distance <= 180);
  near(plan.radius, Math.min(72, Math.max(12, distance * 0.58)));
  assert.deepEqual(plan.center, target);
  assert.notStrictEqual(plan.center, target, 'center must be a target copy');
  assert.equal(plan.mapSize, 1024);
  assert.deepEqual(eye, beforeEye);
  assert.deepEqual(target, beforeTarget);
  return plan;
}
function geometryWithSize(x, y = x, z = x) {
  const geometry = new THREE.BoxGeometry(x, y, z);
  // Exact bounds avoid Float32 rounding moving threshold fixtures across a boundary.
  geometry.boundingBox = new THREE.Box3(
    new THREE.Vector3(-x / 2, -y / 2, -z / 2),
    new THREE.Vector3(x / 2, y / 2, z / 2),
  );
  return geometry;
}
function checkEligibility(geometry, material, expected) {
  const geometryState = geometry.toJSON();
  const bounds = geometry.boundingBox;
  const beforeBounds = bounds?.clone();
  const attributes = { ...geometry.attributes };
  const materialState = material.toJSON();
  const color = material.color;
  const beforeColor = color.clone();
  const opacity = material.opacity, transparent = material.transparent;
  assert.equal(shadowEligible(geometry, material), expected);
  assert.deepEqual(geometry.toJSON(), geometryState, 'geometry content changed');
  assert.strictEqual(geometry.boundingBox, bounds, 'boundingBox replaced');
  if (bounds) assert.ok(bounds.equals(beforeBounds), 'boundingBox changed');
  for (const [name, attribute] of Object.entries(attributes)) {
    assert.strictEqual(geometry.attributes[name], attribute, `${name} attribute replaced`);
  }
  assert.deepEqual(material.toJSON(), materialState, 'material changed');
  assert.strictEqual(material.color, color, 'color object replaced');
  assert.ok(material.color.equals(beforeColor), 'material color changed');
  assert.equal(material.opacity, opacity, 'opacity changed');
  assert.equal(material.transparent, transparent, 'transparent changed');
}

test('dependency is exactly three 0.180.0', () => {
  const manifest = require('../package.json');
  const lock = require('../package-lock.json');
  assert.equal(manifest.dependencies.three, '0.180.0');
  assert.equal(lock.packages['node_modules/three'].version, '0.180.0');
  assert.equal(THREE.REVISION, '180');
});
test('required named exports', () => {
  for (const fn of [shadowPlan, shadowEligible, makeEnvironmentPixels]) {
    assert.equal(typeof fn, 'function');
  }
});
for (const distance of [0, 1, 12 / 0.58, 30, 72 / 0.58, 150, 179.999999, 180, 180.000001, 181, 1000]) {
  test(`camera distance ${distance}`, () => checkPlan([distance, 0, 0], [0, 0, 0]));
}
test('distance uses all three axes and translated target', () => {
  checkPlan([13, 24, 32], [1, 8, 11], 16 / 9);
});
test('positive aspect has no effect on specified radius', () => {
  for (const aspect of [Number.MIN_VALUE, 0.5, 1, 16 / 9, 2, Number.MAX_VALUE]) {
    checkPlan([30, 40, 0], [0, 0, 0], aspect);
  }
});
test('center copy remains independent after caller changes target', () => {
  const target = [1, 2, 3];
  const plan = checkPlan([1, 2, 33], target);
  target[0] = 999;
  assert.deepEqual(plan.center, [1, 2, 3]);
  plan.center[1] = -999;
  assert.deepEqual(target, [999, 2, 3]);
});
test('frozen camera arrays are accepted without mutation', () => {
  checkPlan(Object.freeze([5, 10, 15]), Object.freeze([1, 2, 3]));
});
const invalidVectors = [
  undefined, null, [], [0], [0, 0], [0, 0, 0, 0],
  [NaN, 0, 0], [0, Infinity, 0], [0, 0, -Infinity],
  ['0', 0, 0], [0, null, 0], [0, 0, undefined],
  Array(3), { length: 3, 0: 0, 1: 0, 2: 0 },
];
invalidVectors.forEach((vector, index) => {
  test(`invalid eye ${index}`, () => assert.throws(() => shadowPlan(vector, [0, 0, 0])));
  test(`invalid target ${index}`, () => assert.throws(() => shadowPlan([0, 0, 1], vector)));
});
for (const aspect of [NaN, Infinity, -Infinity, 0, -1, null, '1', false]) {
  test(`invalid aspect ${String(aspect)}`, () => {
    assert.throws(() => shadowPlan([0, 0, 1], [0, 0, 0], aspect));
  });
}

for (const size of [0, 0.179999, 0.18, 0.180001, 1, 1000, 1000.000001]) {
  test(`geometry size boundary ${size} and no mutations`, () => {
    checkEligibility(geometryWithSize(size), new THREE.MeshStandardMaterial({ color: 0x79ac43 }),
      size >= 0.18 && size <= 1000);
  });
}
test('eligibility uses largest bounding-box axis', () => {
  for (const dimensions of [[0.01, 0.18, 0.01], [0.01, 0.01, 1], [1, 1001, 1], [1, 1, 1001]]) {
    checkEligibility(geometryWithSize(...dimensions), new THREE.MeshStandardMaterial(),
      Math.max(...dimensions) <= 1000);
  }
});
test('translated bounds preserve eligibility', () => {
  const geometry = geometryWithSize(2);
  geometry.translate(50, -30, 100);
  checkEligibility(geometry, new THREE.MeshStandardMaterial(), true);
});
for (const [transparent, opacity, expected] of [
  [false, 1, true], [true, 1, false], [true, 0.35, false],
  [false, 0.999999, false], [false, 0.35, false], [false, 0, false],
]) {
  test(`glass/material transparent=${transparent}, opacity=${opacity}`, () => {
    checkEligibility(geometryWithSize(2), new THREE.MeshPhysicalMaterial({
      color: 0x4f94c8, transparent, opacity, roughness: 0.13,
    }), expected);
  });
}
test('repeated eligibility checks preserve shared geometry and material', () => {
  const geometry = geometryWithSize(2);
  const material = new THREE.MeshStandardMaterial({ color: 0xb87955, opacity: 0.6 });
  for (let i = 0; i < 3; i++) checkEligibility(geometry, material, false);
});
test('uncached bounding-box calculation does not modify geometry', () => {
  const geometry = new THREE.BoxGeometry(2, 2, 2);
  assert.equal(geometry.boundingBox, null);
  checkEligibility(geometry, new THREE.MeshStandardMaterial({ color: 0x436a91 }), true);
});

function checkPixels(width, height, pixels) {
  assert.ok(pixels instanceof Uint8Array);
  assert.equal(pixels.length, width * height * 4);
  for (let offset = 3; offset < pixels.length; offset += 4) {
    assert.equal(pixels[offset], 255, `alpha at pixel ${(offset - 3) / 4}`);
  }
}
test('default environment is 128 x 64 RGBA', () => checkPixels(128, 64, makeEnvironmentPixels()));
test('default height with explicit width', () => checkPixels(2, 64, makeEnvironmentPixels(2)));
for (const [width, height] of [[2, 2], [2, 3], [3, 2], [7, 5], [128, 64], [2049, 2], [2, 1025]]) {
  test(`environment ${width} x ${height}`, () => {
    checkPixels(width, height, makeEnvironmentPixels(width, height));
  });
}
for (const dimension of [0, 1, -1, 1.5, 2.5, NaN, Infinity, -Infinity, null, '2', true]) {
  test(`invalid environment width ${String(dimension)}`, () => {
    assert.throws(() => makeEnvironmentPixels(dimension, 2));
  });
  test(`invalid environment height ${String(dimension)}`, () => {
    assert.throws(() => makeEnvironmentPixels(2, dimension));
  });
}

for (const dimensions of [[2097152, 2], [2, 2097152], [Number.MAX_SAFE_INTEGER, Number.MAX_SAFE_INTEGER]]) {
  test(`bounded environment allocation ${dimensions}`, () => assert.throws(() => makeEnvironmentPixels(...dimensions)));
}
const failures = checks.filter(check => !check.passed);
for (const failure of failures) console.error(`FAIL ${failure.name}\n${failure.error}`);
console.log(JSON.stringify({ passed: failures.length === 0, checks: checks.length,
  failures: failures.map(({ name }) => name), three: '0.180.0' }, null, 2));
if (failures.length) process.exitCode = 1;
