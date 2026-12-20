import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('stage'), antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100); camera.position.z = 16;

const gold = new THREE.MeshStandardMaterial({ color: '#c9a76a', metalness: 1, roughness: 0.22 });
const steel = new THREE.MeshStandardMaterial({ color: '#d9dbe0', metalness: 1, roughness: 0.3 });
const leather = new THREE.MeshStandardMaterial({ color: '#5a3a22', roughness: 0.75 });
const flat = (r, h, m) => { const x = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 96), m); x.rotation.x = Math.PI / 2; return x; };

function dialTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d');
  const grd = g.createRadialGradient(512, 420, 40, 512, 512, 520); grd.addColorStop(0, '#1f3a4d'); grd.addColorStop(1, '#0c1720');
  g.fillStyle = grd; g.fillRect(0, 0, 1024, 1024); g.translate(512, 512);
  for (let i = 0; i < 60; i++) { g.save(); g.rotate(i * Math.PI / 30); g.fillStyle = i % 5 ? '#8b98a5' : '#e6d3a8'; g.fillRect(i % 5 ? -2 : -7, -470, i % 5 ? 4 : 14, i % 5 ? 26 : 72); g.restore(); }
  g.fillStyle = '#e6d3a8'; g.textAlign = 'center'; g.font = '44px Georgia'; g.fillText('M E R I D I A N', 0, -200); g.font = '30px Georgia'; g.fillText('AUTOMATIC', 0, 230);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const watch = new THREE.Group();
const caseBack = flat(2.55, 0.55, steel);
const lug = new THREE.Group();
for (const s of [-1, 1]) {
  for (let i = 0; i < 6; i++) { const link = new THREE.Mesh(new RoundedBoxGeometry(2.3 - i * 0.06, 0.62, 0.28, 3, 0.1), leather); link.position.set(0, s * (2.75 + i * 0.62), -0.08 * i * i * 0.6); link.rotation.x = -s * i * 0.11; lug.add(link); }
  for (const x of [-1.25, 1.25]) { const l = new THREE.Mesh(new RoundedBoxGeometry(0.32, 1.1, 0.4, 3, 0.12), steel); l.position.set(x, s * 2.55, 0); lug.add(l); }
}
const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.45, 32), gold); crown.rotation.z = Math.PI / 2; crown.position.x = 2.75;
const dial = new THREE.Mesh(new THREE.CircleGeometry(2.3, 96), new THREE.MeshStandardMaterial({ map: dialTexture(), roughness: 0.5, metalness: 0.2 }));
const hands = new THREE.Group();
const hand = (len, w, m, z) => { const p = new THREE.Group(); const b = new THREE.Mesh(new RoundedBoxGeometry(w, len, 0.04, 2, 0.02), m); b.position.y = len / 2 - 0.22; p.add(b); p.position.z = z; hands.add(p); return p; };
const hh = hand(1.35, 0.14, gold, 0.02), mm = hand(2.05, 0.1, gold, 0.09), ss = hand(2.2, 0.035, new THREE.MeshStandardMaterial({ color: '#e4573d' }), 0.16);
hands.add(flat(0.14, 0.28, gold));
const bezel = new THREE.Mesh(new THREE.TorusGeometry(2.45, 0.19, 32, 128), gold);
const glass = flat(2.3, 0.06, new THREE.MeshPhysicalMaterial({ transparent: true, opacity: 0.12, roughness: 0, metalness: 0, clearcoat: 1 }));
watch.add(caseBack, lug, crown, dial, hands, bezel, glass); scene.add(watch);
document.getElementById('buy').onclick = e => { e.target.textContent = 'Reserved ✓'; };

function resize() { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); const w = innerWidth > 700; watch.position.set(w ? 2.7 : 0, w ? 0 : 2.1, 0); watch.scale.setScalar(w ? 0.92 : 0.42); }
addEventListener('resize', resize); resize();
let open = 1.3, px = 0, py = 0;
addEventListener('pointermove', e => { px = e.clientX / innerWidth - 0.5; py = e.clientY / innerHeight - 0.5; });
renderer.setAnimationLoop(t => {
  const p = scrollY / Math.max(1, document.body.scrollHeight - innerHeight);
  open += (Math.sin(Math.min(1, p * 1.15) * Math.PI) - open) * 0.035;
  caseBack.position.z = -0.3 - open * 1.6; dial.position.z = 0.02 + open * 0.2; hands.position.z = 0.12 + open * 1.4; bezel.position.z = 0.12 + open * 2.5; glass.position.z = 0.34 + open * 3.6;
  watch.rotation.y = -0.45 - open * 0.55 + Math.sin(t / 2600) * 0.08; watch.rotation.x = -0.12 + py * 0.25; watch.rotation.y += px * 0.4;
  const d = new Date(), s = d.getSeconds() + d.getMilliseconds() / 1000, m = d.getMinutes() + s / 60, h = d.getHours() % 12 + m / 60;
  ss.rotation.z = -s * Math.PI / 30; mm.rotation.z = -m * Math.PI / 30; hh.rotation.z = -h * Math.PI / 6;
  renderer.render(scene, camera);
});
