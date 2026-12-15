// Walkthrough of design.glb / existing.glb. The GLBs carry flat colors only, one material per part
// color, so each color is mapped to a look below and textured procedurally (box-mapped, no UVs in the
// export). Model frame after the glTF export: metres, Y up, window wall at Z = 0, room toward +Z.

import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";

const IN = 0.0254;
const EYE = 64 * IN;
const RADIUS = 0.22;
const STEP_UP = 0.3;       // highest riser the walker climbs; the bench (18") is not one
const STEP_DOWN = 0.5;     // more than this and it's a drop (open air to the family room): blocked
const SPEED = 1.4, RUN = 3.0;
const START = { pos: [60, -200], look: [130, 0, 70] };   // standing in the parlor, inches (model X, Y)

// ---------- procedural textures ----------

function rng(seed) {
  return () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
}

function canvasTex(size, draw, { srgb = true, repeat = true } = {}) {
  const c = document.createElement("canvas");
  c.width = c.height = size;
  draw(c.getContext("2d"), size);
  const t = new THREE.CanvasTexture(c);
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}

const rgb = (c, k = 1) => `rgb(${c.map((v) => Math.max(0, Math.min(255, v * 255 * k))).join(",")})`;

function speckle(ctx, s, n, r, colors, rand) {
  for (let i = 0; i < n; i++) {
    ctx.fillStyle = colors[Math.floor(rand() * colors.length)];
    ctx.globalAlpha = 0.25 + rand() * 0.6;
    ctx.beginPath();
    ctx.arc(rand() * s, rand() * s, r * (0.3 + rand()), 0, 7);
    ctx.fill();
  }
  ctx.globalAlpha = 1;
}

