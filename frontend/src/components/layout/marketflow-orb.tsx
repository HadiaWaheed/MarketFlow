import { Canvas, useFrame } from '@react-three/fiber'
import { Float } from '@react-three/drei'
import { useRef } from 'react'
import type { Group } from 'three'

function MarketingScene() {
  const group = useRef<Group>(null)

  useFrame((state) => {
    if (!group.current) return
    group.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.22) * 0.08
  })

  return (
    <Float speed={1.1} rotationIntensity={0.12} floatIntensity={0.28}>
      <group ref={group} rotation={[0.08, -0.32, 0]} position={[0, -0.12, 0]}>
        <mesh position={[-1.25, 0.55, 0]} rotation={[0, 0.18, 0]}>
          <boxGeometry args={[1.05, 0.68, 0.08]} />
          <meshStandardMaterial color="#F5F3EE" roughness={0.38} metalness={0.04} />
        </mesh>
        <mesh position={[1.08, 0.72, -0.18]} rotation={[0, -0.12, 0]}>
          <boxGeometry args={[0.9, 1.08, 0.08]} />
          <meshStandardMaterial color="#167C80" roughness={0.32} metalness={0.12} />
        </mesh>
        <mesh position={[0.52, -0.58, 0.28]}>
          <boxGeometry args={[0.34, 0.42, 0.08]} />
          <meshStandardMaterial color="#D7A66A" roughness={0.38} />
        </mesh>
        <mesh position={[0.9, -0.3, 0.22]}>
          <boxGeometry args={[0.34, 0.78, 0.08]} />
          <meshStandardMaterial color="#167C80" roughness={0.38} />
        </mesh>
        <mesh position={[1.28, -0.12, 0.16]}>
          <boxGeometry args={[0.34, 1.16, 0.08]} />
          <meshStandardMaterial color="#142B3B" roughness={0.32} />
        </mesh>
        <mesh position={[-0.72, -0.52, 0.18]} rotation={[0, 0.05, -0.08]}>
          <boxGeometry args={[0.82, 0.5, 0.08]} />
          <meshStandardMaterial color="#FFFFFF" roughness={0.35} />
        </mesh>
      </group>
    </Float>
  )
}

export function MarketFlowOrb() {
  return (
    <div className="orb-canvas" aria-label="Marketing growth workflow visual">
      <Canvas camera={{ position: [0, 0, 5], fov: 38 }} dpr={[1, 1.5]}>
        <ambientLight intensity={1.15} />
        <directionalLight position={[3, 4, 5]} intensity={1.4} color="#F5F3EE" />
        <pointLight position={[-3, -2, 3]} intensity={4} color="#D7A66A" />
        <MarketingScene />
      </Canvas>
    </div>
  )
}
