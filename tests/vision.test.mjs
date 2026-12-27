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

import {detectEdgeCandidate, edgeGuide} from '../src/vision.mjs';
function guideFixture(kind='curve', width=1200, height=500) {
  const data=new Uint8ClampedArray(width*height*4);
  for(let x=0;x<width;x++)for(let y=0;y<height;y++) {
    const t=(x-width*.1)/(width*.8), line=height*.5+4*t*(1-t)*4 + 8*(t-.5);
    let v=30+200*Math.min(1,Math.max(0,y-line+.5));
    if(kind==='double') v= y<line-14 ? 20 : y<line+14 ? 235 : 20;
    if(kind==='occluded'&&x>width*.45&&x<width*.60) v=125;
    if(kind==='flat')v=125;
    if(kind==='weak')v=110+6*Math.min(1,Math.max(0,y-line+.5));
    if(kind==='inverted') v=255-v;
    const i=4*(y*width+x);data[i]=data[i+1]=data[i+2]=v;data[i+3]=255;
  }
  return {data,width,height};
}
test('automatische kandidaat vindt een duidelijke rand in de vaste meetstrook zonder doelradius',()=>{
  const image=guideFixture(),r=detectEdgeCandidate(image),guide=edgeGuide(image);
  assert.ok(r.coverage>.95); assert.ok(r.points.every(p=>p.y>=guide.y0&&p.y<=guide.y1));
  assert.ok(Math.abs(r.anchors[0].y-246)<2);assert.ok(Math.abs(r.anchors[2].y-254)<2);
  assert.ok(detectEdgeCandidate(guideFixture('inverted')).coverage>.95);
});
test('automatische kandidaat weigert twee randen, afdekking, egaal en laag contrast',()=>{
  for(const kind of ['double','occluded','flat','weak'])assert.throws(()=>detectEdgeCandidate(guideFixture(kind)),undefined,kind);
});