// Oak planks: 5" boards, random lengths. One tile = 10 boards across.
function planks(base) {
  const rand = rng(7);
  return canvasTex(1024, (ctx, s) => {
    const n = 10, w = s / n;
    for (let i = 0; i < n; i++) {
      let y = -rand() * s;
      while (y < s) {
        const len = s * (0.35 + rand() * 0.5);
        const k = 0.9 + rand() * 0.16;
        ctx.fillStyle = rgb(base, k);
        ctx.fillRect(i * w, y, w, len);
        for (let g = 0; g < 14; g++) {           // grain
          ctx.strokeStyle = rgb(base, k * (0.75 + rand() * 0.2));
          ctx.globalAlpha = 0.25;
          ctx.lineWidth = 0.6 + rand() * 1.4;
          const x0 = i * w + rand() * w, a = rand() * 4, f = 0.01 + rand() * 0.02;
          ctx.beginPath();
          for (let t = 0; t <= len; t += 8) ctx.lineTo(x0 + a * Math.sin(t * f), y + t);
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
        ctx.fillStyle = "rgba(0,0,0,0.35)";
        ctx.fillRect(i * w, y, w, 2);           // butt joint
        y += len;
      }
      ctx.fillStyle = "rgba(0,0,0,0.5)";
      ctx.fillRect(i * w, 0, 1.5, s);           // seam
    }
  });
}

function grain(base, { lines = 120, alpha = 0.12, seed = 3 } = {}) {
  const rand = rng(seed);
  return canvasTex(512, (ctx, s) => {
    ctx.fillStyle = rgb(base);
    ctx.fillRect(0, 0, s, s);
    for (let i = 0; i < lines; i++) {
      ctx.strokeStyle = rgb(base, rand() < 0.5 ? 0.8 : 1.15);
      ctx.globalAlpha = alpha * rand();
      ctx.lineWidth = 0.5 + rand() * 2;
      const x0 = rand() * s, a = 1 + rand() * 3, f = 0.005 + rand() * 0.02;
      ctx.beginPath();
      for (let t = 0; t <= s; t += 8) ctx.lineTo(x0 + a * Math.sin(t * f + i), t);
      ctx.stroke();
    }
  });
}

function stone(base) {
  const rand = rng(11);
  return canvasTex(1024, (ctx, s) => {
    ctx.fillStyle = rgb(base);
    ctx.fillRect(0, 0, s, s);
    speckle(ctx, s, 9000, 1.6, [rgb(base, 0.6), rgb(base, 1.6), rgb(base, 2.2), rgb(base, 0.8)], rand);
    for (let v = 0; v < 5; v++) {               // soft veins
      ctx.strokeStyle = rgb(base, 1.9);
      ctx.globalAlpha = 0.12;
      ctx.lineWidth = 2 + rand() * 6;
      let x = rand() * s, y = 0;
      ctx.beginPath();
      ctx.moveTo(x, y);
      while (y < s) { x += (rand() - 0.5) * 60; y += 20 + rand() * 30; ctx.lineTo(x, y); }
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
  });
}

function paint(base) {
  const rand = rng(5);
  return canvasTex(256, (ctx, s) => {
    ctx.fillStyle = rgb(base);
    ctx.fillRect(0, 0, s, s);
    speckle(ctx, s, 3000, 1.2, [rgb(base, 0.97), rgb(base, 1.03)], rand);
  });
}

function brushed(base) {
  const rand = rng(13);
  return canvasTex(512, (ctx, s) => {
    ctx.fillStyle = rgb(base);
    ctx.fillRect(0, 0, s, s);
    for (let i = 0; i < 1500; i++) {
      ctx.fillStyle = rgb(base, 0.85 + rand() * 0.3);
      ctx.globalAlpha = 0.25;
      ctx.fillRect(rand() * s, rand() * s, 40 + rand() * 200, 1);
    }
    ctx.globalAlpha = 1;
  });
}

// Quartz after Rachel's sample: near-white, sparse grey flecks, a few bright ones for the sparkle.
function quartz(base) {
  const rand = rng(17);
  return canvasTex(1024, (ctx, s) => {
    ctx.fillStyle = rgb(base);
    ctx.fillRect(0, 0, s, s);
    speckle(ctx, s, 1400, 1.4, [rgb(base, 0.72), rgb(base, 0.8), rgb(base, 0.88)], rand);
    speckle(ctx, s, 250, 2.6, [rgb(base, 0.7)], rand);
    speckle(ctx, s, 600, 0.9, ["#fff"], rand);
  });
}

// ---------- real textures (CC0: ambientCG WoodFloor051 + Metal009, Poly Haven oak_veneer_01 + beige_wall_001) ----------

const IMG = {};
async function preload(names) {
  await Promise.all(names.map(async (n) => {
    const img = new Image();
    await new Promise((ok, fail) => {
      img.onload = ok;
      img.onerror = () => fail(new Error(`tex/${n}.jpg`));
      img.src = `tex/${n}.jpg`;
    });
    IMG[n] = img;
  }));
}

function imgTex(name, srgb) {
  const t = new THREE.Texture(IMG[name]);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return t;
}

// color + normal + roughness of a downloaded set
function pbr(name, { color = true, normal = 1 } = {}) {
  return (m) => {
    if (color) m.map = imgTex(`${name}_color`, true);
    m.normalMap = imgTex(`${name}_normal`, false);
    m.normalScale.set(normal, normal);
    m.roughnessMap = imgTex(`${name}_rough`, false);
  };
}

// ---------- shaker doors ----------

// Cabinet boxes carry no door layout, so each box face is cut into doors here: as many ~18" doors as
// fit its length, and a layout by the box's height and elevation. Dimensions in inches.   [assumed]
const DOOR_W = 18, PPI = 16;
const LAYOUTS = {
  base: (h) => h < 24 ? [{ kick: [0, 4] }, { door: [4, h], pull: "mid" }]     // a single drawer
    : [{ kick: [0, 4] }, { door: [4, h - 6.5], pull: "top" }, { door: [h - 6.5, h], pull: "mid" }],
  upper: (h) => [{ door: [0, h], pull: "bottom" }],
  tall: (h) => [{ kick: [0, 4] }, { door: [4, 48], pull: "top" }, { door: [48, h], pull: "bottom" }],
  closet: (h) => [{ door: [0, h], pull: "knob" }],      // one coat-closet door, its box's full width
};

function layoutOf(box, look) {
  const h = (box.max.y - box.min.y) / IN, z0 = box.min.y / IN;
  const r = (v) => Math.round(v * 4) / 4;
  if (look.layout) return { kind: look.layout, h: r(h), w: r(Math.max(box.max.x - box.min.x, box.max.z - box.min.z) / IN) };
  return { kind: z0 > 20 ? "upper" : h > 60 ? "tall" : "base", h: r(h) };
}

// The texture is a pair of doors, the second mirrored, so neighbouring doors' pulls meet at the
// stiles between them. An odd door out at the end of a run keeps the left one's pull. A layout
// with its own width (the closet) is one door that wide.
function shaker({ kind, h, w }, wood) {
  const D = (w ?? DOOR_W) * PPI, W = 2 * D, H = Math.round(h * PPI);
  const mk = () => { const c = document.createElement("canvas"); c.width = W; c.height = H; return c; };
  const color = mk(), bump = mk(), mr = mk();          // mr: roughness in G, metalness in B
  const cx = color.getContext("2d"), bx = bump.getContext("2d"), mx = mr.getContext("2d");
  const Y = (z) => H - z * PPI;
  if (wood) {
    const img = IMG.oak_veneer_01_color, k = W / img.width;
    for (let y = 0; y < H; y += img.height * k) cx.drawImage(img, 0, y, W, img.height * k);
  } else { cx.fillStyle = "#f6f5f1"; cx.fillRect(0, 0, W, H); }
  bx.fillStyle = "#ccc"; bx.fillRect(0, 0, W, H);
  mx.fillStyle = wood ? "rgb(0,150,0)" : "rgb(0,110,0)"; mx.fillRect(0, 0, W, H);
  const gap = 0.125 * PPI;
  for (const part of LAYOUTS[kind](h)) {
    if (part.kick) {
      const [z0, z1] = part.kick;
      cx.fillStyle = "#1c1814"; cx.fillRect(0, Y(z1), W, (z1 - z0) * PPI);
      bx.fillStyle = "#000"; bx.fillRect(0, Y(z1), W, (z1 - z0) * PPI);
      continue;
    }
    const [z0, z1] = part.door, top = Y(z1), ht = (z1 - z0) * PPI;
    const rail = Math.min(2.5, (z1 - z0) / 4) * PPI;
    for (const ox of [0, D]) {
      // reveal around the door
      cx.fillStyle = "rgba(0,0,0,0.55)"; cx.fillRect(ox, top, D, gap); cx.fillRect(ox, top, gap, ht);
      bx.fillStyle = "#000"; bx.fillRect(ox, top, D, gap); bx.fillRect(ox, top, gap, ht);
      // recessed center panel: shadow under the top rail and inside the left stile, light on the others
      const px = ox + gap + rail, py = top + gap + rail, pw = D - 2 * rail - gap, ph = ht - gap - 2 * rail;
      bx.fillStyle = "#888"; bx.fillRect(px, py, pw, ph);
      cx.fillStyle = "rgba(0,0,0,0.10)"; cx.fillRect(px, py, pw, ph);
      cx.fillStyle = "rgba(0,0,0,0.30)"; cx.fillRect(px, py, pw, 3); cx.fillRect(px, py, 3, ph);
      cx.fillStyle = "rgba(255,255,255,0.35)"; cx.fillRect(px, py + ph - 2, pw, 2); cx.fillRect(px + pw - 2, py, 2, ph);
      // rounded brushed-nickel pull: horizontal on a drawer, vertical at the door's free edge
      const len = 5 * PPI, thick = 0.5 * PPI;
      let r;
      if (part.pull === "knob") {                       // round, 36" up, near the free edge
        const k = 2.25 * PPI, x = ox === 0 ? D - 2.75 * PPI - k / 2 : D + 2.75 * PPI - k / 2;
        r = [x, Y(36) - k / 2, k, k];
      } else if (part.pull === "mid") r = [ox + D / 2 - len / 2, top + ht / 2 - thick / 2, len, thick];
      else {
        const x = ox === 0 ? D - rail / 2 - thick / 2 : D + gap + rail / 2 - thick / 2;
        r = part.pull === "top" ? [x, top + rail + gap, thick, len] : [x, top + ht - rail - len, thick, len];
      }
      const grad = cx.createLinearGradient(r[0], r[1], r[0] + r[2], r[1] + r[3]);
      grad.addColorStop(0, "#d9dadb"); grad.addColorStop(0.5, "#a7a9ab"); grad.addColorStop(1, "#cfd0d2");
      for (const [ctx, style] of [[cx, grad], [bx, "#fff"], [mx, "rgb(0,90,255)"]]) {
        ctx.fillStyle = style;
        ctx.beginPath(); ctx.roundRect(...r, Math.min(r[2], r[3]) / 2); ctx.fill();
      }
    }
  }
  const t = (c, srgb) => {
    const x = new THREE.CanvasTexture(c);
    x.wrapS = THREE.RepeatWrapping; x.anisotropy = 8;
    if (srgb) x.colorSpace = THREE.SRGBColorSpace;
    return x;
  };
  return new THREE.MeshStandardMaterial({ map: t(color, true), bumpMap: t(bump), bumpScale: 1.5,
    roughnessMap: t(mr), metalnessMap: t(mr), roughness: 1, metalness: 1, side: THREE.DoubleSide });
}

// ---------- the color → look table ----------

// Keyed by the part colors in existing.py / design.py. tile = metres per texture repeat.
const PAINT = [0.93, 0.92, 0.88], CEIL = [0.96, 0.96, 0.94];
const CREAM = [0.95, 0.9, 0.74];       // "creamy, light yellow"; no paint chip named yet   [approximate]
const metal009 = pbr("Metal009", { normal: 0.4 });
// The scan's roughness map is blotchy and reads as dark slate at this scale: flatten it.
const steel = (m) => { metal009(m); m.roughnessMap = null; m.roughness = 0.38; m.metalness = 0.75; m.color.setScalar(1.3); };
const LOOKS = {
  // design finishes (Rachel's doc)
  "0.96,0.91,0.72": { name: "walls", color: CREAM, apply: pbr("beige_wall_001", { color: false, normal: 0.5 }), tile: 1.5, rough: 0.9 },
  "0.66,0.50,0.34": { name: "wood cabinets", door: "wood", plain: "0.66,0.50,0.36" },
  "0.97,0.97,0.97": { name: "white cabinets", door: "white", plain: "white panel" },
  "white panel": { name: "white cabinet sides", tex: paint, color: [0.965, 0.96, 0.945], tile: 0.6, rough: 0.45 },
  "0.97,0.97,0.96": { name: "closet", door: "white", plain: "white panel", layout: "closet", hingeOpen: true },   // hinged on the dining side, knob by the niche (Brent)
  "0.96,0.96,0.95": { name: "white trim", tex: paint, color: [0.965, 0.96, 0.945], tile: 0.6, rough: 0.45 },
  "0.66,0.50,0.36": { name: "wood cabinet sides", apply: pbr("oak_veneer_01"), tile: 0.6, rough: 0.55 },
  "0.93,0.93,0.91": { name: "quartz", tex: quartz, tile: 0.9, rough: 0.18 },
  "0.11,0.09,0.08": { name: "toe kick", color: [0.11, 0.094, 0.078], rough: 0.8 },   // the doors' #1c1814
  // shared
  "0.62,0.48,0.32": { name: "oak floor", floor: true, apply: pbr("WoodFloor051"), tint: [1.05, 0.95, 0.82], tile: 27 * IN, rough: 0.35 },
  "0.80,0.80,0.85": { name: "fridge", apply: steel, tile: 0.6 },
  "0.78,0.78,0.82": { name: "dishwasher", apply: steel, tile: 0.6 },
  "0.75,0.76,0.78": { name: "hood", apply: steel, tile: 0.6 },
  "0.10,0.10,0.12": { name: "cooktop / oven glass", rough: 0.08, metal: 0.3 },
  "0.55,0.55,0.57": { name: "cooktop rings", rough: 0.3 },
  "0.55,0.75,0.95": { name: "glass", glass: true },
  "0.95,0.55,0.35": { name: "walls 1-3 / island end walls", tex: paint, color: PAINT, tile: 0.6, rough: 0.9, design: CREAM },
  "0.75,0.72,0.65": { name: "soffit", tex: paint, color: PAINT, tile: 0.6, rough: 0.9 },
  "0.95,0.95,0.92": { name: "vault", tex: paint, color: CEIL, tile: 0.6, rough: 0.95, ceiling: true },
  "0.90,0.88,0.80": { name: "dropped ceiling", tex: paint, color: CEIL, tile: 0.6, rough: 0.95, ceiling: true },
  "0.55,0.42,0.30": { name: "stairs", tex: (c) => grain(c, { lines: 200, alpha: 0.4 }), tile: 0.5, rough: 0.5 },
  "0.55,0.45,0.35": { name: "bench", tex: (c) => grain(c, { lines: 200, alpha: 0.4 }), tile: 0.5, rough: 0.5 },
  // existing conditions only
  "0.85,0.85,0.82": { name: "existing walls", tex: paint, color: PAINT, tile: 0.6, rough: 0.9 },
  "0.35,0.35,0.38": { name: "existing counter", tex: stone, tile: 0.8, rough: 0.25 },
  "0.42,0.42,0.45": { name: "existing cabinets", tex: grain, tile: 0.6, rough: 0.6 },
};

const materials = new Map();
function lookFor(src, model, box) {
  const c = typeof src === "string" ? null : src.color;
  const key = c ? [c.r, c.g, c.b].map((v) => v.toFixed(2)).join(",") : src;
  let look = LOOKS[key] ?? { name: `unmapped ${key}`, rough: 0.8 };
  if (model === "design" && look.design) look = { ...look, color: look.design };
  const layout = look.door ? layoutOf(box, look) : null;
  const id = `${key}|${model === "design" && look.design ? "d" : ""}|${layout ? layout.kind + layout.h + "x" + (layout.w ?? "") : ""}`;
  if (materials.has(id)) return materials.get(id);
  let m;
  if (look.glass) {
    m = new THREE.MeshPhysicalMaterial({ color: 0xdfeefa, transparent: true, opacity: 0.12, roughness: 0.02,
      metalness: 0, side: THREE.DoubleSide, depthWrite: false });
  } else if (look.door) {
    m = shaker(layout, look.door === "wood");
  } else {
    const base = look.color ?? [c?.r ?? 1, c?.g ?? 1, c?.b ?? 1];
    m = new THREE.MeshStandardMaterial({ roughness: look.rough ?? 0.8, metalness: look.metal ?? 0,
      side: THREE.DoubleSide });
    if (look.tex) m.map = look.tex(base);
    else if (look.apply) {
      look.apply(m);
      if (look.color) m.color.setRGB(...look.color, THREE.SRGBColorSpace);
      if (look.tint) m.color.setRGB(...look.tint);
    } else m.color.setRGB(...base, THREE.SRGBColorSpace);
  }
  m.userData = { ...look, layout };
  materials.set(id, m);
  return m;
}

// Box mapping: each vertex takes the two world axes its face lies in. Faces are flat, so a shared
// normal per face keeps the texture continuous across it. Cabinet faces instead map a pair of doors
// per unit of u, fitted to the box's length, and the box's full height onto v.
function boxUV(mesh, look) {
  const g = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry.clone();
  g.applyMatrix4(mesh.matrixWorld);
  if (!g.attributes.normal) g.computeVertexNormals();   // the export's own normals point outward
  g.computeBoundingSphere();         // the loader's bounds are pre-bake: raycasts would miss
  uvFor(g, look);
  mesh.geometry = g;
  mesh.position.set(0, 0, 0);
  mesh.quaternion.identity();
  mesh.scale.set(1, 1, 1);
}

function uvFor(g, look) {
  g.computeBoundingBox();
  const bb = g.boundingBox, tile = look.tile ?? 1;
  const doors = (lo, hi) => Math.max(1, Math.round((hi - lo) / (DOOR_W * IN))) / 2 / (hi - lo);
  const p = g.attributes.position, n = g.attributes.normal;
  const uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)), az = Math.abs(n.getZ(i));
    let u, v;
    if (ay >= ax && ay >= az) { u = p.getX(i) / 0.6; v = p.getZ(i) / 0.6; if (!look.door) { u = p.getX(i) / tile; v = p.getZ(i) / tile; } }
    else if (look.door) {
      v = (p.getY(i) - bb.min.y) / (bb.max.y - bb.min.y);
      u = ax >= az ? (p.getZ(i) - bb.min.z) * doors(bb.min.z, bb.max.z) : (p.getX(i) - bb.min.x) * doors(bb.min.x, bb.max.x);
    }
    else if (ax >= az) { u = p.getZ(i) / tile; v = p.getY(i) / tile; }
    else { u = p.getX(i) / tile; v = p.getY(i) / tile; }
    uv[2 * i] = u;
    uv[2 * i + 1] = v;
  }
  g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
}

