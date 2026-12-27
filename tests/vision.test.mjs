import test from 'node:test';
import assert from 'node:assert/strict';
import {traceEdge, frameSignature, frameDifference} from '../src/vision.mjs';
import {arcHeight, analyzeProfile} from '../src/geometry.mjs';

function makeBlade({width=1600, height=180, radius=22, occlude=false, flat=false} = {}) {
  const data = new Uint8ClampedArray(width * height * 4);
  for (let x=0;x<width;x++) {
    const edge = 70 + (flat ? 0 : arcHeight((x-30)/3.8, 400, radius)*3.8);
    for (let y=0;y<height;y++) {
      const i=(y*width+x)*4;
      const value=occlude && x>600 && x<900 ? 150 : 35 + 195 * Math.min(1,Math.max(0,y-edge+.5));
      data[i]=value; data[i+1]=value; data[i+2]=value; data[i+3]=255;
    }
  }
  return {data,width,height};
}
const start={x:30,y:70}, end={x:1550,y:70}, seed={x:790,y:70+arcHeight(200,400,22)*3.8};

test('randherkenning volgt een synthetische boog met werkelijk beeldcontrast', () => {
  const r=traceEdge(makeBlade(),start,end,seed);
  assert.ok(r.coverage>.99);
  const p=r.points.map(p=>({x:(p.x-30)/3.8,y:(p.y-70)/3.8}));
  const fit=analyzeProfile(p,22);
  assert.ok(Math.abs(fit.radiusEstimate-22)<1.5);
  assert.ok(fit.maxDelta<.05);
});

test('afgedekte rand en een egaal beeld worden afgewezen', () => {
  assert.throws(()=>traceEdge(makeBlade({occlude:true}),start,end,seed),/rand is niet volledig duidelijk/);
  const image=makeBlade(); image.data.fill(100);
  assert.throws(()=>traceEdge(image,start,end,seed));
});

test('doelradius zit niet in randherkenning; vlak blijft vlak', () => {
  const r=traceEdge(makeBlade({flat:true}),start,end,seed);
  const fit=analyzeProfile(r.points.map(p=>({x:p.x/3.8,y:p.y/3.8})),22);
  assert.equal(fit.radiusEstimate,null);
});

test('afwijkende derde aanwijzing en te kleine ijzers worden geweigerd', () => {
  assert.throws(()=>traceEdge(makeBlade(),start,end,{x:40,y:70}));
  assert.throws(()=>traceEdge(makeBlade(),start,{x:80,y:70},{x:55,y:70}));
});

test('beeldsignatuur signaleert grote licht- en beeldveranderingen', () => {
  const image=makeBlade(), a=frameSignature(image);
  assert.equal(frameDifference(a,a),0);
  assert.equal(frameDifference(a,null),Infinity);
  image.data.fill(0);
  assert.ok(frameDifference(a,frameSignature(image))>12);
});
