import { useLayoutEffect, useMemo, useRef } from "react";
import { useFrame, useThree } from "@react-three/fiber";
import { Grid, OrbitControls, RoundedBox } from "@react-three/drei";
import { CubicBezierCurve3, DoubleSide, MathUtils, Spherical, Vector3 } from "three";

// Positions are schematic. The focus point follows the same offset as the mesh.
const parts = {
  nozzle: { at: [0, 0.08, 0.62], apart: [0, -0.66, 0.36], view: [0.6, -0.35, 1], span: 0.83, color: "#d39a48" },
  hotend: { at: [0, 0.4, 0.62], apart: [0, -0.25, 0.28], view: [0.45, -0.16, 1], span: 1.04, color: "#aab8bb" },
  extruder: { at: [0, 1.04, 0.57], apart: [0, 0.48, -0.15], view: [1, 0.56, 0.7], span: 1.58, color: "#53636f" },
  thermistor: { at: [-0.24, 0.32, 0.70], apart: [-0.66, -0.25, 0.39], view: [-1, -0.06, 0.76], span: 0.66, color: "#e3bf82" },
  heating_element: { at: [0.22, 0.32, 0.68], apart: [0.68, -0.25, 0.38], view: [1, -0.1, 0.8], span: 0.76, color: "#a96c50" },
  build_plate: { at: [0, -1.18, 0], apart: [0, -0.25, 0.95], view: [0.38, 1.2, 1], span: 5.25, color: "#697276" },
  cooling_fan: { at: [0, 0.98, 0.99], apart: [0, 0.15, 0.88], view: [0.25, 0.12, 1], span: 1.23, color: "#4c5961" },
  belts: { at: [1.67, 1.52, 0], apart: [0, 0.54, 0], view: [1, 0.95, 0.48], span: 3.75, color: "#455158" },
  filament_sensor: { at: [1.36, 1.63, -1.68], apart: [0.48, 0.45, -0.36], view: [-0.45, 0.65, 1], span: 1.04, color: "#53616a" },
  mainboard: { at: [-1.12, -1.64, -1.44], apart: [-0.93, 0.26, -0.77], view: [-0.38, 0.54, -1], span: 1.6, color: "#24735f" },
};
const stateColors = { suspected: "#e6934a", needs_inspection: "#7dbaf2", user_checked: "#8fca9e" };
const fullView = [6, 4.1, 7.5];
const iron = "#39464d", silver = "#b7c6ce", rubber = "#20292f";
const halfPi = Math.PI / 2;

function partPosition(id, exploded) {
  const { at, apart } = parts[id];
  return at.map((value, i) => value + (exploded ? apart[i] : 0));
}

function CameraRig({ request, exploded }) {
  const controls = useRef(null);
  const flight = useRef(null);
  const camera = useThree(s => s.camera);
  const size = useThree(s => s.size);
  const invalidate = useThree(s => s.invalidate);
  useLayoutEffect(() => {
    const orbit = controls.current;
    if (!orbit) return;
    const id = request?.id;
    const target = id ? new Vector3(...partPosition(id, exploded)) : new Vector3();
    const aspect = size.width / Math.max(size.height, 1);
    const fit = Math.max(1, 1 / Math.max(0.25, aspect));
    const offset = id
      ? new Vector3(...parts[id].view).normalize().multiplyScalar(parts[id].span * fit / (2 * Math.tan(MathUtils.degToRad(camera.fov / 2))))
      : new Vector3(...fullView).multiplyScalar(fit);
    const end = new Spherical().setFromVector3(offset);
    const start = new Spherical().setFromVector3(camera.position.clone().sub(orbit.target));
    // Take the short arc when crossing the seam behind the printer.
    end.theta = start.theta + Math.atan2(Math.sin(end.theta - start.theta), Math.cos(end.theta - start.theta));
    if (!request || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      flight.current = null;
      orbit.target.copy(target);
      camera.position.copy(target).add(offset);
      orbit.update();
    } else {
      flight.current = { start, end, from: orbit.target.clone(), target, elapsed: 0, polar: new Spherical() };
    }
    invalidate();
  }, [request, exploded, camera, size.width, size.height, invalidate]);
  useFrame((_, delta) => {
    const f = flight.current;
    if (!f) return;
    f.elapsed += Math.min(delta, 0.08);
    const t = Math.min(1, f.elapsed / 0.62);
    const eased = t * t * (3 - 2 * t);
    f.polar.set(MathUtils.lerp(f.start.radius, f.end.radius, eased), MathUtils.lerp(f.start.phi, f.end.phi, eased), MathUtils.lerp(f.start.theta, f.end.theta, eased));
    const orbit = controls.current;
    orbit.target.lerpVectors(f.from, f.target, eased);
    camera.position.setFromSpherical(f.polar).add(orbit.target);
    orbit.update();
    if (t < 1) invalidate();
    else flight.current = null;
  });
  return <OrbitControls ref={controls} enableDamping={false} minDistance={0.42} maxDistance={42} maxPolarAngle={Math.PI * 0.9} onStart={() => { flight.current = null; }} />;
}