// Doors go on a cabinet's front only. The export gives one mesh per face, grouped per solid. A box's depth axis is the plan extent nearest a stock cabinet
// depth; along that axis the back is the side with more of its height against something (a wall,
// the island panel). Appliance faces cover only part of a front, so they don't make it a back.
const DEPTHS = [12, 24, 25.5].map((d) => d * IN);
function frontOf(b, others) {
  const miss = (e) => Math.min(...DEPTHS.map((d) => Math.abs(e - d)));
  const axis = miss(b.max.x - b.min.x) <= miss(b.max.z - b.min.z) ? "x" : "z";
  const plus = covered(b, axis, 1, others), minus = covered(b, axis, -1, others);
  frontOf.log?.push({ box: [b.min.x, b.max.x, b.min.z, b.max.z, b.min.y, b.max.y].map((v) => Math.round(v / IN)), axis, plus, minus });
  return plus === minus ? null : { axis, sign: plus < minus ? 1 : -1 };
}

// How much of a box's side, out of 5 heights x 3 spots across it, has something within an inch.
// Across as well as up, so a corner cabinet whose front is half behind the other run's end still
// reads its wall side as the more covered one.
function covered(b, axis, sign, others) {
  const ray = new THREE.Raycaster();
  ray.far = 1 * IN + 0.01;
  const across = axis === "x" ? "z" : "x";
  let n = 0;
  for (const f of [0.1, 0.3, 0.5, 0.7, 0.9]) {
    for (const g of [0.2, 0.5, 0.8]) {
      const o = new THREE.Vector3();
      o.y = b.min.y + f * (b.max.y - b.min.y);
      o[across] = b.min[across] + g * (b.max[across] - b.min[across]);
      o[axis] = (sign > 0 ? b.max[axis] : b.min[axis]) - sign * 0.01;   // from just inside: a wall's
      const d = new THREE.Vector3();                                    // surface is what's hit
      d[axis] = sign;
      ray.set(o, d);
      if (ray.intersectObjects(others).length) n++;
    }
  }
  return n;
}

