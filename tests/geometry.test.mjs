import test from 'node:test';
import assert from 'node:assert/strict';
import {arcHeight, calibration, project, analyzeProfile, validQuad, validateRecord} from '../src/geometry.mjs';

test('cirkelgeometrie: bekende pijlhoogte en endpoints', () => {
  assert.ok(Math.abs(arcHeight(200, 400, 22) - .909109692812) < 1e-10);
  assert.equal(arcHeight(0, 400, 22), 0);
  assert.equal(arcHeight(400, 400, 22), 0);
  assert.ok(Math.abs(arcHeight(200, 400, 22) - arcHeight(200, 400, 23) - .039528037356) < 1e-9);
  assert.equal(arcHeight(200, 400, 22, -1), -arcHeight(200, 400, 22));
  assert.throws(() => arcHeight(5, 400, 0));
});

test('perspectiefcorrectie zet vier hoekpunten en een middenpunt heen en terug', () => {
  const corners = [{x: 120, y: 80}, {x: 1550, y: 180}, {x: 1450, y: 650}, {x: 170, y: 510}];
  const cal = calibration(corners, 400, 100);
  for (const p of [{x: 0, y: 0}, {x: 400, y: 100}, {x: 200, y: 40}, {x: 37, y: -3}]) {
    const restored = project(cal.forward, project(cal.inverse, p));
    assert.ok(Math.abs(restored.x - p.x) < 1e-8);
    assert.ok(Math.abs(restored.y - p.y) < 1e-8);
  }
});

test('gekruiste, degeneratieve of te kleine kalibratiereferenties worden afgewezen', () => {
  assert.equal(validQuad([{x: 0,y: 0},{x: 200,y: 200},{x: 200,y: 0},{x: 0,y: 200}]), false);
  assert.throws(() => calibration([{x: 0,y: 0},{x: 1,y: 0},{x: 1,y: 1},{x: 0,y: 1}], 400, 50));
  assert.throws(() => calibration([{x: 0,y: 0},{x: 200,y: 0},{x: 200,y: 200},{x: 0,y: 200}], 0, 50));
});

const profile = (r = 22, length = 400) => Array.from({length: 401}, (_, i) => {const x = i / 400 * length; return {x, y: arcHeight(x, length, r)};});

test('profielschatting vindt 22 m en reageert op een ander doel', () => {
  const correct = analyzeProfile(profile(), 22);
  assert.ok(Math.abs(correct.radiusEstimate - 22) < .002);
  assert.ok(correct.maxDelta < 1e-10);
  const other = analyzeProfile(profile(), 23);
  assert.ok(other.maxDelta > .02);
  assert.equal(other.radiusEstimate, correct.radiusEstimate);
});

test('verplaatsen en roteren van een gekalibreerd profiel veranderen de ronding niet', () => {
  const angle = .31;
  const rotated = profile().map(p => ({x: p.x * Math.cos(angle) - p.y * Math.sin(angle) + 35, y: p.x * Math.sin(angle) + p.y * Math.cos(angle) - 70}));
  const r = analyzeProfile(rotated, 22);
  assert.ok(Math.abs(r.radiusEstimate - 22) < .002);
  assert.ok(r.maxDelta < 1e-10);
});

test('omgekeerde eindpuntselectie behoudt boogrichting en doelafwijking', () => {
  for (const sign of [1, -1]) {
    const points = profile(23).map(p => ({x: p.x, y: sign * p.y}));
    const normal = analyzeProfile(points, 23, sign);
    const reversed = analyzeProfile([...points].reverse(), 23, sign);
    assert.equal(reversed.bulge, normal.bulge);
    assert.ok(reversed.maxDelta < 1e-10);
    assert.deepEqual(reversed.profile, normal.profile);
  }
});

test('plaatselijke fout blijft zichtbaar naast een passende gemiddelde radius', () => {
  const p = profile().map(p => ({x: p.x, y: p.y + .1 * Math.exp(-(((p.x - 250) / 8) ** 2))}));
  const r = analyzeProfile(p, 22);
  assert.ok(r.maxDelta > .09);
});

test('vlakke en omgekeerde profielen krijgen geen normale positieve boog toebedeeld', () => {
  const flat = analyzeProfile(profile().map(p => ({x:p.x,y:0})), 22);
  assert.equal(flat.radiusEstimate, null);
  assert.ok(flat.maxDelta > .5);
  const reversed = analyzeProfile(profile().map(p => ({x:p.x,y:-p.y})), 22);
  assert.equal(reversed.bulge, -1);
  assert.ok(reversed.maxDelta > 1);
});

test('import weigert oneindige coördinaten, buitensporige datasets en onbekende bestandsvormen', () => {
  const r = {schema:'schaatsradius/1', status:'experimental', createdAt:'2026-12-27T15:00:00Z', radiusM:22, direction:1, mode:'manual', skate:'left', worldPoints:profile()};
  assert.equal(validateRecord(r), r);
  assert.throws(() => validateRecord({...r, worldPoints:[...r.worldPoints, {x:Infinity,y:0}]}));
  assert.throws(() => validateRecord({...r, worldPoints:Array(6000).fill({x:1,y:1})}));
  assert.throws(() => validateRecord({...r, radiusM:-22}));
  assert.throws(() => validateRecord({...r, createdAt:'fake'}));
  assert.throws(() => validateRecord({...r, schema:'other'}));
});