function Block({ at, size, color, bevel = 0, ...props }) {
  const material = <meshStandardMaterial color={color} roughness={0.53} metalness={0.28} />;
  if (bevel) return <RoundedBox position={at} args={size} radius={bevel} smoothness={1} {...props}>{material}</RoundedBox>;
  return <mesh position={at} {...props}><boxGeometry args={size} />{material}</mesh>;
}

function Drum({ at, radius, height, color, sides = 20, rotation }) {
  return <mesh position={at} rotation={rotation}><cylinderGeometry args={[radius, radius, height, sides]} /><meshStandardMaterial color={color} metalness={0.48} roughness={0.42} /></mesh>;
}

function Cable({ points, radius, color }) {
  const curve = useMemo(() => new CubicBezierCurve3(...points.map(p => new Vector3(...p))), [points]);
  return <mesh><tubeGeometry args={[curve, 20, radius, 7, false]} /><meshStandardMaterial color={color} roughness={0.6} /></mesh>;
}
// Batch fine markings into one draw call rather than a mesh per stroke.
function Markings({ lines, color }) {
  const positions = useMemo(() => new Float32Array(lines.flat(2)), [lines]);
  return <lineSegments raycast={() => null}><bufferGeometry><bufferAttribute attach="attributes-position" args={[positions, 3]} /></bufferGeometry><lineBasicMaterial color={color} toneMapped={false} /></lineSegments>;
}
const plateLines = Array.from({ length: 9 }, (_, i) => (i - 4) * 0.32).flatMap(n => [
  [[n, 0.081, -1.38], [n, 0.081, 1.38]], [[-1.38, 0.081, n], [1.38, 0.081, n]],
]);
const boardLines = Array.from({ length: 7 }, (_, i) => {
  const y = -0.14 + 0.04 * i;
  return [[[-0.43, y, -0.036], [-0.28, y, -0.036]], [[-0.28, y, -0.036], [-0.19, y + 0.05, -0.036]], [[-0.19, y + 0.05, -0.036], [-0.08, y + 0.05, -0.036]]];
}).flat();
const sensorWire = [[-0.035, 0, 0], [-0.16, 0.05, 0], [-0.15, 0.2, -0.03], [-0.13, 0.35, -0.08]];
const heaterWire = [[0.07, 0, 0], [0.22, -0.04, 0], [0.21, 0.18, 0], [0.2, 0.35, -0.07]];
const tubePath = [[0, 1.41, 0.56], [0, 2.62, 0.42], [1.43, 2.38, -1.27], [1.36, 1.8, -1.68]];