// Where two runs meet at a corner, one run's front carries on behind the other's end. Doors are
// fitted to the part of the front left in view, so the first door starts at the other run's face
// instead of being cut off by it. Probed inch by inch at mid-height, like covered().
function visibleSpan(b, front, axis, others) {
  const ray = new THREE.Raycaster();
  ray.far = 1 * IN + 0.01;
  const d = new THREE.Vector3();
  d[front.axis] = front.sign;
  let best = [b.min[axis], b.max[axis]], run = null, bestLen = -1;
  const end = () => { if (run && run[1] - run[0] > bestLen) { best = run; bestLen = run[1] - run[0]; } run = null; };
  for (let t = b.min[axis] + IN / 2; t < b.max[axis]; t += IN) {
    const o = b.getCenter(new THREE.Vector3());
    o[axis] = t;
    o[front.axis] = (front.sign > 0 ? b.max : b.min)[front.axis] - front.sign * 0.01;
    ray.set(o, d);
    if (ray.intersectObjects(others).length) { end(); continue; }
    if (run) run[1] = Math.min(t + IN / 2, b.max[axis]);
    else run = [Math.max(t - IN / 2, b.min[axis]), Math.min(t + IN / 2, b.max[axis])];
  }
  end();
  return best;
}

// Map the front's u to doors across its visible span. A single door hinges on the side against a
// wall, so its pull faces open space: the nook talls either side of the window then open toward
// each other. The texture's left door has its pull at +u (the + end); half a pair on gives the
// right door, pulled at the - end.
function fitDoors(face, b, front, others) {
  const axis = front.axis === "x" ? "z" : "x";
  const [lo, hi] = visibleSpan(b, front, axis, others);
  const n = face.material.userData.layout?.w ? 1 : Math.max(1, Math.round((hi - lo) / (DOOR_W * IN)));
  let shift = n === 1 && covered(b, axis, 1, others) > covered(b, axis, -1, others) ? 0.5 : 0;
  if (face.material.userData.hingeOpen) shift = 0.5 - shift;   // this one hinges on the open side
  const p = face.geometry.attributes.position, uv = face.geometry.attributes.uv;
  for (let i = 0; i < uv.count; i++) {
    const c = axis === "x" ? p.getX(i) : p.getZ(i);
    uv.setX(i, (c - lo) * n / 2 / (hi - lo) + shift);
  }
  uv.needsUpdate = true;
}


