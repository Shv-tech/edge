export const FluidShaderMaterial = {
  uniforms: {
    uTime: { value: 0 },
    uMouse: { value: [0.5, 0.5] },
    uColor: { value: [0.1, 0.4, 1.0] } // Premium deep-tech blue
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uTime;
    uniform vec2 uMouse;
    uniform vec3 uColor;
    varying vec2 vUv;

    void main() {
      // Calculate distance from the spatial tracking coordinate
      float dist = length(vUv - uMouse);
      
      // Create a smooth, glowing dissipation effect
      float glow = exp(-dist * 10.0);
      
      // Add subtle time-based oscillation for organic feel
      glow += sin(uTime * 2.0 - dist * 20.0) * 0.1 * exp(-dist * 5.0);
      
      vec3 finalColor = uColor * glow;
      gl_FragColor = vec4(finalColor, glow); // Alpha channel tied to glow
    }
  `
};