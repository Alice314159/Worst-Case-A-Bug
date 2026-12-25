/* First-person gallery visit. Drag to look around; choose a wall piece to walk closer. */
import * as THREE from './vendor/three-expo.js';

const root = document.querySelector('[data-expo3d]');
const fallback = (error) => {
  if (error) console.error(error);
  document.documentElement.classList.remove('expo-3d-on');
  document.dispatchEvent(new Event('expo3d-fail'));
};
if (root && document.documentElement.classList.contains('expo-3d-on')) {
  try { start(); } catch (error) { fallback(error); }
}

function start() {
  const viewport = root.querySelector('[data-viewport]');
  const cards = document.querySelector('[data-cards]');
  const pins = [...root.querySelectorAll('[data-pin3d]')];
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const lang = () => document.documentElement.dataset.lang === 'en' ? 'en' : 'zh';
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.75));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.domElement.className = 'expo-3d-canvas';
  renderer.domElement.setAttribute('aria-hidden', 'true');
  viewport.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(58, 1, 0.1, 90);
  const entrance = new THREE.Vector3(0, 1.65, 32);
  camera.position.copy(entrance);
  let yaw = 0, pitch = 0;
  camera.rotation.order = 'YXZ';
  const aim = () => { camera.rotation.set(pitch, yaw, 0, 'YXZ'); };
  aim();

  scene.add(new THREE.HemisphereLight(0xfff5e7, 0x8c8174, 1.75));
  const ambient = new THREE.DirectionalLight(0xffe8cc, 1.2);
  ambient.position.set(-7, 10, 9); ambient.castShadow = true;
  ambient.shadow.mapSize.set(1024, 1024);
  Object.assign(ambient.shadow.camera, { left: -14, right: 14, top: 10, bottom: -10, near: 1, far: 48 });
  ambient.shadow.bias = -0.0005; ambient.shadow.radius = 5; scene.add(ambient);

  const loader = new THREE.TextureLoader();
  const maxAniso = renderer.capabilities.getMaxAnisotropy();
  let dirty = true;
  const invalidate = () => { dirty = true; };
  const texture = (src) => {
    const image = loader.load(src, invalidate);
    image.colorSpace = THREE.SRGBColorSpace;
    image.anisotropy = Math.min(8, maxAniso);
    return image;
  };
  const material = (color, options = {}) => new THREE.MeshStandardMaterial({ color, roughness: .82, ...options });
  const addBox = (w, h, d, mat, pos, rotY = 0) => {
    const item = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    item.position.set(pos[0], pos[1], pos[2]); item.rotation.y = rotY;
    item.castShadow = true; item.receiveShadow = true; scene.add(item); return item;
  };
  const makeTexture = (width, height, paint, repeat) => {
    const canvas = document.createElement('canvas'); canvas.width = width; canvas.height = height;
    paint(canvas.getContext('2d'), width, height);
    const result = new THREE.CanvasTexture(canvas); result.colorSpace = THREE.SRGBColorSpace;
    if (repeat) { result.wrapS = result.wrapT = THREE.RepeatWrapping; result.repeat.set(repeat[0], repeat[1]); }
    return result;
  };

  // A real room envelope: long oak floor, plaster walls, ceiling, skirting and track lights.
  const floorMap = makeTexture(512, 512, (ctx, w, h) => {
    ctx.fillStyle = '#9a7957'; ctx.fillRect(0, 0, w, h);
    for (let row = 0; row < 10; row++) {
      const y = row * h / 10;
      ctx.fillStyle = row % 2 ? '#a98966' : '#987755'; ctx.fillRect(0, y, w, h / 10);
      ctx.strokeStyle = 'rgba(51,35,23,.26)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
      const offset = row % 2 ? 128 : 0;
      for (let x = offset; x < w; x += 256) {
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + h / 10); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,239,210,.12)'; ctx.lineWidth = 1;
        for (let i = 0; i < 14; i++) {
          const gy = y + Math.random() * h / 10;
          ctx.beginPath(); ctx.moveTo(x + 6, gy); ctx.bezierCurveTo(x + 70, gy - 3, x + 170, gy + 4, x + 245, gy); ctx.stroke();
        }
        ctx.strokeStyle = 'rgba(51,35,23,.26)'; ctx.lineWidth = 2;
      }
    }
  }, [1, 5]);
  const plasterMap = makeTexture(256, 256, (ctx, w, h) => {
    ctx.fillStyle = '#eee9df'; ctx.fillRect(0, 0, w, h);
    for (let i = 0; i < 2300; i++) {
      const shade = 105 + Math.floor(Math.random() * 35);
      ctx.fillStyle = `rgba(${shade},${shade - 4},${shade - 12},.08)`;
      ctx.fillRect(Math.random() * w, Math.random() * h, 1.5, 1.5);
    }
  }, [2, 2]);
  floorMap.anisotropy = Math.min(8, maxAniso);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(12, 80), material(0xffffff, { map: floorMap, roughness: .66 }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, -4); floor.receiveShadow = true; scene.add(floor);
  const ceiling = new THREE.Mesh(new THREE.PlaneGeometry(12, 80), material(0xf5f1e8, { roughness: 1 }));
  ceiling.rotation.x = Math.PI / 2; ceiling.position.set(0, 5.1, -4); scene.add(ceiling);
  const plaster = material(0xffffff, { map: plasterMap, roughness: .94 });
  addBox(.28, 5.1, 80, plaster, [-6, 2.55, -4]);
  addBox(.28, 5.1, 80, plaster, [6, 2.55, -4]);
  addBox(.34, .28, 80, material(0xd2c3ac, { roughness: .78 }), [-5.78, .18, -4]);
  addBox(.34, .28, 80, material(0xd2c3ac, { roughness: .78 }), [5.78, .18, -4]);
  addBox(.3, 5.1, 12, plaster, [0, 2.55, -44]);

  // Nine wall works, spaced along one visitor route. Each artwork has a frame and a printed wall label.
  const works = [
    { key: 'think', side: -1, z: 26, title: 'THE OBSERVATORY', image: 'assets/quant/research-desk.webp', tint: 0x2f6a8a, width: 2.65, height: 1.75 },
    { key: 'build', side: 1, z: 18, title: 'READSHOT', image: 'assets/icons/icon-readshot.webp', tint: 0x4b5fa6, width: 1.95, height: 1.95 },
    { key: 'life', side: -1, z: 10, title: 'OUT ON THE TRAIL', image: 'assets/journal/yosemite.webp', tint: 0x6e8b62, width: 2.65, height: 1.75 },
    { key: 'create', side: 1, z: 2, title: 'STARTING OVER', image: 'assets/books/restart-cover.webp', tint: 0xe97845, width: 1.85, height: 2.3 },
    { key: 'about', side: -1, z: -6, title: 'THE MAKER', image: 'assets/brand/abu/abu-portrait.webp', tint: 0xa98256, width: 1.85, height: 2.15 },
    { key: 'ai', side: 1, z: -14, title: 'AI PLAYGROUND', image: 'assets/icons/icon-attentionstudio.svg', tint: 0x6d5ba8, width: 2.0, height: 2.0 },
    { key: 'field', side: -1, z: -22, title: 'FIELD NOTES', image: 'assets/brand/abu/scene-debugging.webp', tint: 0xa98256, width: 2.15, height: 1.8 },
    { key: 'watercolor', side: 1, z: -30, title: 'YOSEMITE WATERCOLOR', image: 'assets/brand/abu/abu-yosemite-banner-900.webp', tint: 0x6e8b62, width: 2.65, height: 1.75 },
    { key: 'writing', side: -1, z: -38, title: 'THE WRITING ROOM', image: 'assets/poems/poem-rings-of-time.webp', tint: 0xe97845, width: 1.85, height: 2.25 },
  ];
  const artMeshes = [];
  const labelPositions = new Map();
  for (const work of works) {
    const x = work.side * 5.78;
    const rotation = work.side < 0 ? Math.PI / 2 : -Math.PI / 2;
    const frame = new THREE.Group(); frame.position.set(x, 2.55, work.z); frame.rotation.y = rotation; scene.add(frame);
    const frameMat = material(0x60452f, { roughness: .48, metalness: .08 });
    const w = work.width, h = work.height;
    const backing = new THREE.Mesh(new THREE.BoxGeometry(w + .24, h + .24, .14), frameMat);
    backing.castShadow = true; backing.receiveShadow = true; frame.add(backing);
    const mount = new THREE.Mesh(new THREE.PlaneGeometry(w + .07, h + .07), material(0xf6f1e8, { roughness: .9 }));
    mount.position.z = .078; frame.add(mount);
    const picture = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: texture(work.image) }));
    picture.position.z = .083; picture.userData.work = work.key; frame.add(picture); artMeshes.push(picture);
    const plaque = makeTexture(512, 120, (ctx, pw, ph) => {
      ctx.fillStyle = '#f4efe6'; ctx.fillRect(0, 0, pw, ph);
      ctx.fillStyle = '#403a32'; ctx.font = '600 26px Arial'; ctx.fillText(`${String(works.indexOf(work) + 1).padStart(2, '0')}  /  ${work.title}`, 22, 48);
      ctx.fillStyle = '#847866'; ctx.font = '18px Arial'; ctx.fillText('WORST CASE, A BUG  ·  EXHIBITION', 22, 84);
    });
    const plaqueMesh = new THREE.Mesh(new THREE.PlaneGeometry(1.7, .4), new THREE.MeshBasicMaterial({ map: plaque }));
    plaqueMesh.position.set(0, -h / 2 - .42, .085); frame.add(plaqueMesh);
    // A restrained color field marks each exhibit bay without turning it into a toy platform.
    addBox(.05, 3.5, 3.6, material(work.tint, { roughness: .96 }), [work.side * 5.83, 2.55, work.z]);
    const lamp = addBox(1.25, .06, .24, material(0xffedce, { emissive: 0x8d6a38, emissiveIntensity: .32, roughness: .5 }), [work.side * 4.45, 4.72, work.z]);
    lamp.castShadow = false;
    const spot = new THREE.DirectionalLight(0xffe7bf, 1.05);
    spot.position.set(work.side * 4.5, 4.5, work.z + 1);
    spot.target.position.set(work.side * 5.2, 2.5, work.z);
    scene.add(spot, spot.target);
    labelPositions.set(work.key, new THREE.Vector3(work.side * 5.2, 1.02, work.z));
  }
  // Slim ceiling tracks and a pair of benches make the route read as a public gallery.
  addBox(.12, .12, 76, material(0x4b443b, { roughness: .55 }), [-4.65, 4.84, -4]);
  addBox(.12, .12, 76, material(0x4b443b, { roughness: .55 }), [4.65, 4.84, -4]);
  for (const z of [22, 2, -18, -34]) {
    addBox(2.5, .14, .62, material(0x76563a, { roughness: .62 }), [0, .62, z]);
    for (const x of [-1, 1]) addBox(.12, .58, .5, material(0x433a30), [x, .31, z]);
  }
  // A warm exit glow gives the long room a visible end point.
  const exitGlow = makeTexture(512, 512, (ctx, w, h) => {
    const grad = ctx.createRadialGradient(w / 2, h / 2, 12, w / 2, h / 2, w * .7);
    grad.addColorStop(0, '#fff1cf'); grad.addColorStop(.5, '#d9c4a3'); grad.addColorStop(1, '#9a8973');
    ctx.fillStyle = grad; ctx.fillRect(0, 0, w, h);
  });
  const exit = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 3.5), new THREE.MeshBasicMaterial({ map: exitGlow }));
  exit.position.set(0, 2.1, -43.83); scene.add(exit);

  let active = null;
  let savedView = null;
  let tween = null;
  const initial = { position: entrance.clone(), yaw: 0, pitch: 0 };
  const showCard = (key) => {
    cards.querySelectorAll('[data-card]').forEach((card) => { card.hidden = card.dataset.card !== key; });
    cards.classList.toggle('has-card', !!key);
    cards.classList.toggle('is-left', key === 'build' || key === 'think');
  };
  const markPins = (key) => pins.forEach((pin) => pin.classList.toggle('is-active', pin.dataset.hall === key));
  const shortestAngle = (a, b) => ((b - a + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
  const visit = (key) => {
    const work = works.find((item) => item.key === key); if (!work) return;
    if (!savedView) savedView = { position: camera.position.clone(), yaw, pitch };
    active = key; markPins(key); showCard(null);
    const targetYaw = work.side < 0 ? Math.PI / 2 : -Math.PI / 2;
    const targetPos = new THREE.Vector3(work.side * 3.65, 1.65, work.z + 1.1);
    tween = { from: camera.position.clone(), to: targetPos, fromYaw: yaw, yawDelta: shortestAngle(yaw, targetYaw), fromPitch: pitch, toPitch: 0, time: 0, duration: reducedMotion ? 1 : 1000, onDone: () => showCard(key) };
    invalidate();
  };
  const close = () => {
    showCard(null); markPins(null); active = null;
    if (savedView) {
      tween = { from: camera.position.clone(), to: savedView.position, fromYaw: yaw, yawDelta: shortestAngle(yaw, savedView.yaw), fromPitch: pitch, toPitch: savedView.pitch, time: 0, duration: reducedMotion ? 1 : 850, onDone: () => { savedView = null; } };
    }
    invalidate();
  };
  const reset = () => {
    showCard(null); markPins(null); active = null; savedView = null;
    tween = { from: camera.position.clone(), to: initial.position.clone(), fromYaw: yaw, yawDelta: shortestAngle(yaw, initial.yaw), fromPitch: pitch, toPitch: initial.pitch, time: 0, duration: reducedMotion ? 1 : 1000, onDone: () => {} };
    invalidate();
  };
  pins.forEach((pin) => pin.addEventListener('click', (event) => { event.preventDefault(); visit(pin.dataset.hall); }));
  cards.addEventListener('click', (event) => { if (event.target.closest('[data-close]')) close(); });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && cards.classList.contains('has-card')) close();
    if (event.key === 'ArrowLeft') { yaw += .08; aim(); invalidate(); }
    if (event.key === 'ArrowRight') { yaw -= .08; aim(); invalidate(); }
  });
  root.querySelector('[data-reset]').addEventListener('click', reset);
  root.querySelector('[data-zoom-in]').addEventListener('click', () => { camera.fov = Math.max(38, camera.fov - 5); camera.updateProjectionMatrix(); invalidate(); });
  root.querySelector('[data-zoom-out]').addEventListener('click', () => { camera.fov = Math.min(72, camera.fov + 5); camera.updateProjectionMatrix(); invalidate(); });

  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  const cast = (event) => {
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.set(((event.clientX - rect.left) / rect.width) * 2 - 1, -((event.clientY - rect.top) / rect.height) * 2 + 1);
    raycaster.setFromCamera(pointer, camera);
    return raycaster.intersectObjects(artMeshes, false)[0]?.object.userData.work || null;
  };
  let down = null;
  renderer.domElement.addEventListener('pointerdown', (event) => {
    down = { x: event.clientX, y: event.clientY, originX: event.clientX, originY: event.clientY, moved: false };
    renderer.domElement.setPointerCapture(event.pointerId);
  });
  renderer.domElement.addEventListener('pointermove', (event) => {
    if (!down) return;
    const dx = event.clientX - down.x, dy = event.clientY - down.y;
    if (Math.hypot(event.clientX - down.originX, event.clientY - down.originY) >= 6) down.moved = true;
    down.x = event.clientX; down.y = event.clientY;
    yaw -= dx * .0042;
    pitch = THREE.MathUtils.clamp(pitch - dy * .0032, -.45, .42);
    aim(); invalidate();
  });
  renderer.domElement.addEventListener('pointerup', (event) => {
    if (!down) return;
    const moved = down.moved || Math.hypot(event.clientX - down.originX, event.clientY - down.originY) >= 6;
    down = null;
    if (!moved) { const key = cast(event); if (key) visit(key); }
  });
  renderer.domElement.addEventListener('pointercancel', () => { down = null; });
  renderer.domElement.addEventListener('wheel', (event) => {
    if (!event.ctrlKey) event.stopPropagation();
  }, { capture: true });

  const projected = new THREE.Vector3();
  const placePins = () => {
    for (const pin of pins) {
      const pos = labelPositions.get(pin.dataset.hall);
      projected.copy(pos).project(camera);
      const visible = projected.z < 1 && Math.abs(projected.x) < 1.15 && Math.abs(projected.y) < 1.15;
      pin.hidden = !visible;
      if (visible) { pin.style.left = `${(projected.x + 1) * 50}%`; pin.style.top = `${(1 - projected.y) * 50}%`; }
    }
  };
  const resize = () => {
    const w = viewport.clientWidth, h = viewport.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); invalidate();
  };
  new ResizeObserver(resize).observe(viewport);
  new IntersectionObserver((entries) => { visible = entries[0].isIntersecting; if (visible) invalidate(); }).observe(viewport);
  let visible = true;
  let last = performance.now();
  const ease = (t) => t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
  const tick = (now) => {
    requestAnimationFrame(tick);
    const delta = Math.min(64, now - last); last = now;
    if (!visible || document.hidden) return;
    if (tween) {
      tween.time += delta;
      const k = ease(Math.min(1, tween.time / tween.duration));
      camera.position.lerpVectors(tween.from, tween.to, k);
      yaw = tween.fromYaw + tween.yawDelta * k;
      pitch = tween.fromPitch + (tween.toPitch - tween.fromPitch) * k;
      aim();
      if (k >= 1) { const done = tween.onDone; tween = null; done(); }
      dirty = true;
    }
    if (!dirty) return;
    dirty = false;
    renderer.render(scene, camera);
    placePins();
  };
  root.hidden = false;
  resize();
  requestAnimationFrame(tick);
  root.classList.add('is-ready');
  window.__expo3d = { camera, visit, reset };
}