// ---------- scene ----------

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
document.body.prepend(renderer.domElement);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(70, innerWidth / innerHeight, 0.05, 200);

// Ambient occlusion: the model has no bounce light, so corners and under-cabinet shadow come from here.
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(innerWidth, innerHeight,
  { type: THREE.HalfFloatType, samples: 4 }));
composer.setPixelRatio(renderer.getPixelRatio());
composer.addPass(new RenderPass(scene, camera));
const ao = new GTAOPass(scene, camera, innerWidth, innerHeight);
ao.updateGtaoMaterial({ radius: 0.5, distanceFallOff: 1, thickness: 1, scale: 1.2 });
composer.addPass(ao);
composer.addPass(new OutputPass());

const hemi = new THREE.HemisphereLight(0xcfe3ff, 0x8a7a66, 1);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff1dd, 1);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 60 });
scene.add(sun, sun.target);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400),
  new THREE.MeshStandardMaterial({ color: 0x5d6648, roughness: 1 }));
ground.rotation.x = -Math.PI / 2;
ground.position.y = -1.3;        // the kitchen is the split level's upper floor   [assumed]
ground.receiveShadow = true;
scene.add(ground);

const models = {};              // name -> { root, meshes, ceilings, solids, floorBox }
const cans = new THREE.Group();
scene.add(cans);

async function load(name) {
  const gltf = await new GLTFLoader().loadAsync(`../${name}.glb`);
  const root = gltf.scene;
  root.updateMatrixWorld(true);
  const meshes = [];
  root.traverse((o) => o.isMesh && meshes.push(o));
  const solidOf = new Map(meshes.map((o) => [o, o.parent]));     // before they're re-parented
  const group = new THREE.Group();
  const info = { root: group, meshes: [], ceilings: [], solids: [], floors: [] };
  for (const o of meshes) {
    const m = lookFor(o.material, name, new THREE.Box3().setFromObject(o));
    boxUV(o, m.userData);
    o.material = m;
    o.castShadow = !m.userData.glass;
    o.receiveShadow = true;
    group.add(o);
    info.meshes.push(o);
    if (m.userData.ceiling) info.ceilings.push(o);
    else info.solids.push(o);
    if (m.userData.floor) info.floors.push(o);
  }
  group.updateMatrixWorld(true);     // baked meshes still carry their old matrixWorld until this
  const cabinets = new Map();
  for (const o of info.meshes) {
    if (!o.material.userData.door) continue;
    const k = solidOf.get(o);
    if (!cabinets.has(k)) cabinets.set(k, []);
    cabinets.get(k).push(o);
  }
  for (const faces of cabinets.values()) {
    const box = new THREE.Box3();
    for (const f of faces) box.union(f.geometry.boundingBox);
    const others = info.meshes.filter((m) => !faces.includes(m));
    const front = frontOf(box, others);
    if (!front) continue;
    const ai = front.axis === "x" ? 0 : 2;
    for (const f of faces) {
      if (f.geometry.attributes.normal.array[ai] * front.sign > 0.9) { fitDoors(f, box, front, others); continue; }
      const plain = lookFor(f.material.userData.plain, name);
      uvFor(f.geometry, plain.userData);
      f.material = plain;
    }
  }
  info.box = new THREE.Box3().setFromObject(group);
  models[name] = info;
  return info;
}

