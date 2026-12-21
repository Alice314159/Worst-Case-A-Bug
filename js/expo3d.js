/* worstCaseAbug Expo, 3D version: a small exhibition hall you can drag to turn around.
   Everything is built from simple shapes and the site's own images; no downloaded models.
   Uses three.js (MIT, js/vendor/three-expo.js). Falls back to the 2.5D map (js/expo.js)
   when WebGL is missing or this script fails. */
import * as THREE from './vendor/three-expo.js';

const root = document.querySelector('[data-expo3d]');
const fail = (err) => {
  if (err) console.error(err);
  document.documentElement.classList.remove('expo-3d-on');
  document.dispatchEvent(new Event('expo3d-fail'));
};
if (root && document.documentElement.classList.contains('expo-3d-on')) {
  try { start(); } catch (err) { fail(err); }
}

function start() {
  const lines = JSON.parse(document.querySelector('[data-expo]').getAttribute('data-lines'));
  const cards = document.querySelector('[data-cards]');
  const bubble = root.querySelector('[data-bubble3d]');
  const pins = [...root.querySelectorAll('[data-pin3d]')];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const small = matchMedia('(max-width: 640px)').matches;
  const lang = () => (document.documentElement.getAttribute('data-lang') === 'en' ? 'en' : 'zh');

  /* Renderer, scene, camera */
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.domElement.className = 'expo-3d-canvas';
  renderer.domElement.setAttribute('aria-hidden', 'true');
  root.querySelector('[data-viewport]').appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(small ? 42 : 34, 1, 0.5, 200);
  const HOME = { pos: new THREE.Vector3(24, 21, 26), target: new THREE.Vector3(0, 0.6, 0.6) };
  camera.position.copy(HOME.pos);

  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.target.copy(HOME.target);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.enablePan = false;
  controls.minPolarAngle = 0.35;
  controls.maxPolarAngle = 1.22;
  controls.rotateSpeed = 0.7;
  controls.autoRotate = !reduce;
  controls.autoRotateSpeed = 0.35;
  controls.update();

  /* Light: warm sun from the front-left, sky fill, soft shadows. */
  scene.add(new THREE.HemisphereLight(0xfff6e8, 0xb9a98c, 1.25));
  const sun = new THREE.DirectionalLight(0xffeedd, 2.4);
  sun.position.set(-14, 26, 16);
  sun.castShadow = true;
  sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048);
  Object.assign(sun.shadow.camera, { left: -18, right: 18, top: 18, bottom: -18, near: 1, far: 70 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.02;
  sun.shadow.radius = 4;
  scene.add(sun);
  const rim = new THREE.DirectionalLight(0xcfe0ff, 0.5);
  rim.position.set(18, 10, -14);
  scene.add(rim);

  /* Helpers */
  const loader = new THREE.TextureLoader();
  const maxAniso = renderer.capabilities.getMaxAnisotropy();
  const image = (src) => {
    const t = loader.load(src, () => invalidate());
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = Math.min(8, maxAniso);
    return t;
  };
  const canvasTexture = (w, h, draw, repeat) => {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    draw(c.getContext('2d'), w, h);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = Math.min(8, maxAniso);
    if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
    return t;
  };
  const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.82, metalness: 0, ...o });
  const mesh = (geo, material, parent, pos, rot) => {
    const m = new THREE.Mesh(geo, material);
    m.castShadow = true; m.receiveShadow = true;
    if (pos) m.position.set(pos[0], pos[1], pos[2]);
    if (rot) m.rotation.set(rot[0], rot[1], rot[2]);
    (parent || scene).add(m);
    return m;
  };
  const box = (w, h, d, material, parent, pos, rot) => mesh(new THREE.BoxGeometry(w, h, d), material, parent, pos, rot);
  const rand = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })();

  /* Procedural textures: oak floor, plaster, felt. */
  const oak = canvasTexture(512, 512, (g, w, h) => {
    const rows = 8;
    for (let r = 0; r < rows; r++) {
      let x = -rand() * 200;
      while (x < w) {
        const len = 180 + rand() * 220, tone = 200 + rand() * 22;
        g.fillStyle = `rgb(${tone},${tone - 34},${tone - 78})`;
        g.fillRect(x, r * h / rows, len, h / rows);
        g.strokeStyle = 'rgba(90,60,30,.10)';
        for (let i = 0; i < 6; i++) {
          g.beginPath();
          const y = r * h / rows + 4 + rand() * (h / rows - 8);
          g.moveTo(x, y); g.bezierCurveTo(x + len * .3, y + rand() * 4 - 2, x + len * .6, y + rand() * 4 - 2, x + len, y);
          g.stroke();
        }
        g.fillStyle = 'rgba(70,45,20,.35)';
        g.fillRect(x, r * h / rows, 2, h / rows);
        x += len;
      }
      g.fillStyle = 'rgba(70,45,20,.4)';
      g.fillRect(0, r * h / rows, w, 2);
    }
  }, [0.17, 0.17]);
  const plaster = canvasTexture(256, 256, (g, w, h) => {
    g.fillStyle = '#F3EEE4'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2200; i++) { g.fillStyle = `rgba(120,100,70,${rand() * .05})`; g.fillRect(rand() * w, rand() * h, 2, 2); }
  }, [2, 1]);
  const felt = canvasTexture(128, 128, (g, w, h) => {
    g.fillStyle = '#fff'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(0,0,0,${rand() * .07})`; g.fillRect(rand() * w, rand() * h, 1.5, 1.5); }
  }, [3, 3]);

  /* The island: a thick oak slab on the page's paper. */
  const S = 12;
  const islandShape = new THREE.Shape();
  const rr = 1.4;
  islandShape.moveTo(-S + rr, -S);
  islandShape.lineTo(S - rr, -S); islandShape.quadraticCurveTo(S, -S, S, -S + rr);
  islandShape.lineTo(S, S - rr); islandShape.quadraticCurveTo(S, S, S - rr, S);
  islandShape.lineTo(-S + rr, S); islandShape.quadraticCurveTo(-S, S, -S, S - rr);
  islandShape.lineTo(-S, -S + rr); islandShape.quadraticCurveTo(-S, -S, -S + rr, -S);
  const slabGeo = new THREE.ExtrudeGeometry(islandShape, { depth: 1.1, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.12, bevelSegments: 2 });
  slabGeo.rotateX(Math.PI / 2);
  const slab = mesh(slabGeo, [mat(0xffffff, { map: oak, roughness: 0.6 }), mat(0x6f5137, { roughness: 0.7 })], null, [0, 0, 0]);
  slab.castShadow = false;
  const shadowCatcher = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({ opacity: 0.16 }));
  shadowCatcher.rotation.x = -Math.PI / 2; shadowCatcher.position.y = -1.35; shadowCatcher.receiveShadow = true;
  scene.add(shadowCatcher);

  /* Halls */
  const HALLS = {
    think: { pos: [-6, -6], tint: 0xDCE8EF, ink: 0x2F6A8A },
    build: { pos: [6, -6], tint: 0xE0E4F3, ink: 0x4B5FA6 },
    life: { pos: [-6, 6], tint: 0xE1EADB, ink: 0x6E8B62 },
    create: { pos: [6, 6], tint: 0xF8DCCB, ink: 0xE97845 },
    about: { pos: [0, 0], tint: 0xEFE3D1, ink: 0xA98256 },
  };
  const pickables = [];
  const groups = {};
  const wallMat = mat(0xffffff, { map: plaster, roughness: 0.95 });
  for (const [key, h] of Object.entries(HALLS)) {
    const g = new THREE.Group();
    g.position.set(h.pos[0], 0, h.pos[1]);
    g.userData.hall = key;
    scene.add(g);
    groups[key] = g;
    if (key !== 'about') {
      const p = box(8.2, 0.24, 8.2, mat(new THREE.Color(h.tint).lerp(new THREE.Color(h.ink), 0.22), { map: felt, roughness: 1 }), g, [0, 0.12, 0]);
      p.userData.platform = true;
      h.platform = p;
      const edge = box(8.36, 0.1, 8.36, mat(h.ink, { roughness: 0.6 }), g, [0, 0.05, 0]);
      edge.receiveShadow = false;
    }
    h.label = new THREE.Vector3(h.pos[0], key === 'about' ? 3.9 : 4.6, h.pos[1]);
  }
  const wall = (g, w, x, z, rotY, ink) => {
    const wg = new THREE.Group();
    wg.position.set(x, 0, z); wg.rotation.y = rotY; g.add(wg);
    box(w, 3.4, 0.3, wallMat, wg, [0, 1.94, 0]);
    box(w, 0.14, 0.34, mat(ink, { roughness: 0.5 }), wg, [0, 3.66, 0]);
    return wg;
  };
  const framed = (parent, src, w, h, pos, rotY = 0, depth = 0.08) => {
    const f = new THREE.Group(); f.position.set(...pos); f.rotation.y = rotY; parent.add(f);
    box(w + 0.18, h + 0.18, depth, mat(0x2a2622, { roughness: 0.5 }), f, [0, 0, 0]);
    const pic = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: image(src), roughness: 0.55 }));
    pic.position.z = depth / 2 + 0.005; f.add(pic);
    return f;
  };

  /* 01 Think: an observatory tower and a chart wall. */
  {
    const g = groups.think, ink = HALLS.think.ink;
    const a = wall(g, 8.2, 0, -4.0, 0, ink);
    wall(g, 8.2, -4.0, 0, Math.PI / 2, ink);
    box(0.3, 3.4, 0.3, wallMat, g, [-4.0, 1.94, -4.0]);
    const chart = canvasTexture(512, 320, (c, w, h) => {
      c.fillStyle = '#FFFDF8'; c.fillRect(0, 0, w, h);
      c.strokeStyle = 'rgba(48,59,52,.12)'; c.lineWidth = 1;
      for (let x = 40; x < w; x += 40) { c.beginPath(); c.moveTo(x, 20); c.lineTo(x, h - 30); c.stroke(); }
      for (let y = 20; y < h - 20; y += 40) { c.beginPath(); c.moveTo(30, y); c.lineTo(w - 20, y); c.stroke(); }
      const pts = [0.3, .38, .33, .52, .47, .63, .58, .74, .66, .7, .82, .9];
      c.strokeStyle = '#2F6A8A'; c.lineWidth = 6; c.lineJoin = 'round'; c.beginPath();
      pts.forEach((v, i) => { const x = 40 + i * (w - 80) / (pts.length - 1), y = h - 40 - v * (h - 90); i ? c.lineTo(x, y) : c.moveTo(x, y); });
      c.stroke();
      c.fillStyle = '#303B34'; c.font = '600 22px "JetBrains Mono", monospace'; c.fillText('ETF ROTATION · WALK-FORWARD', 40, h - 10);
    });
    const board = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.25), new THREE.MeshStandardMaterial({ map: chart, roughness: 0.6 }));
    board.position.set(1.4, 2.1, 0.17); a.add(board);
    box(3.8, 2.45, 0.06, mat(0x303B34), a, [1.4, 2.1, 0.14]);
    // the tower
    const white = mat(0xF4EFE6, { map: plaster, roughness: 0.9 });
    mesh(new THREE.CylinderGeometry(1.45, 1.6, 3.4, 40), white, g, [-1.6, 1.94, -1.6]);
    mesh(new THREE.CylinderGeometry(1.62, 1.62, 0.18, 40), mat(ink, { roughness: 0.5 }), g, [-1.6, 3.7, -1.6]);
    const dome = mesh(new THREE.SphereGeometry(1.5, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), mat(ink, { roughness: 0.35, metalness: 0.35 }), g, [-1.6, 3.78, -1.6]);
    dome.rotation.y = Math.PI / 4;
    box(0.5, 1.2, 1.6, mat(0x1d2a33, { roughness: 0.4 }), g, [-1.1, 4.5, -1.1], [0, Math.PI / 4, 0]).castShadow = false;
    const scope = mesh(new THREE.CylinderGeometry(0.16, 0.22, 2.4, 20), mat(0x303B34, { metalness: 0.5, roughness: 0.4 }), g, [-0.6, 5.1, -0.6]);
    scope.rotation.set(0.75, Math.PI / 4, 0, 'YXZ');
    mesh(new THREE.CylinderGeometry(0.7, 0.7, 0.1, 32), mat(0x2a2622), g, [-1.6, 0.29, -1.6]);
    // a reading bench
    box(2.4, 0.16, 0.8, mat(0x9b7650, { roughness: 0.6 }), g, [1.6, 0.85, 1.4]);
    for (const dx of [-1, 1]) box(0.14, 0.6, 0.7, mat(0x303B34), g, [1.6 + dx * 1.0, 0.54, 1.4]);
  }

  /* 02 Build: a workbench, a laptop and a wall of app icons. */
  {
    const g = groups.build, ink = HALLS.build.ink;
    const a = wall(g, 8.2, 0, -4.0, 0, ink);
    wall(g, 8.2, 4.0, 0, -Math.PI / 2, ink);
    box(0.3, 3.4, 0.3, wallMat, g, [4.0, 1.94, -4.0]);
    ['assets/icons/icon-readshot.webp', 'assets/icons/icon-strideread.webp', 'assets/icons/icon-photoflow.webp']
      .forEach((src, i) => framed(a, src, 1.5, 1.5, [-2.4 + i * 2.1, 2.3, 0.2]));
    const wood = mat(0xA27A52, { roughness: 0.55 });
    box(4.2, 0.16, 1.8, wood, g, [0, 1.36, -1.6]);
    for (const [dx, dz] of [[-1.9, -0.7], [1.9, -0.7], [-1.9, 0.7], [1.9, 0.7]]) box(0.14, 1.1, 0.14, mat(0x303B34), g, [dx, 0.79, -1.6 + dz]);
    const laptop = new THREE.Group(); laptop.position.set(0, 1.45, -1.5); g.add(laptop);
    box(1.4, 0.06, 0.95, mat(0xB8C0C8, { metalness: 0.6, roughness: 0.35 }), laptop, [0, 0, 0]);
    const lid = new THREE.Group(); lid.position.set(0, 0.03, -0.46); lid.rotation.x = -0.28; laptop.add(lid);
    box(1.4, 0.9, 0.05, mat(0xB8C0C8, { metalness: 0.6, roughness: 0.35 }), lid, [0, 0.45, 0]);
    const code = canvasTexture(256, 160, (c, w, h) => {
      c.fillStyle = '#1E2622'; c.fillRect(0, 0, w, h);
      const cols = ['#E97845', '#A9C4DD', '#9fc48f', '#F5F0E6'];
      for (let i = 0; i < 10; i++) { c.fillStyle = cols[i % 4]; c.fillRect(14 + (i % 3) * 14, 12 + i * 14, 40 + rand() * 150, 6); }
    });
    const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.26, 0.78), new THREE.MeshStandardMaterial({ map: code, emissive: 0xffffff, emissiveMap: code, emissiveIntensity: 0.6 }));
    screen.position.set(0, 0.45, 0.03); lid.add(screen);
    // a stool and a mug
    mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.12, 24), mat(ink, { roughness: 0.6 }), g, [0.2, 0.95, 0.1]);
    mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.7, 12), mat(0x303B34), g, [0.2, 0.6, 0.1]);
    mesh(new THREE.CylinderGeometry(0.13, 0.12, 0.26, 16), mat(0xE97845, { roughness: 0.4 }), g, [1.3, 1.57, -1.4]);
  }

  /* 03 Life: redwoods, rocks, a tent and postcards on the wall. */
  {
    const g = groups.life, ink = HALLS.life.ink;
    const lw = wall(g, 8.2, -4.0, 0, Math.PI / 2, ink);
    const b = wall(g, 8.2, 0, 4.0, Math.PI, ink);
    box(0.3, 3.4, 0.3, wallMat, g, [-4.0, 1.94, 4.0]);
    framed(lw, 'assets/journal/yosemite.webp', 2.4, 1.6, [-1.6, 2.2, 0.2]);
    framed(lw, 'assets/journal/grand-canyon.webp', 2.4, 1.6, [1.5, 2.2, 0.2]);
    framed(b, 'assets/podcast/redwoods/new-shoot.webp', 1.9, 1.35, [0.4, 2.2, 0.2]);
    const bark = mat(0x8a4b2f, { roughness: 0.9 });
    const leaf = mat(0x3f5f3a, { roughness: 0.95 });
    const tree = (x, z, s) => {
      const t = new THREE.Group(); t.position.set(x, 0.24, z); t.scale.setScalar(s); g.add(t);
      mesh(new THREE.CylinderGeometry(0.16, 0.28, 2.2, 10), bark, t, [0, 1.1, 0]);
      for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(1.05 - i * 0.2, 1.4, 9), leaf, t, [0, 1.7 + i * 0.75, 0], [0, rand() * 3, 0]);
    };
    tree(-2.6, -2.4, 1.25); tree(-1.2, -2.9, 0.95); tree(-2.9, -0.6, 1.05); tree(2.7, 2.8, 0.85); tree(-2.6, 2.5, 1.1);
    const stone = mat(0x9c978c, { roughness: 1 });
    for (const [x, z, s] of [[0.2, -2.8, 0.5], [0.8, -2.4, 0.32], [2.4, 0.9, 0.42]]) mesh(new THREE.DodecahedronGeometry(s), stone, g, [x, 0.24 + s * 0.55, z], [rand(), rand(), rand()]);
    // tent
    const tent = mesh(new THREE.ConeGeometry(1.3, 1.6, 4), mat(0xE97845, { roughness: 0.75 }), g, [0.9, 1.04, 0.4], [0, Math.PI / 4, 0]);
    tent.scale.set(1, 1, 1.25);
    // campfire
    for (let i = 0; i < 3; i++) mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.7, 8), bark, g, [1.0, 0.32, 2.0], [Math.PI / 2, i * 1.05, 0]);
    const fire = mesh(new THREE.ConeGeometry(0.2, 0.45, 8), new THREE.MeshStandardMaterial({ color: 0xffb35c, emissive: 0xff7a1a, emissiveIntensity: 1.4 }), g, [1.0, 0.5, 2.0]);
    fire.castShadow = false;
    HALLS.life.fire = fire;
  }

  /* 04 Create: a round stage, a microphone, the podcast cover and the book on easels. */
  {
    const g = groups.create;
    mesh(new THREE.CylinderGeometry(3.2, 3.4, 0.5, 48), mat(0xF3E3D6, { roughness: 0.7 }), g, [0, 0.49, 0]);
    mesh(new THREE.CylinderGeometry(3.42, 3.42, 0.08, 48), mat(0xE97845, { roughness: 0.5 }), g, [0, 0.28, 0]);
    const steel = mat(0x303B34, { metalness: 0.6, roughness: 0.35 });
    mesh(new THREE.CylinderGeometry(0.4, 0.45, 0.06, 24), steel, g, [0.2, 0.77, 0.4]);
    mesh(new THREE.CylinderGeometry(0.04, 0.04, 2.0, 10), steel, g, [0.2, 1.77, 0.4]);
    mesh(new THREE.CapsuleGeometry(0.17, 0.32, 8, 16), mat(0x5a5f63, { metalness: 0.7, roughness: 0.3 }), g, [0.2, 2.95, 0.4]);
    const easel = (src, w, h, pos, rotY) => {
      const e = new THREE.Group(); e.position.set(...pos); e.rotation.y = rotY; g.add(e);
      const wood = mat(0x7E5D36, { roughness: 0.7 });
      for (const dx of [-0.55, 0.55]) mesh(new THREE.BoxGeometry(0.08, 3.1, 0.08), wood, e, [dx, 1.55, 0.25], [0.12, 0, dx > 0 ? -0.06 : 0.06]);
      mesh(new THREE.BoxGeometry(0.08, 3.0, 0.08), wood, e, [0, 1.5, -0.5], [-0.3, 0, 0]);
      box(w + 0.1, 0.1, 0.3, wood, e, [0, 1.25 - 0.02, 0.32]);
      framed(e, src, w, h, [0, 1.3 + h / 2, 0.3], 0, 0.06).rotation.x = -0.1;
    };
    easel('assets/podcast/podcast-cover.webp', 1.6, 1.6, [-1.6, 0.74, -1.3], 0.5);
    easel('assets/books/restart-cover.webp', 1.35, 1.69, [1.9, 0.74, -1.1], -0.35);
    // speakers
    for (const [x, z] of [[-2.4, 1.6], [2.6, 1.2]]) {
      box(0.7, 1.1, 0.6, mat(0x2a2622, { roughness: 0.6 }), g, [x, 1.29, z], [0, x < 0 ? 0.6 : -0.6, 0]);
    }
  }

  /* 05 About: the info desk with Abu's portrait. */
  {
    const g = groups.about;
    const rug = new THREE.Mesh(new THREE.CircleGeometry(2.9, 64), mat(0xEFE3D1, { map: felt, roughness: 1 }));
    rug.rotation.x = -Math.PI / 2; rug.position.y = 0.02; rug.receiveShadow = true; g.add(rug);
    const ring = new THREE.Mesh(new THREE.RingGeometry(2.6, 2.75, 64), mat(0xA98256));
    ring.rotation.x = -Math.PI / 2; ring.position.y = 0.025; g.add(ring);
    mesh(new THREE.CylinderGeometry(1.15, 1.25, 1.2, 40, 1, false, Math.PI * 0.15, Math.PI * 1.7), mat(0xC9B59A, { roughness: 0.6, side: THREE.DoubleSide }), g, [0, 0.6, 0]);
    mesh(new THREE.CylinderGeometry(1.32, 1.32, 0.1, 40), mat(0x7E5D36, { roughness: 0.45 }), g, [0, 1.24, 0]);
    const stand = new THREE.Group(); stand.position.set(0, 1.3, 0); g.add(stand);
    mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.2, 10), mat(0x303B34), stand, [0, 0.6, 0]);
    HALLS.about.portrait = framed(stand, 'assets/brand/abu/abu-portrait.webp', 1.5, 1.5, [0, 1.85, 0], Math.PI / 4, 0.1);
  }

  /* The entrance gate with the wordmark. */
  {
    const g = new THREE.Group(); g.position.set(-0.6, 0, 11.3); scene.add(g);
    const post = mat(0xF4EFE6, { map: plaster });
    box(0.45, 3.6, 0.45, post, g, [-1.8, 1.8, 0]);
    box(0.45, 3.6, 0.45, post, g, [1.8, 1.8, 0]);
    const sign = canvasTexture(1024, 200, (c, w, h) => {
      c.fillStyle = '#303B34'; c.fillRect(0, 0, w, h);
      c.font = '700 96px "Space Grotesk", sans-serif'; c.textBaseline = 'middle';
      const a = 'worstCase', b = 'Abug', d = ' EXPO';
      const wa = c.measureText(a).width, wb = c.measureText(b).width, wd = c.measureText(d).width;
      let x = (w - wa - wb - wd) / 2;
      c.fillStyle = '#F5F0E6'; c.fillText(a, x, h / 2); x += wa;
      c.fillStyle = '#E97845'; c.fillText(b, x, h / 2); x += wb;
      c.fillStyle = '#F5F0E6'; c.fillText(d, x, h / 2);
    });
    const banner = box(4.4, 0.86, 0.16, [mat(0x303B34), mat(0x303B34), mat(0x303B34), mat(0x303B34), new THREE.MeshStandardMaterial({ map: sign, roughness: 0.6 }), new THREE.MeshStandardMaterial({ map: sign, roughness: 0.6 })], g, [0, 3.35, 0]);
    banner.castShadow = true;
  }

  /* Footsteps: orange dots from the gate to each hall. */
  const HUB = new THREE.Vector3(0, 0, 3.3);
  const GATE = new THREE.Vector3(-0.6, 0, 10.2);
  const STAND = {
    think: new THREE.Vector3(-2.4, 0, -2.4), build: new THREE.Vector3(2.4, 0, -2.4),
    life: new THREE.Vector3(-2.2, 0, 4.4), create: new THREE.Vector3(2.4, 0, 4.4), about: HUB,
  };
  const dotGeo = new THREE.CircleGeometry(0.11, 12);
  const dotMat = new THREE.MeshBasicMaterial({ color: 0xE97845, transparent: true, opacity: 0.85 });
  const dots = (a, b) => {
    const n = Math.floor(a.distanceTo(b) / 0.55);
    for (let i = 1; i < n; i++) {
      const d = new THREE.Mesh(dotGeo, dotMat);
      d.rotation.x = -Math.PI / 2; d.position.lerpVectors(a, b, i / n); d.position.y = 0.03; scene.add(d);
    }
  };
  dots(GATE, HUB);
  for (const k of ['think', 'build', 'life', 'create']) dots(HUB, STAND[k]);

  /* Abu: a little figure in the blue jacket, with the watercolor face as a cut-out that always faces you. */
  const abu = new THREE.Group(); abu.position.copy(GATE); abu.scale.setScalar(1.3); scene.add(abu);
  const body = new THREE.Group(); abu.add(body);
  mesh(new THREE.CapsuleGeometry(0.42, 0.75, 8, 20), mat(0x2E3D5C, { roughness: 0.7 }), body, [0, 0.95, 0]);
  mesh(new THREE.CapsuleGeometry(0.3, 0.3, 6, 16), mat(0xA9C4DD, { roughness: 0.7 }), body, [0, 1.42, 0.16]);
  for (const dx of [-0.17, 0.17]) mesh(new THREE.CapsuleGeometry(0.11, 0.35, 4, 10), mat(0x303B34), body, [dx, 0.3, 0]);
  const faceTex = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 256;
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const img = new Image();
    img.onload = () => {
      const g = c.getContext('2d');
      g.beginPath(); g.arc(128, 128, 124, 0, Math.PI * 2); g.fillStyle = '#FFFDF8'; g.fill();
      g.save(); g.beginPath(); g.arc(128, 128, 112, 0, Math.PI * 2); g.clip(); g.drawImage(img, 16, 16, 224, 224); g.restore();
      g.lineWidth = 5; g.strokeStyle = '#303B34'; g.beginPath(); g.arc(128, 128, 124, 0, Math.PI * 2); g.stroke();
      t.needsUpdate = true; invalidate();
    };
    img.src = 'assets/brand/abu/abu-avatar.webp';
    return t;
  })();
  const face = new THREE.Sprite(new THREE.SpriteMaterial({ map: faceTex, transparent: true }));
  face.scale.set(1.35, 1.35, 1); face.position.y = 2.25; body.add(face);
  const shadowDisc = new THREE.Mesh(new THREE.CircleGeometry(0.55, 24), new THREE.MeshBasicMaterial({ color: 0x303B34, transparent: true, opacity: 0.18 }));
  shadowDisc.rotation.x = -Math.PI / 2; shadowDisc.position.y = 0.04; abu.add(shadowDisc);
  [...body.children].forEach((c) => { if (c.isMesh) c.castShadow = true; });

  /* Picking and hover */
  scene.traverse((o) => {
    if (!o.isMesh) return;
    let p = o; while (p && !p.userData.hall) p = p.parent;
    if (p) { o.userData.hallKey = p.userData.hall; pickables.push(o); }
  });
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  const hit = (ev) => {
    const r = renderer.domElement.getBoundingClientRect();
    ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const h = ray.intersectObjects(pickables, false)[0];
    return h ? h.object.userData.hallKey : null;
  };
  let hover = null;
  const setHover = (key) => {
    if (hover === key) return;
    hover = key;
    for (const [k, h] of Object.entries(HALLS)) if (h.platform) h.platform.material.emissive.setHex(k === key || k === active ? 0x221a10 : 0x000000);
    renderer.domElement.style.cursor = key ? 'pointer' : '';
    invalidate();
  };
  let down = null;
  renderer.domElement.addEventListener('pointerdown', (ev) => { down = [ev.clientX, ev.clientY]; controls.autoRotate = false; });
  renderer.domElement.addEventListener('pointerup', (ev) => {
    if (!down) return;
    const moved = Math.hypot(ev.clientX - down[0], ev.clientY - down[1]);
    down = null;
    if (moved < 6) { const k = hit(ev); if (k) open(k); }
  });
  renderer.domElement.addEventListener('pointermove', (ev) => { if (ev.pointerType === 'mouse' && !ev.buttons) setHover(hit(ev)); });
  renderer.domElement.addEventListener('pointerleave', () => setHover(null));
  pins.forEach((pin) => pin.addEventListener('click', (ev) => {
    const key = pin.getAttribute('data-hall');
    if (active === key && at === key) return; // second click enters the hall
    ev.preventDefault(); open(key);
  }));

  /* Walking */
  let at = '_gate', active = null, walk = null, camTween = null;
  const routeTo = (to) => {
    const pts = [abu.position.clone()];
    if (at !== 'about' && to !== 'about' && at !== to) pts.push(HUB.clone());
    pts.push(STAND[to].clone());
    return pts;
  };
  const say = (key) => {
    const d = lines[key] || lines._gate;
    bubble.textContent = d[lang()];
  };
  const showCard = (key) => {
    cards.querySelectorAll('[data-card]').forEach((c) => { c.hidden = c.getAttribute('data-card') !== key; });
    cards.classList.toggle('has-card', !!key);
    cards.classList.toggle('is-left', key === 'build' || key === 'think');
  };
  const markPins = (key) => pins.forEach((p) => p.classList.toggle('is-active', p.getAttribute('data-hall') === key));
  function open(key) {
    active = key; markPins(key); showCard(null); setHover(null); setHover(key);
    controls.autoRotate = false;
    root.classList.add('is-walking');
    const h = HALLS[key];
    const target = new THREE.Vector3(h.pos[0] * 0.55, 0.8, h.pos[1] * 0.55);
    const dir = camera.position.clone().sub(controls.target).normalize();
    tweenCamera(target, target.clone().add(dir.multiplyScalar(fitD * 0.74)));
    startWalk(routeTo(key), () => {
      at = key; root.classList.remove('is-walking'); say(key); showCard(key);
      if (matchMedia('(max-width: 1000px)').matches && innerWidth > 640) cards.scrollIntoView({ block: 'nearest', behavior: reduce ? 'auto' : 'smooth' });
    });
  }
  function close() {
    active = null; markPins(null); showCard(null); setHover(null);
    tweenCamera(HOME.target.clone(), null);
    startWalk(routeTo('about'), () => { at = 'about'; root.classList.remove('is-walking'); say('_gate'); });
  }
  function startWalk(pts, done) {
    const segs = []; let total = 0;
    for (let i = 1; i < pts.length; i++) { const len = pts[i].distanceTo(pts[i - 1]); segs.push([pts[i - 1], pts[i], len]); total += len; }
    if (reduce || total < 0.01) { abu.position.copy(pts[pts.length - 1]); done(); invalidate(); return; }
    walk = { segs, total, t: 0, ms: Math.min(2200, Math.max(700, total * 150)), done };
    invalidate();
  }
  function tweenCamera(target, pos) {
    camTween = { t: 0, ms: reduce ? 1 : 900, t0: controls.target.clone(), t1: target, p0: camera.position.clone(), p1: pos || camera.position.clone().sub(controls.target).normalize().multiplyScalar(fitD).add(target) };
    invalidate();
  }
  root.querySelector('[data-reset]').addEventListener('click', () => {
    close();
    camTween = { t: 0, ms: reduce ? 1 : 900, t0: controls.target.clone(), t1: HOME.target.clone(), p0: camera.position.clone(), p1: HOME.pos.clone() };
  });
  cards.addEventListener('click', (ev) => { if (ev.target.closest('[data-close]')) close(); });
  document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape' && cards.classList.contains('has-card')) close(); });
  new MutationObserver(() => say(active || '_gate')).observe(document.documentElement, { attributes: true, attributeFilter: ['data-lang'] });

  /* Sizing, labels and the render loop. Renders only while something moves, and not off screen. */
  const vp = root.querySelector('[data-viewport]');
  /* The island always fills the frame the same way: the camera distance is worked out from the
     frame's shape, so the model grows and shrinks with the page (window size or browser zoom). */
  const RV = 14.2, RH = 17.6;     // half height and half width of the island as seen from the entrance
  let fitD = 0;
  const fitDistance = () => {
    const v = THREE.MathUtils.degToRad(camera.fov) / 2;
    const hz = Math.atan(Math.tan(v) * camera.aspect);
    return Math.max(RV / Math.sin(v), RH / Math.sin(hz));
  };
  const resize = () => {
    const w = vp.clientWidth, h = vp.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
    const d = fitDistance();
    const dir = HOME.dir || (HOME.dir = HOME.pos.clone().sub(HOME.target).normalize());
    HOME.pos.copy(HOME.target).addScaledVector(dir, d);
    controls.minDistance = d * 0.4;
    controls.maxDistance = d * 1.35;
    // keep the current view, rescaled to the new frame
    const off = camera.position.clone().sub(controls.target);
    off.setLength(fitD ? off.length() * d / fitD : d);
    camera.position.copy(controls.target).add(off);
    if (camTween) { camTween.p1.sub(camTween.t1).multiplyScalar(fitD ? d / fitD : 1).add(camTween.t1); }
    fitD = d;
    invalidate();
  };
  const zoomBy = (k) => {
    const off = camera.position.clone().sub(controls.target);
    const len = THREE.MathUtils.clamp(off.length() * k, controls.minDistance, controls.maxDistance);
    controls.autoRotate = false;
    camTween = { t: 0, ms: reduce ? 1 : 300, t0: controls.target.clone(), t1: controls.target.clone(), p0: camera.position.clone(), p1: controls.target.clone().add(off.setLength(len)) };
    invalidate();
  };
  root.querySelector('[data-zoom-in]').addEventListener('click', () => zoomBy(0.8));
  root.querySelector('[data-zoom-out]').addEventListener('click', () => zoomBy(1.25));
  /* The mouse wheel scrolls the page; zoom with the buttons, a pinch or ctrl + wheel. */
  vp.addEventListener('wheel', (e) => { if (!e.ctrlKey) e.stopPropagation(); }, { capture: true });
  new ResizeObserver(resize).observe(vp);
  const v = new THREE.Vector3();
  const place = (el, world) => {
    v.copy(world).project(camera);
    el.style.left = ((v.x + 1) / 2 * 100) + '%';
    el.style.top = ((1 - v.y) / 2 * 100) + '%';
  };
  const headPos = new THREE.Vector3();
  let dirty = true, visible = true, last = performance.now();
  function invalidate() { dirty = true; }
  controls.addEventListener('change', invalidate);
  new IntersectionObserver((e) => { visible = e[0].isIntersecting; }).observe(vp);
  const ease = (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
  const tick = (now) => {
    requestAnimationFrame(tick);
    const dt = Math.min(64, now - last); last = now;
    if (!visible || document.hidden) return;
    if (walk) {
      walk.t += dt;
      const k = Math.min(1, walk.t / walk.ms); let d = ease(k) * walk.total;
      for (let i = 0; i < walk.segs.length; i++) {
        const [a, b, len] = walk.segs[i];
        if (d <= len || i === walk.segs.length - 1) {
          abu.position.lerpVectors(a, b, len ? Math.min(1, d / len) : 1);
          abu.rotation.y = Math.atan2(b.x - a.x, b.z - a.z);
          break;
        }
        d -= len;
      }
      body.position.y = Math.abs(Math.sin(walk.t / 110)) * 0.18;
      body.rotation.z = Math.sin(walk.t / 110) * 0.06;
      if (k >= 1) { const done = walk.done; walk = null; body.position.y = 0; body.rotation.z = 0; done(); }
      dirty = true;
    } else if (!reduce) {
      body.position.y = Math.sin(now / 500) * 0.05; dirty = true;
    }
    if (camTween) {
      camTween.t += dt; const k = ease(Math.min(1, camTween.t / camTween.ms));
      controls.target.lerpVectors(camTween.t0, camTween.t1, k);
      camera.position.lerpVectors(camTween.p0, camTween.p1, k);
      if (k >= 1) camTween = null;
      dirty = true;
    }
    if (HALLS.life.fire && !reduce) { HALLS.life.fire.scale.y = 1 + Math.sin(now / 90) * 0.12; }
    if (controls.autoRotate) dirty = true;
    controls.update();
    if (!dirty) return;
    dirty = false;
    renderer.render(scene, camera);
    for (const pin of pins) place(pin, HALLS[pin.getAttribute('data-hall')].label);
    headPos.copy(abu.position); headPos.y += 3.9; place(bubble.parentElement, headPos);
  };
  root.hidden = false;
  say('_gate');
  resize();
  requestAnimationFrame(tick);
  root.classList.add('is-ready');
  window.__expo3d = { camera, controls };
  const m = /^#hall-(\w+)$/.exec(location.hash);
  if (m && HALLS[m[1]]) open(m[1]);
}