function Chassis({ dark, exploded }) {
  const shell = dark ? "#47535b" : "#536673";
  return <>
    <Block at={[0, -2.04, 0]} size={[4.16, 0.31, 4.02]} color={shell} bevel={0.055} />
    {[-1, 1].map(x => <group key={x}>
      {[-1, 1].map(z => <group key={z}>
        <Block at={[x * 1.95, 0, z * 1.9]} size={[0.14, 4.03, 0.17]} color={shell} />
        <Block at={[x * 1.78, -2.23, z * 1.7]} size={[0.4, 0.12, 0.39]} color={rubber} bevel={0.035} />
      </group>)}
      <Block at={[x * 1.96, 2.02, 0]} size={[0.16, 0.19, 3.95]} color={shell} />
      <Block at={[0, 2.02, x * 1.9]} size={[4.07, 0.19, 0.17]} color={shell} />
      <mesh position={[x * 1.98, 0, 0]} rotation={[0, halfPi, 0]}><planeGeometry args={[3.68, 3.84]} /><meshStandardMaterial color="#a7c9dd" transparent opacity={0.06} depthWrite={false} side={DoubleSide} /></mesh>
      <Drum at={[x * 1.66, -0.27, 1.38]} radius={0.041} height={3.15} color={silver} />
      <Drum at={[0, 1.23 + x * 0.105, 0.58 - x * 0.1]} radius={0.048} height={3.58} rotation={[0, 0, halfPi]} color={silver} />
      <Block at={[x * 1.67, 1.30, 0.58]} size={[0.27, 0.31, 0.48]} color={iron} bevel={0.035} />
      <Block at={[-1.86, x * 1.24, 1.97]} size={[0.14, 0.28, 0.1]} color={rubber} bevel={0.025} />
    </group>)}
    <Block at={[1.69, 0.04, 1.99]} size={[0.095, 0.52, 0.11]} color={shell} bevel={0.035} />
    <group position={[1.26, -1.79, 2.08]} rotation={[-0.4, 0, 0]}>
      <Block size={[0.96, 0.55, 0.12]} color={rubber} bevel={0.055} />
      <Block at={[0, 0.005, 0.066]} size={[0.81, 0.4, 0.018]} color="#223b49" bevel={0.008} />
    </group>
    {!exploded && <Cable points={tubePath} radius={0.032} color="#cbd7d5" />}
  </>;
}