// Recessed cans: a grid over the floor, each placed just under whatever ceiling is above it.
function placeCans(info) {
  cans.clear();
  const ray = new THREE.Raycaster();
  const b = info.box, step = 48 * IN;
  for (let x = b.min.x + step / 2; x < b.max.x; x += step) {
    for (let z = b.min.z + step / 2; z < b.max.z; z += step) {
      ray.set(new THREE.Vector3(x, 1, z), new THREE.Vector3(0, -1, 0));
      const down = ray.intersectObjects(info.floors)[0];
      if (!down) continue;
      ray.set(new THREE.Vector3(x, 1, z), new THREE.Vector3(0, 1, 0));
      const up = ray.intersectObjects(info.ceilings)[0];
      if (!up) continue;
      const vault = up.object.material.userData.name === "vault";
      if (vault && (Math.round((x - b.min.x) / step) % 2 || Math.round((z - b.min.z) / step) % 2)) continue;
      const y = up.point.y - 0.02;
      const light = new THREE.SpotLight(0xffe2b8, 0, 9, vault ? 1.2 : 0.95, 0.7, 2);
      light.position.set(x, y, z);
      light.target.position.set(x, 0, z);
      const disc = new THREE.Mesh(new THREE.CircleGeometry(2.5 * IN, 20),
        new THREE.MeshBasicMaterial({ color: 0xfff4e0 }));
      disc.rotation.x = Math.PI / 2;
      disc.position.set(x, y - 0.002, z);
      cans.add(light, light.target, disc);
    }
  }
}

// ---------- state + UI ----------

const state = { model: "design", mode: "walk", time: "day", ceiling: "on", measure: "off" };
const hint = document.getElementById("hint");
const cross = document.getElementById("cross");

function apply() {
  for (const [name, info] of Object.entries(models)) {
    info.root.visible = name === state.model;
    for (const c of info.ceilings) c.visible = state.ceiling === "on";
  }
  const info = models[state.model];
  if (info) placeCans(info);
  const day = state.time === "day";
  scene.background = new THREE.Color(day ? 0x9cc3e6 : 0x0b0e18);
  hemi.intensity = day ? 0.35 : 0.02;
  sun.intensity = day ? 5.5 : 0;
  scene.environmentIntensity = day ? 0.55 : 0.05;
  renderer.toneMappingExposure = day ? 1 : 1.1;
  for (const o of cans.children) if (o.isSpotLight) o.intensity = day ? 0 : 18;
  orbit.enabled = state.mode === "orbit";
  cross.style.display = state.mode === "walk" ? "block" : "none";
  hint.textContent = state.mode === "walk"
    ? (matchMedia("(pointer: coarse)").matches
      ? "Drag left half to walk, right half to look"
      : "Click to look around · WASD / arrows to walk · Shift to hurry · M to measure · Esc to release")
    : "Drag to orbit · right-drag to pan · scroll to zoom · M to measure";
  if (state.measure === "off") showTape(null);
}

for (const g of document.querySelectorAll(".group")) {
  g.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    const key = g.dataset.key;
    if (state[key] === b.dataset.v) return;
    state[key] = b.dataset.v;
    for (const x of g.children) x.classList.toggle("on", x === b);
    if (key === "mode") enterMode();
    apply();
  });
}

// ---------- orbit ----------

const orbit = new OrbitControls(camera, renderer.domElement);
orbit.enableDamping = true;
orbit.enabled = false;

// ---------- walk ----------

const walker = { pos: new THREE.Vector3(), yaw: 0, pitch: 0 };
const keys = new Set();
const touchMove = new THREE.Vector2();
const ray = new THREE.Raycaster();

function gl(x, y, z = 0) { return new THREE.Vector3(x * IN, z * IN, -y * IN); }

function enterMode() {
  if (state.mode === "orbit") {
    document.exitPointerLock?.();
    const b = models[state.model].box, c = b.getCenter(new THREE.Vector3());
    orbit.target.copy(c).setY(0.5);
    camera.position.copy(c).add(new THREE.Vector3(5.5, 9, 9));
    state.ceiling = "off";
    syncButtons();
  } else {
    // walk from wherever the orbit camera was looking, on the floor
    const t = orbit.target;
    if (floorAt(t.x, t.z, 0) !== null) walker.pos.set(t.x, floorAt(t.x, t.z, 0), t.z);
    state.ceiling = "on";
    syncButtons();
  }
}

function syncButtons() {
  for (const g of document.querySelectorAll(".group"))
    for (const b of g.children) b.classList.toggle("on", b.dataset.v === state[g.dataset.key]);
}

function floorAt(x, z, feet) {
  ray.set(new THREE.Vector3(x, feet + STEP_UP, z), new THREE.Vector3(0, -1, 0));
  ray.far = STEP_UP + STEP_DOWN;
  const hit = ray.intersectObjects(models[state.model].solids)[0];
  ray.far = Infinity;
  return hit ? hit.point.y : null;
}

