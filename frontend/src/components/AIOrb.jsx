import { Canvas, useFrame } from '@react-three/fiber';
import { Environment, Float, MeshDistortMaterial } from '@react-three/drei';
import { motion } from 'framer-motion';
import { useRef } from 'react';

function Core({ speaking, active }) {
  const mesh = useRef();
  useFrame(({ clock }) => {
    if (!mesh.current) return;
    mesh.current.rotation.y = clock.elapsedTime * 0.45;
    mesh.current.scale.setScalar(speaking ? 1.08 + Math.sin(clock.elapsedTime * 8) * 0.04 : 1);
  });

  return (
    <Float speed={2.2} rotationIntensity={0.6} floatIntensity={0.7}>
      <mesh ref={mesh}>
        <sphereGeometry args={[1.55, 96, 96]} />
        <MeshDistortMaterial
          color={active ? '#00ffe1' : '#35d8ff'}
          emissive={active ? '#00ffd1' : '#0a5cff'}
          emissiveIntensity={1.8}
          roughness={0.18}
          metalness={0.82}
          distort={0.22}
          speed={2.2}
        />
      </mesh>
    </Float>
  );
}

export default function AIOrb({ active, speaking }) {
  return (
    <div className="relative h-[420px] w-[420px] max-w-[72vw]">
      {[0, 1, 2].map(index => (
        <motion.div
          key={index}
          className="absolute inset-0 rounded-full border border-cyanCore/30"
          animate={{ rotate: index % 2 ? -360 : 360, scale: active ? [1, 1.06, 1] : 1 }}
          transition={{ rotate: { duration: 12 + index * 5, repeat: Infinity, ease: 'linear' }, scale: { duration: 2, repeat: Infinity } }}
          style={{ inset: `${index * 28}px`, boxShadow: '0 0 28px rgba(53,216,255,.22)' }}
        />
      ))}
      <div className="absolute inset-8 rounded-full bg-cyanCore/10 blur-3xl" />
      <Canvas camera={{ position: [0, 0, 5], fov: 45 }}>
        <ambientLight intensity={0.45} />
        <pointLight position={[4, 5, 5]} intensity={3.2} color="#35d8ff" />
        <Core speaking={speaking} active={active} />
        <Environment preset="night" />
      </Canvas>
      <motion.div
        className="absolute left-1/2 top-1/2 h-20 w-20 -translate-x-1/2 -translate-y-1/2 rounded-full border border-white/30"
        animate={{ opacity: active ? [0.2, 0.85, 0.2] : 0.25, scale: active ? [0.85, 1.3, 0.85] : 1 }}
        transition={{ duration: 1.4, repeat: Infinity }}
      />
    </div>
  );
}