export default function PrinterScene({ selectedId, statuses, onSelect, exploded, request, dark }) {
  const color = id => id === selectedId ? "#f7ae63" : stateColors[statuses[id]] || parts[id].color;
  function part(id, children) {
    return <group position={partPosition(id, exploded)} onClick={event => {
      event.stopPropagation();
      if (event.delta <= 4) onSelect(id);
    }}>{children}</group>;
  }
  return <>
    <color attach="background" args={[dark ? "#161e21" : "#e3edf4"]} />
    <hemisphereLight args={["#f0f6ff", "#9b8980", 1.5]} />
    <directionalLight position={[4, 6, 5]} intensity={2.6} color="#fff0df" />
    <directionalLight position={[-3, 4, -3]} intensity={2.1} color="#afd9ff" />
    <Grid position={[0, -2.31, 0]} args={[12, 12]} cellSize={0.55} cellThickness={0.5} cellColor={dark ? "#344149" : "#adc5d5"} sectionSize={2.2} sectionThickness={0.7} sectionColor={dark ? "#50636a" : "#8fa9ba"} fadeDistance={12} infiniteGrid />
    <Chassis dark={dark} exploded={exploded} />
    {part("build_plate", <>
      <Block size={[3.18, 0.16, 3.13]} color={color("build_plate")} bevel={0.045} />
      <Markings lines={plateLines} color="#899598" />
      <Block at={[0, -0.19, 0]} size={[2.94, 0.2, 2.86]} color={iron} bevel={0.04} />
      <Block at={[0, 0.035, 1.58]} size={[0.53, 0.055, 0.16]} color={rubber} bevel={0.02} />
    </>)}
    {part("extruder", <>
      <Block size={[0.76, 0.63, 0.61]} bevel={0.075} color={color("extruder")} />
      <Drum at={[0, 0.34, 0]} radius={0.094} height={0.12} color={rubber} />
      <Drum at={[0.385, 0.035, 0]} radius={0.145} height={0.055} sides={14} color={color("extruder")} rotation={[0, 0, halfPi]} />
      {[-1, 0, 1].map(i => <Block key={i} at={[-0.385, 0.075 * i, 0]} size={[0.018, 0.022, 0.3]} color={rubber} />)}
    </>)}
    {part("hotend", <>
      <Drum radius={0.13} height={0.48} color={color("hotend")} />
      {[-0.02, 0.05, 0.12, 0.19, 0.26].map(y => <Drum key={y} at={[0, y, 0]} radius={0.2} height={0.041} color={color("hotend")} />)}
      <Block at={[0, -0.105, 0]} size={[0.39, 0.15, 0.34]} bevel={0.024} color={color("hotend")} />
    </>)}
    {part("nozzle", <>
      <Drum at={[0, 0.08, 0]} radius={0.112} height={0.13} color={color("nozzle")} sides={6} />
      <mesh rotation={[Math.PI, 0, 0]}><cylinderGeometry args={[0.015, 0.097, 0.155, 20]} /><meshStandardMaterial color={color("nozzle")} metalness={0.54} roughness={0.33} /></mesh>
    </>)}
    {part("cooling_fan", <>
      <Block size={[0.67, 0.64, 0.14]} color={color("cooling_fan")} bevel={0.06} />
      <Drum at={[0, 0, 0.077]} radius={0.256} height={0.027} color={rubber} rotation={[halfPi, 0, 0]} />
      {Array.from({ length: 9 }, (_, i) => <group key={i} rotation={[0, 0, i * Math.PI * 2 / 9]}>
        <mesh position={[0.048, 0.137, 0.099]} scale={[0.062, 0.108, 0.02]} rotation={[0, 0, -0.45]}><sphereGeometry args={[1, 12, 8]} /><meshStandardMaterial color="#829099" /></mesh>
      </group>)}
      <Drum at={[0, 0, 0.11]} radius={0.083} height={0.035} color={color("cooling_fan")} rotation={[halfPi, 0, 0]} />
      {[-1, 1].flatMap(x => [-1, 1].map(y => <Drum key={x + "/" + y} at={[x * 0.265, y * 0.25, 0.077]} radius={0.024} height={0.016} sides={6} color={silver} rotation={[halfPi, 0, 0]} />))}
    </>)}
    {part("thermistor", <>
      <Drum radius={0.052} height={0.14} rotation={[0, 0, halfPi]} color={color("thermistor")} />
      <Cable points={sensorWire} radius={0.018} color="#ece3c6" />
    </>)}
    {part("heating_element", <>
      <Drum radius={0.072} height={0.19} rotation={[0, 0, halfPi]} color={color("heating_element")} />
      <Cable points={heaterWire} radius={0.027} color="#b95139" />
    </>)}
    {part("belts", [0, -3.34].map(x => <group key={x}>
      {[-1, 1].map(side => <group key={side}>
        <Block at={[x + side * 0.085, 0, 0]} size={[0.035, 0.09, 3.18]} color={color("belts")} />
        <Drum at={[x, 0, side * 1.59]} radius={0.105} height={0.115} color={color("belts")} />
        <Drum at={[x, 0.061, side * 1.59]} radius={0.048} height={0.025} color={silver} sides={8} />
      </group>)}
    </group>))}
    {part("filament_sensor", <>
      <Block size={[0.39, 0.29, 0.34]} color={color("filament_sensor")} bevel={0.03} />
      <Drum at={[0, 0.16, 0]} radius={0.076} height={0.05} color={rubber} />
      <Block at={[0, 0.014, 0.182]} size={[0.17, 0.068, 0.034]} color="#cad7d2" />
    </>)}
    {part("mainboard", <>
      <Block size={[1.03, 0.51, 0.067]} color={color("mainboard")} bevel={0.017} />
      <Markings lines={boardLines} color="#b7ab6f" />
      <Block at={[0.04, -0.015, -0.057]} size={[0.22, 0.19, 0.049]} color={rubber} />
      {[-0.34, -0.13, 0.24, 0.4].map(x => <Block key={x} at={[x, 0.163, -0.07]} size={[0.125, 0.086, 0.085]} color="#ddd6bd" />)}
      {[-0.18, 0.21, 0.34].map(x => <Drum key={x} at={[x, -0.15, -0.071]} radius={0.042} height={0.085} color={silver} rotation={[halfPi, 0, 0]} />)}
    </>)}
    <CameraRig request={request} exploded={exploded} />
  </>;
}