function blocked(from, to) {
  const d = new THREE.Vector3().subVectors(to, from).setY(0);
  const len = d.length();
  if (len === 0) return false;
  d.normalize();
  const solids = models[state.model].solids;
  for (const h of [STEP_UP + 0.05, 1.0, 1.7]) {
    ray.set(new THREE.Vector3(from.x, from.y + h, from.z), d);
    ray.far = len + RADIUS;
    if (ray.intersectObjects(solids).length) { ray.far = Infinity; return true; }
  }
  ray.far = Infinity;
  return false;
}

function tryMove(dx, dz) {
  const p = walker.pos;
  const to = new THREE.Vector3(p.x + dx, p.y, p.z + dz);
  if (blocked(p, to)) return false;
  const y = floorAt(to.x, to.z, p.y);
  if (y === null) return false;
  p.set(to.x, y, to.z);
  return true;
}

function stepWalk(dt) {
  let f = 0, s = 0;
  if (keys.has("KeyW") || keys.has("ArrowUp")) f += 1;
  if (keys.has("KeyS") || keys.has("ArrowDown")) f -= 1;
  if (keys.has("KeyD") || keys.has("ArrowRight")) s += 1;
  if (keys.has("KeyA") || keys.has("ArrowLeft")) s -= 1;
  f += -touchMove.y;
  s += touchMove.x;
  const n = Math.hypot(f, s);
  if (n > 0) {
    const v = (keys.has("ShiftLeft") || keys.has("ShiftRight") ? RUN : SPEED) * dt / Math.max(1, n);
    const sin = Math.sin(walker.yaw), cos = Math.cos(walker.yaw);
    const dx = (-sin * f + cos * s) * v, dz = (-cos * f - sin * s) * v;
    if (!tryMove(dx, dz)) { tryMove(dx, 0) || tryMove(0, dz); }   // slide along walls
  }
  camera.position.set(walker.pos.x, walker.pos.y + EYE, walker.pos.z);
  camera.rotation.set(walker.pitch, walker.yaw, 0, "YXZ");
}

function look(dx, dy, k) {
  walker.yaw -= dx * k;
  walker.pitch = Math.max(-1.45, Math.min(1.45, walker.pitch - dy * k));
}

const canvas = renderer.domElement;
canvas.addEventListener("click", () => {
  if (state.mode === "walk" && !matchMedia("(pointer: coarse)").matches) canvas.requestPointerLock();
});
document.addEventListener("mousemove", (e) => {
  if (document.pointerLockElement === canvas) look(e.movementX, e.movementY, 0.0022);
});
addEventListener("keydown", (e) => {
  keys.add(e.code);
  if (e.code === "KeyM" && !e.repeat) { state.measure = state.measure === "on" ? "off" : "on"; syncButtons(); apply(); }
});
addEventListener("keyup", (e) => keys.delete(e.code));
addEventListener("blur", () => keys.clear());

// touch: left half is a joystick, right half looks
const touches = new Map();
canvas.addEventListener("pointerdown", (e) => {
  if (state.mode !== "walk" || e.pointerType !== "touch") return;
  touches.set(e.pointerId, { x: e.clientX, y: e.clientY, move: e.clientX < innerWidth / 2 });
});
canvas.addEventListener("pointermove", (e) => {
  const t = touches.get(e.pointerId);
  if (!t) return;
  if (t.move) touchMove.set((e.clientX - t.x) / 60, (e.clientY - t.y) / 60).clampLength(0, 1);
  else { look(e.clientX - t.x, e.clientY - t.y, 0.005); t.x = e.clientX; t.y = e.clientY; }
});
const lift = (e) => {
  const t = touches.get(e.pointerId);
  if (t?.move) touchMove.set(0, 0);
  touches.delete(e.pointerId);
};
canvas.addEventListener("pointerup", lift);
canvas.addEventListener("pointercancel", lift);

// ---------- tape measure ----------

// With Measure on, the face under the crosshair (or the mouse, in orbit) shows its nearest edge as a
// dimension line, |--- 34 1/2" ---|. Every face is its own mesh, so its outline is the triangle edges
// that only one triangle uses; runs of collinear ones are joined into one edge. Doors are a texture,
// so the tape reads cabinet boxes, not single doors.
const tape = new THREE.LineSegments(new THREE.BufferGeometry(),
  new THREE.LineBasicMaterial({ color: 0xffd23f, depthTest: false, transparent: true }));
tape.renderOrder = 999;
tape.frustumCulled = false;
const tapeLabel = document.getElementById("measure");
const outlines = new WeakMap();
const mouse = new THREE.Vector2();
canvas.addEventListener("pointermove", (e) => mouse.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1));

function outlineOf(mesh) {
  if (outlines.has(mesh)) return outlines.get(mesh);
  const p = mesh.geometry.attributes.position, key = (i) =>
    `${Math.round(p.getX(i) * 1e4)},${Math.round(p.getY(i) * 1e4)},${Math.round(p.getZ(i) * 1e4)}`;
  const count = new Map();
  for (let t = 0; t < p.count; t += 3)
    for (const [a, b] of [[t, t + 1], [t + 1, t + 2], [t + 2, t]]) {
      const ka = key(a), kb = key(b), k = ka < kb ? ka + "|" + kb : kb + "|" + ka;
      const e = count.get(k);
      if (e) e.n++;
      else count.set(k, { n: 1, ka, kb, a: new THREE.Vector3().fromBufferAttribute(p, a), b: new THREE.Vector3().fromBufferAttribute(p, b) });
    }
  const segs = [...count.values()].filter((e) => e.n === 1);
  const at = new Map();
  for (const s of segs) for (const k of [s.ka, s.kb]) (at.get(k) ?? at.set(k, []).get(k)).push(s);
  const o = { segs, at };
  outlines.set(mesh, o);
  return o;
}

// The chosen segment, grown through neighbours that carry on in the same direction.
function edgeThrough(o, s) {
  const dir = new THREE.Vector3().subVectors(s.b, s.a).normalize();
  const grow = (k, p, seen) => {
    for (;;) {
      const next = (o.at.get(k) ?? []).find((t) => !seen.has(t)
        && new THREE.Vector3().subVectors(t.b, t.a).normalize().cross(dir).lengthSq() < 1e-6);
      if (!next) return p;
      seen.add(next);
      [k, p] = next.ka === k ? [next.kb, next.b] : [next.ka, next.a];
    }
  };
  const seen = new Set([s]);
  return [grow(s.ka, s.a, seen), grow(s.kb, s.b, seen)];
}

function fmtInches(v) {
  const part = (s) => {
    const whole = Math.floor(s / 16);
    let n = s % 16, d = 16;
    while (n && n % 2 === 0) { n /= 2; d /= 2; }
    return n ? (whole ? `${whole} ${n}/${d}` : `${n}/${d}`) : `${whole}`;
  };
  const s = Math.round(v * 16);
  return s >= 12 * 16 ? `${part(s)}" (${Math.floor(s / 192)}' ${part(s % 192)}")` : `${part(s)}"`;
}

function showTape(edge) {
  if (!edge) { tape.visible = false; tapeLabel.style.display = "none"; return; }
  const [a, b, n] = edge, along = new THREE.Vector3().subVectors(b, a).normalize();
  const tick = new THREE.Vector3().crossVectors(n, along).normalize().multiplyScalar(0.75 * IN);
  const lift = n.clone().multiplyScalar(0.002);
  const pts = [a, b].flatMap((p) => [p.clone().add(lift).sub(tick), p.clone().add(lift).add(tick)]);
  pts.push(a.clone().add(lift), b.clone().add(lift));
  tape.geometry.setFromPoints(pts);
  tape.visible = true;
  const mid = a.clone().add(b).multiplyScalar(0.5).add(lift).project(camera);
  if (mid.z > 1) { tapeLabel.style.display = "none"; return; }
  tapeLabel.textContent = fmtInches(a.distanceTo(b) / IN);
  tapeLabel.style.left = `${(mid.x + 1) / 2 * innerWidth}px`;
  tapeLabel.style.top = `${(1 - mid.y) / 2 * innerHeight}px`;
  tapeLabel.style.display = "block";
}

function measure() {
  if (state.measure !== "on") return;
  ray.setFromCamera(state.mode === "walk" ? new THREE.Vector2() : mouse, camera);
  const hit = ray.intersectObjects(models[state.model].solids)[0];
  if (!hit?.face) return showTape(null);
  const o = outlineOf(hit.object);
  let best = null, bestD = Infinity;
  const line = new THREE.Line3(), q = new THREE.Vector3();
  for (const s of o.segs) {
    line.set(s.a, s.b).closestPointToPoint(hit.point, true, q);
    const d = q.distanceToSquared(hit.point);
    if (d < bestD) { bestD = d; best = s; }
  }
  if (!best) return showTape(null);
  const [a, b] = edgeThrough(o, best);
  const n = hit.face.normal.clone().transformDirection(hit.object.matrixWorld);
  if (n.dot(ray.ray.direction) > 0) n.negate();          // double-sided: lift toward the viewer
  showTape([a, b, n]);
}

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  composer.setSize(innerWidth, innerHeight);
});

// ---------- go ----------

if (new URLSearchParams(location.search).has("debug")) frontOf.log = [];
await preload(["WoodFloor051", "Metal009", "oak_veneer_01", "beige_wall_001"]
  .flatMap((n) => ["color", "normal", "rough"].map((m) => `${n}_${m}`)).filter((n) => n !== "beige_wall_001_color"));
const [design, existing] = await Promise.all([load("design"), load("existing")]);
scene.add(design.root, existing.root, tape);

const c = design.box.getCenter(new THREE.Vector3());
sun.position.set(c.x - 8, 7, c.z - 14);        // outside the window wall, afternoon-ish   [assumed]
sun.target.position.copy(c);

// ?pos=x,y&look=x,y,z in model inches overrides the start view
const qs = new URLSearchParams(location.search);
if (qs.has("pos")) START.pos = qs.get("pos").split(",").map(Number);
if (qs.has("look")) START.look = qs.get("look").split(",").map(Number);
walker.pos.copy(gl(...START.pos));
walker.pos.y = floorAt(walker.pos.x, walker.pos.z, 0) ?? 0;
const dir = gl(...START.look).sub(walker.pos.clone().setY(EYE));
walker.yaw = Math.atan2(-dir.x, -dir.z);
walker.pitch = Math.atan2(dir.y, Math.hypot(dir.x, dir.z));

document.getElementById("loading").remove();
if (frontOf.log) { const pre = document.createElement("pre"); pre.id = "debug"; pre.textContent = JSON.stringify(frontOf.log); document.body.append(pre); }
apply();

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.1);
  if (state.mode === "walk") stepWalk(dt);
  else orbit.update();
  measure();
  composer.render(dt);
});

// for headless screenshots: ?view=orbit&time=night etc.
const q = new URLSearchParams(location.search);
for (const k of Object.keys(state)) if (q.has(k)) state[k] = q.get(k);
if (q.has("mode")) enterMode();
if (q.has("ceiling")) state.ceiling = q.get("ceiling");
syncButtons();
apply();
