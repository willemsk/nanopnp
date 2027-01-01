/**
 * nanopnp GUI-next v10 ("The Living Nanopore Monograph — v9.1 Blueprint") — WebGL2 3D Engine
 * - True 3D World-Plane GLSL Shader Clipping (replaces 2D gl.scissor!): orbit-proof A | B Split-Wipe
 *   at Cutaway, Oblique, Cis, and Trans angles, with dual-mesh FBO picking & dual DHFR force vectors
 * - Projected 2D leader line from 3D DHFR (0,0,z) to Right Linear Axial Spine bead
 * - Biopore | 3D Protein (v1.5) preview mode showcasing standalone 3D DHFR (1RX2) in open electrolyte
 * - Smoked Titanium Dark (#101114) & Warm Alabaster Daylight (#edeae3)
 */
(function (global) {
  "use strict";

  function mat4Perspective(fovy, aspect, near, far) {
    const f = 1.0 / Math.tan(fovy / 2), nf = 1 / (near - far);
    return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1, 0, 0, 2 * far * near * nf, 0]);
  }

  function mat4LookAt(eye, target, up) {
    let zx = eye[0] - target[0], zy = eye[1] - target[1], zz = eye[2] - target[2];
    const zl = Math.hypot(zx, zy, zz) || 1; zx /= zl; zy /= zl; zz /= zl;
    let xx = up[1] * zz - up[2] * zy, xy = up[2] * zx - up[0] * zz, xz = up[0] * zy - up[1] * zx;
    const xl = Math.hypot(xx, xy, xz) || 1; xx /= xl; xy /= xl; xz /= xl;
    const yx = zy * xz - zz * xy, yy = zz * xx - zx * xz, yz = zx * xy - zy * xx;
    return new Float32Array([
      xx, yx, zx, 0, xy, yy, zy, 0, xz, yz, zz, 0,
      -(xx * eye[0] + xy * eye[1] + xz * eye[2]),
      -(yx * eye[0] + yy * eye[1] + yz * eye[2]),
      -(zx * eye[0] + zy * eye[1] + zz * eye[2]), 1,
    ]);
  }

  function mat4Mul(a, b) {
    const out = new Float32Array(16);
    for (let c = 0; c < 4; c++) {
      for (let r = 0; r < 4; r++) {
        out[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
      }
    }
    return out;
  }

  function projectPoint(mvp, x, y, z, w, h) {
    const cx = mvp[0] * x + mvp[4] * y + mvp[8] * z + mvp[12];
    const cy = mvp[1] * x + mvp[5] * y + mvp[9] * z + mvp[13];
    const cz = mvp[2] * x + mvp[6] * y + mvp[10] * z + mvp[14];
    const cw = mvp[3] * x + mvp[7] * y + mvp[11] * z + mvp[15];
    if (cw <= 1e-5) return null;
    return { x: (cx / cw * 0.5 + 0.5) * w, y: (0.5 - cy / cw * 0.5) * h, depth: cz / cw };
  }

  const SURF_VS = `#version 300 es
    precision highp float;
    layout(location=0) in vec3 aPos;
    layout(location=1) in vec3 aNorm;
    layout(location=2) in vec3 aColor;
    layout(location=3) in float aAo;
    layout(location=4) in float aResid;

    uniform mat4 uViewProj;
    uniform vec3 uOffset;

    out vec3 vWorldPos;
    out vec3 vNormal;
    out vec3 vColor;
    out float vAo;
    out float vResid;

    void main() {
      vec3 wp = aPos + uOffset;
      vWorldPos = wp;
      vNormal = normalize(aNorm);
      vColor = aColor;
      vAo = aAo;
      vResid = aResid;
      gl_Position = uViewProj * vec4(wp, 1.0);
    }
  `;

  const SURF_FS = `#version 300 es
    precision highp float;
    in vec3 vWorldPos;
    in vec3 vNormal;
    in vec3 vColor;
    in float vAo;
    in float vResid;

    uniform vec3 uEyePos;
    uniform float uOpacity;
    uniform float uHoverResid;
    uniform float uLockedResid;
    uniform float uLockedZ;
    uniform float uLensActive;
    uniform float uRimWarm;
    uniform float uDim;
    uniform float uClipEnabled;
    uniform vec3 uClipOrigin;
    uniform vec3 uClipNormal;
    uniform float uClipSign;

    out vec4 fragColor;

    void main() {
      if (uClipEnabled > 0.5 && dot(vWorldPos - uClipOrigin, uClipNormal) * uClipSign < 0.0) {
        discard;
      }
      vec3 N = normalize(vNormal);
      if (!gl_FrontFacing) N = -N;
      vec3 V = normalize(uEyePos - vWorldPos);

      vec3 L1 = normalize(vec3(0.42, 0.78, 0.46));
      vec3 L2 = normalize(vec3(-0.68, 0.36, -0.24));
      vec3 L3 = normalize(vec3(0.0, -0.32, 0.92));

      float diff1 = max(dot(N, L1), 0.0);
      float diff2 = max(dot(N, L2), 0.0);
      float diff3 = max(dot(N, L3), 0.0);
      float hemi = 0.5 + 0.5 * N.z;
      vec3 ambient = mix(vec3(0.12, 0.12, 0.14), vec3(0.26, 0.27, 0.30), hemi);

      vec3 H1 = normalize(L1 + V);
      float spec = pow(max(dot(N, H1), 0.0), 30.0) * 0.19;
      float rim = pow(1.0 - max(dot(N, V), 0.0), 2.5) * (uRimWarm > 0.5 ? 0.38 : 0.24);

      float ao = clamp(vAo, 0.36, 1.0);
      vec3 rimCol = uRimWarm > 0.5 ? vec3(0.95, 0.68, 0.36) : vec3(0.72, 0.74, 0.78);

      bool isHover = uHoverResid > 0.5 && abs(vResid - uHoverResid) < 0.45;
      bool isLocked = uLockedResid > 0.5 && abs(vResid - uLockedResid) < 0.45;
      bool anyFocus = uHoverResid > 0.5 || uLockedResid > 0.5;

      vec3 lit = vColor * ao * (ambient + diff1 * 0.76 + diff2 * 0.26 + diff3 * 0.18)
               + vec3(spec) * ao
               + rimCol * rim * ao;

      float alpha = uOpacity;
      if (anyFocus && !isHover && !isLocked) lit *= 0.74;
      if (isHover) lit = mix(lit, vec3(0.96, 0.95, 0.92), 0.24) + vec3(0.45, 0.72, 0.95) * rim * 1.4;
      if (isLocked) lit = mix(lit, vec3(0.98, 0.80, 0.52), 0.28) + vec3(0.92, 0.65, 0.34) * rim * 1.5;

      if (uLensActive > 0.5) {
        float dz = abs(vWorldPos.z - uLockedZ);
        if (dz < 0.95) alpha = mix(0.24, uOpacity, smoothstep(0.55, 0.95, dz));
      }

      // Subtle bright hairline right on the 3D world-plane cut seam
      if (uClipEnabled > 0.5) {
        float dPlane = abs(dot(vWorldPos - uClipOrigin, uClipNormal));
        if (dPlane < 0.065) lit = mix(lit, vec3(0.93, 0.91, 0.86), 0.65);
      }

      lit *= (1.0 - clamp(uDim, 0.0, 0.82));
      fragColor = vec4(lit, alpha);
    }
  `;

  const PICK_VS = `#version 300 es
    precision highp float;
    layout(location=0) in vec3 aPos;
    layout(location=4) in float aResid;
    uniform mat4 uViewProj;
    uniform vec3 uOffset;
    uniform float uFixedId;
    out float vId;
    out vec3 vWorldPos;
    void main() {
      vec3 wp = aPos + uOffset;
      vWorldPos = wp;
      vId = uFixedId > 0.5 ? uFixedId : aResid;
      gl_Position = uViewProj * vec4(wp, 1.0);
    }
  `;

  const PICK_FS = `#version 300 es
    precision highp float;
    in float vId;
    in vec3 vWorldPos;
    uniform float uClipEnabled;
    uniform vec3 uClipOrigin;
    uniform vec3 uClipNormal;
    uniform float uClipSign;
    out vec4 fragColor;
    void main() {
      if (uClipEnabled > 0.5 && dot(vWorldPos - uClipOrigin, uClipNormal) * uClipSign < 0.0) {
        discard;
      }
      int id = int(floor(vId + 0.5));
      fragColor = vec4(float(id & 255) / 255.0, float((id >> 8) & 255) / 255.0, 0.0, 1.0);
    }
  `;

  const PLANE_VS = `#version 300 es
    precision highp float;
    layout(location=0) in vec3 aPos;
    layout(location=1) in vec2 aUv;
    uniform mat4 uViewProj;
    out vec2 vUv;
    out vec3 vWorldPos;
    void main() {
      vWorldPos = aPos;
      vUv = aUv;
      gl_Position = uViewProj * vec4(aPos, 1.0);
    }
  `;

  const PLANE_FS = `#version 300 es
    precision highp float;
    in vec2 vUv;
    in vec3 vWorldPos;
    uniform sampler2D uFieldTex;
    uniform float uAlpha;
    uniform float uClipEnabled;
    uniform vec3 uClipOrigin;
    uniform vec3 uClipNormal;
    uniform float uClipSign;
    out vec4 fragColor;
    void main() {
      if (uClipEnabled > 0.5 && dot(vWorldPos - uClipOrigin, uClipNormal) * uClipSign < 0.0) {
        discard;
      }
      vec4 tex = texture(uFieldTex, vUv);
      if (tex.a < 0.02) discard;
      fragColor = vec4(tex.rgb, tex.a * uAlpha);
    }
  `;

  const LINE_VS = `#version 300 es
    precision highp float;
    layout(location=0) in vec3 aPos;
    layout(location=1) in vec4 aColor;
    uniform mat4 uViewProj;
    uniform float uPointSize;
    out vec4 vColor;
    out vec3 vWorldPos;
    void main() {
      vWorldPos = aPos;
      vColor = aColor;
      gl_Position = uViewProj * vec4(aPos, 1.0);
      gl_PointSize = uPointSize;
    }
  `;

  const LINE_FS = `#version 300 es
    precision highp float;
    in vec4 vColor;
    in vec3 vWorldPos;
    uniform float uIsPoint;
    uniform float uClipEnabled;
    uniform vec3 uClipOrigin;
    uniform vec3 uClipNormal;
    uniform float uClipSign;
    out vec4 fragColor;
    void main() {
      if (uClipEnabled > 0.5 && dot(vWorldPos - uClipOrigin, uClipNormal) * uClipSign < 0.0) {
        discard;
      }
      if (uIsPoint > 0.5) {
        vec2 d = gl_PointCoord - vec2(0.5);
        float r2 = dot(d, d);
        if (r2 > 0.25) discard;
        fragColor = vec4(vColor.rgb * (1.0 - r2 * 1.4), vColor.a);
      } else {
        fragColor = vColor;
      }
    }
  `;

  function compileProgram(gl, vsSrc, fsSrc) {
    const comp = (type, src) => {
      const sh = gl.createShader(type);
      gl.shaderSource(sh, src); gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) throw new Error("Shader: " + gl.getShaderInfoLog(sh));
      return sh;
    };
    const p = gl.createProgram();
    gl.attachShader(p, comp(gl.VERTEX_SHADER, vsSrc));
    gl.attachShader(p, comp(gl.FRAGMENT_SHADER, fsSrc));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error("Link: " + gl.getProgramInfoLog(p));
    return p;
  }

  function buildLut(stops) {
    const lut = new Uint8ClampedArray(256 * 3);
    for (let i = 0; i < 256; i++) {
      const t = i / 255;
      let s0 = stops[0], s1 = stops[stops.length - 1];
      for (let k = 0; k < stops.length - 1; k++) {
        if (t >= stops[k][0] && t <= stops[k + 1][0]) { s0 = stops[k]; s1 = stops[k + 1]; break; }
      }
      const u = (t - s0[0]) / (s1[0] - s0[0] || 1);
      lut[i * 3 + 0] = Math.round(s0[1] + (s1[1] - s0[1]) * u);
      lut[i * 3 + 1] = Math.round(s0[2] + (s1[2] - s0[2]) * u);
      lut[i * 3 + 2] = Math.round(s0[3] + (s1[3] - s0[3]) * u);
    }
    return lut;
  }

  const LUTS = {
    phi: buildLut([[0, 212, 91, 82], [0.25, 134, 54, 52], [0.5, 22, 23, 28], [0.75, 46, 94, 152], [1, 74, 143, 231]]),
    c_na: buildLut([[0, 18, 22, 30], [0.25, 40, 72, 108], [0.5, 84, 124, 138], [0.75, 174, 158, 114], [1, 236, 206, 118]]),
    c_cl: buildLut([[0, 18, 22, 30], [0.25, 40, 72, 108], [0.5, 84, 124, 138], [0.75, 174, 158, 114], [1, 236, 206, 118]]),
    u_z: buildLut([[0, 62, 162, 164], [0.25, 34, 92, 98], [0.5, 22, 23, 28], [0.75, 154, 98, 52], [1, 226, 160, 79]]),
    delta: buildLut([[0, 212, 91, 82], [0.25, 148, 62, 58], [0.5, 24, 25, 30], [0.75, 52, 104, 164], [1, 74, 143, 231]]),
  };

  const DHFR_PICK_ID = 65000;

  function cpkColor(elem) {
    const e = String(elem || "C").toUpperCase();
    if (e.startsWith("O")) return [0.85, 0.36, 0.32, 1.0];
    if (e.startsWith("N")) return [0.32, 0.58, 0.92, 1.0];
    if (e.startsWith("S")) return [0.88, 0.76, 0.34, 1.0];
    return [0.74, 0.74, 0.76, 1.0];
  }

  class NanopnpSceneV10 {
    constructor(glCanvas, overlayCanvas, opts = {}) {
      this.glCanvas = glCanvas;
      this.overlayCanvas = overlayCanvas;
      this.octx = overlayCanvas.getContext("2d");
      this.onHoverResidue = opts.onHoverResidue || null;
      this.onClickResidue = opts.onClickResidue || null;
      this.onRightClickResidue = opts.onRightClickResidue || null;
      this.enableDragDHFR = opts.enableDragDHFR !== false;
      this.onDragDHFR = opts.onDragDHFR || null;
      this.theme = opts.theme || "dark";

      this.gl = glCanvas.getContext("webgl2", { antialias: true, alpha: true, preserveDrawingBuffer: true });
      if (!this.gl) throw new Error("WebGL2 unavailable");

      this.surfProg = compileProgram(this.gl, SURF_VS, SURF_FS);
      this.pickProg = compileProgram(this.gl, PICK_VS, PICK_FS);
      this.planeProg = compileProgram(this.gl, PLANE_VS, PLANE_FS);
      this.lineProg = compileProgram(this.gl, LINE_VS, LINE_FS);

      this.target = [-0.55, 0, 4.4];
      this.yaw = Math.PI / 2 + 0.12;
      this.pitch = 0.06;
      this.distance = 25.5;

      this.clyaRaw = null; this.dhfrRaw = null;
      this.clyaMeshA = null; this.clyaMeshB = null;
      this.dhfrMesh = null;
      this.planeVao = null;
      this.fieldTexA = this.gl.createTexture();
      this.fieldTexB = this.gl.createTexture();
      this.fieldTexDelta = this.gl.createTexture();
      this.dynVao = this.gl.createVertexArray();
      this.dynVbo = this.gl.createBuffer();

      this.pickFbo = this.gl.createFramebuffer();
      this.pickTex = this.gl.createTexture();
      this.pickDepth = this.gl.createRenderbuffer();
      this.pickW = 0; this.pickH = 0; this._pickDirty = true;

      // State
      this.bundle = null; this.residues = null;
      this.runA = null; this.runB = null;
      this.variantId = "WT";
      this.compareVariantId = null;
      this.splitMode = "off"; // "off" | "wipe" | "delta"
      this.wipeRatio = 0.5;
      this.blinkState = "off";
      this.analyteCompare = false;
      this.domainMode = "biopore"; // "biopore" | "protein3d"
      this.spineBeadScreenPos = null; // {x, y} for 2D leader line

      this.surfaceStyle = opts.surfaceStyle || "studio";
      this.fieldKey = "phi";
      this.fieldOpacity = 0.72;
      this.showAnalyte = true;
      this.dhfrZ = 7.6;
      this.hoverResid = 0;
      this.lockedResid = 0;
      this.lockedZ = 0;
      this.lensAtoms = []; this.lensBonds = []; this.lensContacts = [];
      this.forceData = null;
      this.forceDataB = null;
      this.annotations = [];
      this.altMode = false;
      this.showDebye = true;
      this.lambdaD_nm = 0.78;
      this.ghosts = [];

      this.landscapeOpen = false;
      this._landscapeBlend = 0.0;
      this.lastRange = [-100, 100];
      this.lastDeltaRange = [-40, 40];
      this.tracersA = [];
      this.tracersB = [];
      this.tracerConfig = { water: true, na: true, cl: true };

      this._running = false;
      this._lastTime = performance.now();
      this._lastViewProj = null;
      this._bindInteraction();
    }

    _clipOriginX() {
      // At wipeRatio = 0.5, clip plane sits exactly at world X = 0.0 (r = 0!)
      return (0.5 - this.wipeRatio) * 10.0;
    }

    _setClipUniforms(prog, enabled, sign) {
      const gl = this.gl;
      gl.uniform1f(gl.getUniformLocation(prog, "uClipEnabled"), enabled ? 1.0 : 0.0);
      if (enabled) {
        gl.uniform3f(gl.getUniformLocation(prog, "uClipOrigin"), this._clipOriginX(), 0.0, 0.0);
        gl.uniform3f(gl.getUniformLocation(prog, "uClipNormal"), 1.0, 0.0, 0.0);
        gl.uniform1f(gl.getUniformLocation(prog, "uClipSign"), sign);
      }
    }

    setDomainMode(mode) {
      this.domainMode = mode;
      if (mode === "protein3d") {
        this.target = [-0.25, 0, this.dhfrZ];
        this.distance = 10.8;
        this.yaw = Math.PI / 2 + 0.36;
        this.pitch = 0.22;
      } else {
        this.target = [-0.55, 0, 4.4];
        this.distance = 25.5;
        this.yaw = Math.PI / 2 + 0.12;
        this.pitch = 0.06;
      }
      this._pickDirty = true;
    }

    getColorbarMeta() {
      if (this.domainMode === "protein3d") {
        return { label: "1RX2 · APBS", min: "−5 kT/e", max: "+5 kT/e", gradient: "linear-gradient(90deg, #d45b52, #b8b4aa, #4a8fe7)" };
      }
      if (this.splitMode === "delta" && this.runB) {
        const [vmin, vmax] = this.lastDeltaRange;
        const fmt = (v) => (v > 0 ? "+" : "") + v.toFixed(Math.abs(v) >= 10 ? 0 : 2);
        const lbl = this.fieldKey === "phi" ? "Δφ (mV)" : this.fieldKey === "u_z" ? "Δu_z (mm/s)" : "Δc (M)";
        return { label: `${lbl} · B−A`, min: fmt(vmin), max: fmt(vmax), gradient: "linear-gradient(90deg, #d45b52, #18191e, #4a8fe7)" };
      }
      if (this.surfaceStyle === "eof") return { label: "∂EOF/∂q", min: "0%", max: "100%", gradient: "linear-gradient(90deg, #3c3e45, #e2a04f)" };
      if (this.surfaceStyle === "risk") return { label: "2WCD Contacts", min: "0", max: "≥2 <4Å", gradient: "linear-gradient(90deg, #5ea98b, #4a4c54, #d45b52)" };
      const [vmin, vmax] = this.lastRange;
      const fmt = (v) => (v > 0 ? "+" : "") + v.toFixed(Math.abs(v) >= 10 ? 0 : 2);
      const lockedTag = this.splitMode === "wipe" && this.runB ? " · 3D Split" : "";
      if (this.fieldKey === "phi") return { label: `φ (mV)${lockedTag}`, min: fmt(vmin), max: fmt(vmax), gradient: "linear-gradient(90deg, #d45b52, #16171c, #4a8fe7)" };
      if (this.fieldKey === "u_z") return { label: `u_z (mm/s)${lockedTag}`, min: fmt(vmin), max: fmt(vmax), gradient: "linear-gradient(90deg, #3ea2a4, #16171c, #e2a04f)" };
      return { label: (this.fieldKey === "c_na" ? "c(Na⁺)" : "c(Cl⁻)") + ` M${lockedTag}`, min: vmin.toFixed(2), max: vmax.toFixed(2), gradient: "linear-gradient(90deg, #12161e, #547c8a, #ecce76)" };
    }

    _bindInteraction() {
      let down = false, moved = false, draggingDhfr = false, lx = 0, ly = 0;
      this.glCanvas.addEventListener("contextmenu", (e) => {
        e.preventDefault();
        if (this.domainMode === "protein3d") return;
        const picked = this.pickAtClient(e.clientX, e.clientY);
        if (picked && picked !== DHFR_PICK_ID && this.onRightClickResidue) this.onRightClickResidue(picked, e.clientX, e.clientY);
      });
      this.glCanvas.addEventListener("mousedown", (e) => {
        if (e.button === 2) return;
        down = true; moved = false; lx = e.clientX; ly = e.clientY;
        if (this.domainMode === "biopore" && this.enableDragDHFR && this.pickAtClient(e.clientX, e.clientY) === DHFR_PICK_ID) {
          draggingDhfr = true;
          this.glCanvas.style.cursor = "ns-resize";
        }
      });
      window.addEventListener("mouseup", (e) => {
        if (draggingDhfr) { draggingDhfr = false; this.glCanvas.style.cursor = "grab"; down = false; this._pickDirty = true; return; }
        if (down && !moved && e.target === this.glCanvas && this.domainMode === "biopore") {
          const picked = this.pickAtClient(e.clientX, e.clientY);
          if (picked !== DHFR_PICK_ID) {
            if (e.shiftKey && picked && this.onRightClickResidue) this.onRightClickResidue(picked, e.clientX, e.clientY);
            else if (this.onClickResidue) this.onClickResidue(picked, e.clientX, e.clientY);
          }
        }
        down = false;
      });
      window.addEventListener("mousemove", (e) => {
        if (draggingDhfr) {
          const dy = e.clientY - ly; ly = e.clientY;
          this.dhfrZ = Math.round(Math.max(3.2, Math.min(11.8, this.dhfrZ - dy * 0.032)) * 10) / 10;
          this._pickDirty = true;
          if (this.onDragDHFR) this.onDragDHFR(this.dhfrZ);
          return;
        }
        if (down) {
          const dx = e.clientX - lx, dy = e.clientY - ly;
          if (Math.hypot(dx, dy) > 2) moved = true;
          lx = e.clientX; ly = e.clientY;
          this.yaw -= dx * 0.007;
          this.pitch = Math.max(-1.38, Math.min(1.38, this.pitch + dy * 0.007));
          this._pickDirty = true;
          return;
        }
        if (e.target === this.glCanvas && this.domainMode === "biopore") {
          const picked = this.pickAtClient(e.clientX, e.clientY);
          if (this.enableDragDHFR && picked === DHFR_PICK_ID) {
            this.glCanvas.style.cursor = "ns-resize"; this.hoverResid = 0; return;
          }
          this.glCanvas.style.cursor = "grab";
          if (picked !== this.hoverResid) this.hoverResid = picked;
          if (this.onHoverResidue) {
            const rect = this.glCanvas.getBoundingClientRect();
            this.onHoverResidue(picked, e.clientX - rect.left, e.clientY - rect.top);
          }
        }
      });
      this.glCanvas.addEventListener("wheel", (e) => {
        e.preventDefault();
        const minD = this.domainMode === "protein3d" ? 6 : 13;
        this.distance = Math.max(minD, Math.min(44, this.distance * (1 + e.deltaY * 0.001)));
        this._pickDirty = true;
      }, { passive: false });
    }

    setCameraPreset(name) {
      if (this.domainMode === "protein3d") {
        if (name === "cutaway") { this.yaw = Math.PI / 2; this.pitch = 0.05; this.distance = 10.5; }
        else if (name === "oblique") { this.yaw = Math.PI / 2 + 0.55; this.pitch = 0.28; this.distance = 11.2; }
        else if (name === "cis") { this.yaw = Math.PI / 2; this.pitch = 1.2; this.distance = 10.8; }
        else if (name === "trans") { this.yaw = Math.PI / 2; this.pitch = -1.2; this.distance = 10.8; }
      } else {
        if (name === "cutaway") { this.yaw = Math.PI / 2; this.pitch = 0.04; this.distance = 25.5; }
        else if (name === "oblique") { this.yaw = Math.PI / 2 + 0.45; this.pitch = 0.24; this.distance = 26.2; }
        else if (name === "cis") { this.yaw = Math.PI / 2; this.pitch = 1.24; this.distance = 24.5; }
        else if (name === "trans") { this.yaw = Math.PI / 2; this.pitch = -1.24; this.distance = 24.5; }
      }
      this._pickDirty = true;
    }

    _computeVertexColors(mesh, isAnalyte, variantIdOverride) {
      const nv = mesh.positions.length / 3;
      const out = new Float32Array(nv * 3);
      const qArr = mesh.chargeApbs, isCap = mesh.isCap, resArr = mesh.resid;
      const style = this.surfaceStyle;
      const vid = variantIdOverride || this.variantId;
      const isLight = this.theme === "light";

      for (let i = 0; i < nv; i++) {
        if (!isAnalyte && isCap && isCap[i] > 0.5) {
          out[i * 3] = isLight ? 0.50 : 0.17; out[i * 3 + 1] = isLight ? 0.49 : 0.18; out[i * 3 + 2] = isLight ? 0.47 : 0.20; continue;
        }
        const rid = Math.round(resArr ? resArr[i] : 0);

        if (isAnalyte) {
          if (style === "studio" && this.domainMode === "biopore") {
            out[i * 3] = isLight ? 0.78 : 0.88; out[i * 3 + 1] = isLight ? 0.48 : 0.62; out[i * 3 + 2] = isLight ? 0.20 : 0.30;
          } else {
            const q = qArr ? Math.max(-1, Math.min(1, qArr[i])) : 0;
            const bR = 0.72, bG = 0.69, bB = 0.64;
            if (q < 0) { const t = Math.pow(-q, 0.72); out[i * 3] = bR * (1 - t) + 0.83 * t; out[i * 3 + 1] = bG * (1 - t) + 0.34 * t; out[i * 3 + 2] = bB * (1 - t) + 0.30 * t; }
            else { const t = Math.pow(q, 0.72); out[i * 3] = bR * (1 - t) + 0.28 * t; out[i * 3 + 1] = bG * (1 - t) + 0.54 * t; out[i * 3 + 2] = bB * (1 - t) + 0.88 * t; }
          }
          continue;
        }

        if (style === "studio") {
          let r = isLight ? 0.73 : 0.38, g = isLight ? 0.71 : 0.39, b = isLight ? 0.68 : 0.42;
          if ((vid === "E18Q" || vid === "E11Q_E18Q") && rid === 18) { r = 0.82; g = 0.80; b = 0.76; }
          else if (vid === "E18K" && rid === 18) { r = 0.29; g = 0.56; b = 0.90; }
          else if ((vid === "E11Q" || vid === "E11Q_E18Q") && rid === 11) { r = 0.82; g = 0.80; b = 0.76; }
          else if (vid === "WT_pH5" && rid === 292) { r = 0.32; g = 0.58; b = 0.90; }
          out[i * 3] = r; out[i * 3 + 1] = g; out[i * 3 + 2] = b; continue;
        }
        if (style === "eof") {
          const info = this.residues ? this.residues.get(rid) : null;
          const s = info ? Math.min(1, Math.max(0, info.dEOF_dq ?? 0)) : 0;
          out[i * 3] = 0.26 + s * 0.64; out[i * 3 + 1] = 0.27 + s * 0.38; out[i * 3 + 2] = 0.30 - s * 0.08; continue;
        }
        if (style === "risk") {
          const info = this.residues ? this.residues.get(rid) : null;
          const rsk = info ? Math.min(1, Math.max(0, info.interface_risk ?? 0)) : 0;
          if (info && info.lumen_facing && rsk < 0.3) { out[i * 3] = 0.36; out[i * 3 + 1] = 0.64; out[i * 3 + 2] = 0.52; }
          else if (rsk >= 0.3) { out[i * 3] = 0.40 + rsk * 0.46; out[i * 3 + 1] = 0.28 - rsk * 0.08; out[i * 3 + 2] = 0.28 - rsk * 0.08; }
          else { out[i * 3] = 0.30; out[i * 3 + 1] = 0.31; out[i * 3 + 2] = 0.34; }
          continue;
        }

        let q = qArr ? Math.max(-1, Math.min(1, qArr[i])) : 0;
        if ((vid === "E18Q" || vid === "E11Q_E18Q") && rid === 18) q = 0.0;
        if (vid === "E18K" && rid === 18) q = 0.95;
        if ((vid === "E11Q" || vid === "E11Q_E18Q") && rid === 11) q = 0.0;
        if (vid === "WT_pH5" && rid === 292) q = 0.92;
        const bR = isLight ? 0.72 : 0.60, bG = isLight ? 0.70 : 0.61, bB = isLight ? 0.67 : 0.64;
        if (q < 0) { const t = Math.pow(-q, 0.72); out[i * 3] = bR * (1 - t) + 0.83 * t; out[i * 3 + 1] = bG * (1 - t) + 0.35 * t; out[i * 3 + 2] = bB * (1 - t) + 0.32 * t; }
        else { const t = Math.pow(q, 0.72); out[i * 3] = bR * (1 - t) + 0.29 * t; out[i * 3 + 1] = bG * (1 - t) + 0.56 * t; out[i * 3 + 2] = bB * (1 - t) + 0.90 * t; }
      }
      return out;
    }

    _uploadMesh(raw, isAnalyte, vidOverride) {
      const gl = this.gl;
      const vao = gl.createVertexArray();
      gl.bindVertexArray(vao);
      const bind = (loc, data, size, usage = gl.STATIC_DRAW) => {
        const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, usage);
        gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0); return b;
      };
      bind(0, raw.positions, 3);
      bind(1, raw.normals, 3);
      const colorBuf = bind(2, this._computeVertexColors(raw, isAnalyte, vidOverride), 3, gl.DYNAMIC_DRAW);
      bind(3, raw.ao, 1);
      bind(4, raw.resid, 1);
      const ibo = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
      const use32 = raw.positions.length / 3 > 65535;
      const idxArr = use32 ? new Uint32Array(raw.indices) : new Uint16Array(raw.indices);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idxArr, gl.STATIC_DRAW);
      gl.bindVertexArray(null);
      return { vao, colorBuf, count: idxArr.length, indexType: use32 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT };
    }

    refreshSurfaceColors() {
      const gl = this.gl;
      if (this.clyaRaw && this.clyaMeshA) { gl.bindBuffer(gl.ARRAY_BUFFER, this.clyaMeshA.colorBuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this._computeVertexColors(this.clyaRaw, false, this.variantId)); }
      if (this.clyaRaw && this.clyaMeshB) { gl.bindBuffer(gl.ARRAY_BUFFER, this.clyaMeshB.colorBuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this._computeVertexColors(this.clyaRaw, false, this.compareVariantId || this.variantId)); }
      if (this.dhfrRaw && this.dhfrMesh) { gl.bindBuffer(gl.ARRAY_BUFFER, this.dhfrMesh.colorBuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this._computeVertexColors(this.dhfrRaw, true, this.variantId)); }
      gl.bindBuffer(gl.ARRAY_BUFFER, null);
    }

    setData(surfaces, residues, bundle) {
      this.clyaRaw = surfaces.clya; this.dhfrRaw = surfaces.dhfr;
      this.residues = residues; this.bundle = bundle;
      if (this.clyaRaw) { this.clyaMeshA = this._uploadMesh(this.clyaRaw, false, this.variantId); this.clyaMeshB = this._uploadMesh(this.clyaRaw, false, this.variantId); }
      if (this.dhfrRaw) this.dhfrMesh = this._uploadMesh(this.dhfrRaw, true, this.variantId);

      const rMax = bundle.grid.rCoords[bundle.grid.rCoords.length - 1];
      const zMin = bundle.grid.zCoords[0], zMax = bundle.grid.zCoords[bundle.grid.zCoords.length - 1];
      const gl = this.gl;
      this.planeVao = gl.createVertexArray(); gl.bindVertexArray(this.planeVao);
      const verts = new Float32Array([
        -rMax, -0.015, zMin, 0, 0, rMax, -0.015, zMin, 1, 0, rMax, -0.015, zMax, 1, 1,
        -rMax, -0.015, zMin, 0, 0, rMax, -0.015, zMax, 1, 1, -rMax, -0.015, zMax, 0, 1,
      ]);
      const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, verts, gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0);
      gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 20, 12);
      gl.bindVertexArray(null);

      this.tracersA = this._makeTracerSet();
      this.tracersB = this._makeTracerSet();
      this._pickDirty = true;
    }

    setLockedResidue(resid) {
      this.lockedResid = resid || 0;
      this.lensAtoms = []; this.lensBonds = []; this.lensContacts = [];
      if (!resid || !this.residues) return;
      const info = this.residues.get(resid);
      if (!info) return;
      this.lockedZ = info.z_nm ?? 0;
      if (Array.isArray(info.atoms)) this.lensAtoms = info.atoms;
      if (Array.isArray(info.bonds)) this.lensBonds = info.bonds;
      if (Array.isArray(info.contact_lines)) this.lensContacts = info.contact_lines;
    }

    _uploadFieldTex(tex, grid, mask, vmin, vmax, scale, lutKey, diverging) {
      const rC = this.bundle.grid.rCoords, zC = this.bundle.grid.zCoords;
      const nr = rC.length, nz = zC.length;
      const lut = LUTS[lutKey] || LUTS.phi;
      const texW = nr * 2 - 1;
      const rgba = new Uint8Array(texW * nz * 4);
      const span = vmax - vmin || 1;
      const smooth = (e0, e1, x) => { const t = Math.max(0, Math.min(1, (x - e0) / (e1 - e0 || 1))); return t * t * (3 - 2 * t); };

      const zMid = 5.0, zHalf = 9.2, rCap = 5.4;
      for (let iz = 0; iz < nz; iz++) {
        const row = grid[iz], mRow = mask ? mask[iz] : null;
        const z = zC[iz], dz = Math.max(0, Math.abs(z - zMid) - 5.2);
        for (let ix = 0; ix < texW; ix++) {
          const ir = Math.abs(ix - (nr - 1));
          const r = rC[ir];
          const capFade = smooth(1.0, 0.58, Math.hypot(r / rCap, dz / (zHalf - 5.2)));
          const p = (iz * texW + ix) * 4;
          const raw = row ? row[ir] : null;
          const isFluid = mRow ? mRow[ir] != null : raw != null;
          if (!isFluid || raw == null || !Number.isFinite(raw) || capFade < 0.01) {
            rgba[p] = 16; rgba[p + 1] = 17; rgba[p + 2] = 20; rgba[p + 3] = 0;
          } else {
            const norm = Math.min(1, Math.max(0, (raw * scale - vmin) / span));
            const li = Math.round(norm * 255) * 3;
            const iso = this.surfaceStyle === "studio" && Math.abs((norm * 10) % 1 - 0.5) > 0.46 ? 1.16 : 1.0;
            rgba[p] = Math.min(255, Math.round(lut[li] * iso));
            rgba[p + 1] = Math.min(255, Math.round(lut[li + 1] * iso));
            rgba[p + 2] = Math.min(255, Math.round(lut[li + 2] * iso));
            const magAlpha = diverging ? 0.24 + 0.76 * Math.min(1, Math.abs(norm - 0.5) * 2.5) : 0.35 + 0.65 * norm;
            rgba[p + 3] = Math.round(255 * magAlpha * capFade);
          }
        }
      }
      const gl = this.gl;
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, texW, nz, 0, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
      gl.bindTexture(gl.TEXTURE_2D, null);
    }

    updateFieldTextures(runA, runB, fieldKey) {
      this.runA = runA; this.runB = runB || null; this.fieldKey = fieldKey;
      if (!this.bundle || !runA) return;
      const gA = runA.fields[fieldKey], mA = runA.fields.u_z || runA.fields.c_na;
      if (!gA) return;
      const gB = runB ? runB.fields[fieldKey] : null;
      const mB = runB ? (runB.fields.u_z || runB.fields.c_na) : null;

      const scale = fieldKey === "u_z" ? 1000 : 1;
      const diverging = fieldKey === "phi" || fieldKey === "u_z";
      const nr = this.bundle.grid.rCoords.length, nz = this.bundle.grid.zCoords.length;

      const vals = [];
      const collect = (g, m) => {
        if (!g) return;
        for (let iz = 0; iz < nz; iz++) for (let ir = 0; ir < nr; ir++) {
          if (m && m[iz][ir] == null) continue;
          const v = g[iz][ir];
          if (v != null && Number.isFinite(v)) vals.push(v * scale);
        }
      };
      collect(gA, mA); if (gB) collect(gB, mB);
      vals.sort((a, b) => a - b);
      const q = (p) => vals[Math.min(vals.length - 1, Math.max(0, Math.floor(p * (vals.length - 1))))] ?? 0;
      let vmin, vmax;
      if (diverging) { const m = Math.max(Math.abs(q(0.015)), Math.abs(q(0.985)), 1e-4); vmin = -m; vmax = m; }
      else { vmin = Math.max(0, q(0.01)); vmax = Math.max(vmin + 1e-4, q(0.985)); }
      this.lastRange = [vmin, vmax];

      this._uploadFieldTex(this.fieldTexA, gA, mA, vmin, vmax, scale, fieldKey, diverging);
      if (gB) {
        this._uploadFieldTex(this.fieldTexB, gB, mB, vmin, vmax, scale, fieldKey, diverging);
        const dGrid = this.bundle.computeDeltaGrid(runA, runB, fieldKey);
        if (dGrid) {
          const dVals = [];
          for (let iz = 0; iz < nz; iz++) for (let ir = 0; ir < nr; ir++) {
            if (mA && mA[iz][ir] == null) continue;
            const v = dGrid[iz][ir];
            if (v != null && Number.isFinite(v)) dVals.push(Math.abs(v * scale));
          }
          dVals.sort((a, b) => a - b);
          const dm = Math.max(dVals[Math.floor(0.985 * (dVals.length - 1))] || 1, 1e-3);
          this.lastDeltaRange = [-dm, dm];
          this._uploadFieldTex(this.fieldTexDelta, dGrid, mA, -dm, dm, scale, "delta", true);
        }
      }
    }

    _ensurePickFbo(w, h) {
      const pw = Math.max(64, Math.floor(w / 2)), ph = Math.max(64, Math.floor(h / 2));
      if (this.pickW === pw && this.pickH === ph) return;
      this.pickW = pw; this.pickH = ph;
      const gl = this.gl;
      gl.bindTexture(gl.TEXTURE_2D, this.pickTex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, pw, ph, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      gl.bindRenderbuffer(gl.RENDERBUFFER, this.pickDepth);
      gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, pw, ph);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.pickFbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.pickTex, 0);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, this.pickDepth);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      this._pickDirty = true;
    }

    // Dual-mesh world-plane FBO picking!
    _renderPickPass(viewProj) {
      if (!this.clyaMeshA) return;
      const gl = this.gl;
      this._ensurePickFbo(this.glCanvas.width, this.glCanvas.height);
      gl.bindFramebuffer(gl.FRAMEBUFFER, this.pickFbo);
      gl.viewport(0, 0, this.pickW, this.pickH);
      gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.useProgram(this.pickProg);
      gl.uniformMatrix4fv(gl.getUniformLocation(this.pickProg, "uViewProj"), false, viewProj);

      const isWipe = this.splitMode === "wipe" && this.runB && this.blinkState === "off";
      if (this.domainMode === "biopore") {
        gl.uniform3f(gl.getUniformLocation(this.pickProg, "uOffset"), 0, 0, 0);
        gl.uniform1f(gl.getUniformLocation(this.pickProg, "uFixedId"), 0.0);
        if (isWipe) {
          this._setClipUniforms(this.pickProg, true, 1.0);
          gl.bindVertexArray(this.clyaMeshA.vao);
          gl.drawElements(gl.TRIANGLES, this.clyaMeshA.count, this.clyaMeshA.indexType, 0);
          this._setClipUniforms(this.pickProg, true, -1.0);
          gl.bindVertexArray(this.clyaMeshB.vao);
          gl.drawElements(gl.TRIANGLES, this.clyaMeshB.count, this.clyaMeshB.indexType, 0);
        } else {
          this._setClipUniforms(this.pickProg, false, 1.0);
          gl.bindVertexArray(this.clyaMeshA.vao);
          gl.drawElements(gl.TRIANGLES, this.clyaMeshA.count, this.clyaMeshA.indexType, 0);
        }
      }

      if (this.enableDragDHFR && this.showAnalyte && this.dhfrMesh) {
        this._setClipUniforms(this.pickProg, false, 1.0);
        gl.uniform3f(gl.getUniformLocation(this.pickProg, "uOffset"), 0, 0, this.dhfrZ);
        gl.uniform1f(gl.getUniformLocation(this.pickProg, "uFixedId"), DHFR_PICK_ID);
        gl.bindVertexArray(this.dhfrMesh.vao);
        gl.drawElements(gl.TRIANGLES, this.dhfrMesh.count, this.dhfrMesh.indexType, 0);
      }

      gl.bindVertexArray(null); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      this._pickDirty = false;
    }

    pickAtClient(clientX, clientY) {
      if (!this.clyaMeshA || !this._lastViewProj) return 0;
      const rect = this.glCanvas.getBoundingClientRect();
      if (rect.width < 10 || rect.height < 10) return 0;
      if (this._pickDirty) this._renderPickPass(this._lastViewProj);
      const u = (clientX - rect.left) / rect.width, v = 1 - (clientY - rect.top) / rect.height;
      const px = Math.min(this.pickW - 1, Math.max(0, Math.floor(u * this.pickW)));
      const py = Math.min(this.pickH - 1, Math.max(0, Math.floor(v * this.pickH)));
      const pix = new Uint8Array(4);
      this.gl.bindFramebuffer(this.gl.FRAMEBUFFER, this.pickFbo);
      this.gl.readPixels(px, py, 1, 1, this.gl.RGBA, this.gl.UNSIGNED_BYTE, pix);
      this.gl.bindFramebuffer(this.gl.FRAMEBUFFER, null);
      return pix[0] + (pix[1] << 8);
    }

    _makeTracerSet() {
      const list = [];
      for (const [kind, n] of [["water", 72], ["na", 44], ["cl", 44]]) {
        for (let i = 0; i < n; i++) {
          const p = { kind, r: 0, th: 0, z: 0, trail: [], age: Math.random() * 4 };
          this._respawnTracer(p, this.runA, true);
          list.push(p);
        }
      }
      return list;
    }

    _respawnTracer(p, run, randomZ = false) {
      if (!this.bundle) return;
      const zMin = this.bundle.grid.zCoords[0] + 1.2, zMax = this.bundle.grid.zCoords[this.bundle.grid.zCoords.length - 1] - 1.2;
      for (let k = 0; k < 20; k++) {
        const z = randomZ ? zMin + Math.random() * (zMax - zMin) : (Math.random() < 0.5 ? zMin + Math.random() * 3.0 : zMax - Math.random() * 3.0);
        const r = Math.sqrt(Math.random()) * (z > -2 && z < 12 ? 3.0 : 4.4);
        if (this._sample(run?.fields?.u_z, r, z) !== null) {
          p.r = r; p.z = z; p.th = -(-0.20 * Math.PI + Math.random() * 1.40 * Math.PI);
          p.trail = [[r * Math.cos(p.th), r * Math.sin(p.th), z]]; p.age = 0; return;
        }
      }
      p.r = 0.5; p.z = 4.0; p.th = -1.2; p.trail = [[0.5, 0, 4.0]]; p.age = 0;
    }

    _sample(grid, rAbs, z) {
      if (!grid || !this.bundle) return null;
      const rC = this.bundle.grid.rCoords, zC = this.bundle.grid.zCoords;
      const nr = rC.length, nz = zC.length;
      if (rAbs < rC[0] || rAbs > rC[nr - 1] || z < zC[0] || z > zC[nz - 1]) return null;
      const fr = ((rAbs - rC[0]) / (rC[nr - 1] - rC[0])) * (nr - 1);
      const fz = ((z - zC[0]) / (zC[nz - 1] - zC[0])) * (nz - 1);
      const ir = Math.min(nr - 2, Math.max(0, Math.floor(fr))), iz = Math.min(nz - 2, Math.max(0, Math.floor(fz)));
      const tr = fr - ir, tz = fz - iz;
      const a = grid[iz][ir], b = grid[iz][ir + 1], c = grid[iz + 1][ir], d = grid[iz + 1][ir + 1];
      if (a == null || b == null || c == null || d == null) return null;
      return (a * (1 - tr) + b * tr) * (1 - tz) + (c * (1 - tr) + d * tr) * tz;
    }

    _velocityAt(run, kind, r, z) {
      if (!run) return [0, 0];
      const ur = this._sample(run.fields.u_r, r, z) ?? 0, uz = this._sample(run.fields.u_z, r, z) ?? 0;
      if (kind === "water") return [ur, uz];
      const Er = this._sample(run.fields.E_r, r, z) ?? 0, Ez = this._sample(run.fields.E_z, r, z) ?? 0;
      return kind === "na" ? [ur + 5.19e-5 * Er, uz + 5.19e-5 * Ez] : [ur - 7.91e-5 * Er, uz - 7.91e-5 * Ez];
    }

    _stepTracerList(list, run, dtSec) {
      if (!run || !this.bundle) return;
      const zMin = this.bundle.grid.zCoords[0] + 0.6, zMax = this.bundle.grid.zCoords[this.bundle.grid.zCoords.length - 1] - 0.6;
      const rMax = this.bundle.grid.rCoords[this.bundle.grid.rCoords.length - 1] - 0.5;
      const vScale = 24.0 * Math.min(dtSec, 0.05);
      for (const p of list) {
        if (!this.tracerConfig[p.kind]) continue;
        const [vr, vz] = this._velocityAt(run, p.kind, p.r, p.z);
        const nr = Math.max(0.08, p.r + vr * vScale), nz = p.z + vz * vScale;
        p.age += dtSec;
        if (nz < zMin || nz > zMax || nr > rMax || this._sample(run.fields.u_z, nr, nz) === null || p.age > 5.0 || Math.hypot(vr, vz) < 1e-4) {
          this._respawnTracer(p, run, false); continue;
        }
        p.r = nr; p.z = nz;
        p.trail.push([p.r * Math.cos(p.th), p.r * Math.sin(p.th), p.z]);
        if (p.trail.length > 9) p.trail.shift();
      }
    }

    start() {
      if (this._running) return;
      this._running = true;
      this._lastTime = performance.now();
      const tick = (now) => {
        if (!this._running) return;
        const dt = Math.min(0.05, (now - this._lastTime) * 0.001);
        this._lastTime = now;
        const targetBlend = this.landscapeOpen ? 1.0 : 0.0;
        const step = dt / 0.22;
        if (this._landscapeBlend < targetBlend) this._landscapeBlend = Math.min(targetBlend, this._landscapeBlend + step);
        else if (this._landscapeBlend > targetBlend) this._landscapeBlend = Math.max(targetBlend, this._landscapeBlend - step);

        if (this.domainMode === "biopore") {
          this._stepTracerList(this.tracersA, this.runA, dt);
          if (this.runB) this._stepTracerList(this.tracersB, this.runB, dt);
        }
        this.renderFrame();
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }

    _drawHalfPass(viewProj, eye, dpr, clyaMesh, fieldTex, tracers, dim, clipEnabled, clipSign) {
      const gl = this.gl;
      if (this.domainMode === "biopore" && this.lockedResid > 0) this._drawStructuralLens(viewProj);

      gl.useProgram(this.surfProg);
      gl.uniformMatrix4fv(gl.getUniformLocation(this.surfProg, "uViewProj"), false, viewProj);
      gl.uniform3fv(gl.getUniformLocation(this.surfProg, "uEyePos"), eye);
      gl.uniform1f(gl.getUniformLocation(this.surfProg, "uDim"), dim);

      if (this.domainMode === "biopore" && clyaMesh) {
        this._setClipUniforms(this.surfProg, clipEnabled, clipSign);
        gl.uniform3f(gl.getUniformLocation(this.surfProg, "uOffset"), 0, 0, 0);
        gl.uniform1f(gl.getUniformLocation(this.surfProg, "uOpacity"), 1.0);
        gl.uniform1f(gl.getUniformLocation(this.surfProg, "uHoverResid"), this.hoverResid);
        gl.uniform1f(gl.getUniformLocation(this.surfProg, "uLockedResid"), this.lockedResid);
        gl.uniform1f(gl.getUniformLocation(this.surfProg, "uLockedZ"), this.lockedZ);
        gl.uniform1f(gl.getUniformLocation(this.surfProg, "uLensActive"), this.lockedResid > 0 ? 1.0 : 0.0);
        gl.uniform1f(gl.getUniformLocation(this.surfProg, "uRimWarm"), 0.0);
        gl.bindVertexArray(clyaMesh.vao);
        gl.drawElements(gl.TRIANGLES, clyaMesh.count, clyaMesh.indexType, 0);
      }

      if (this.domainMode === "biopore" && this.planeVao && this.fieldOpacity > 0.02 && fieldTex) {
        gl.depthMask(false);
        gl.useProgram(this.planeProg);
        gl.uniformMatrix4fv(gl.getUniformLocation(this.planeProg, "uViewProj"), false, viewProj);
        gl.uniform1f(gl.getUniformLocation(this.planeProg, "uAlpha"), this.fieldOpacity * (1 - dim * 0.7));
        this._setClipUniforms(this.planeProg, clipEnabled, clipSign);
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, fieldTex);
        gl.uniform1i(gl.getUniformLocation(this.planeProg, "uFieldTex"), 0);
        gl.bindVertexArray(this.planeVao);
        gl.drawArrays(gl.TRIANGLES, 0, 6);
        gl.depthMask(true);
      }

      if (this.domainMode === "biopore") {
        this._drawTracers(viewProj, dpr, tracers, dim, clipEnabled, clipSign);
      }
      gl.bindVertexArray(null);
    }

    _drawDHFR(viewProj, eye, dim) {
      if (!this.showAnalyte || !this.dhfrMesh) return;
      const gl = this.gl;
      gl.useProgram(this.surfProg);
      gl.uniformMatrix4fv(gl.getUniformLocation(this.surfProg, "uViewProj"), false, viewProj);
      gl.uniform3fv(gl.getUniformLocation(this.surfProg, "uEyePos"), eye);
      gl.uniform1f(gl.getUniformLocation(this.surfProg, "uDim"), dim);
      this._setClipUniforms(this.surfProg, false, 1.0);
      gl.uniform3f(gl.getUniformLocation(this.surfProg, "uOffset"), 0, 0, this.dhfrZ);
      gl.uniform1f(gl.getUniformLocation(this.surfProg, "uOpacity"), 0.98);
      gl.uniform1f(gl.getUniformLocation(this.surfProg, "uHoverResid"), 0);
      gl.uniform1f(gl.getUniformLocation(this.surfProg, "uLockedResid"), 0);
      gl.uniform1f(gl.getUniformLocation(this.surfProg, "uLensActive"), 0);
      gl.uniform1f(gl.getUniformLocation(this.surfProg, "uRimWarm"), this.surfaceStyle === "studio" && this.domainMode === "biopore" ? 1.0 : 0.0);
      gl.bindVertexArray(this.dhfrMesh.vao);
      gl.drawElements(gl.TRIANGLES, this.dhfrMesh.count, this.dhfrMesh.indexType, 0);
      gl.bindVertexArray(null);
    }

    renderFrame() {
      const gl = this.gl;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const cssW = this.glCanvas.clientWidth, cssH = this.glCanvas.clientHeight;
      if (cssW < 10 || cssH < 10) return;
      if (this.glCanvas.width !== Math.round(cssW * dpr) || this.glCanvas.height !== Math.round(cssH * dpr)) {
        this.glCanvas.width = Math.round(cssW * dpr); this.glCanvas.height = Math.round(cssH * dpr);
        this.overlayCanvas.width = Math.round(cssW * dpr); this.overlayCanvas.height = Math.round(cssH * dpr);
        this._pickDirty = true;
      }

      gl.viewport(0, 0, this.glCanvas.width, this.glCanvas.height);
      if (this.theme === "light") gl.clearColor(0.929, 0.918, 0.890, 1.0);
      else gl.clearColor(0.0627, 0.0667, 0.0784, 1.0);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND);
      gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);

      const dim = this._landscapeBlend * 0.54;
      const effDist = this.distance * (1 + this._landscapeBlend * 0.24);
      const cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
      const eye = [
        this.target[0] + effDist * cp * Math.cos(this.yaw),
        this.target[1] + effDist * cp * Math.sin(this.yaw),
        this.target[2] + effDist * sp,
      ];
      const proj = mat4Perspective((38 * Math.PI) / 180, cssW / cssH, 0.5, 160);
      const view = mat4LookAt(eye, this.target, [0, 0, 1]);
      const viewProj = mat4Mul(proj, view);
      this._lastViewProj = viewProj;

      // True 3D World-Plane GLSL Clipping (NO 2D gl.scissor!)
      if (this.domainMode === "protein3d") {
        this._drawDHFR(viewProj, eye, dim);
      } else if (this.blinkState === "B" && this.runB) {
        this._drawHalfPass(viewProj, eye, dpr, this.clyaMeshB, this.fieldTexB, this.tracersB, dim, false, 1.0);
        this._drawDHFR(viewProj, eye, dim);
      } else if (this.splitMode === "delta" && this.runB) {
        this._drawHalfPass(viewProj, eye, dpr, this.clyaMeshB, this.fieldTexDelta, this.tracersB, dim, false, 1.0);
        this._drawDHFR(viewProj, eye, dim);
      } else if (this.splitMode === "wipe" && this.runB) {
        this._drawHalfPass(viewProj, eye, dpr, this.clyaMeshA, this.fieldTexA, this.tracersA, dim, true, 1.0);
        this._drawHalfPass(viewProj, eye, dpr, this.clyaMeshB, this.fieldTexB, this.tracersB, dim, true, -1.0);
        this._drawDHFR(viewProj, eye, dim);
      } else {
        this._drawHalfPass(viewProj, eye, dpr, this.clyaMeshA, this.fieldTexA, this.tracersA, dim, false, 1.0);
        this._drawDHFR(viewProj, eye, dim);
      }

      if (this._landscapeBlend < 0.35) this._drawOverlay(viewProj, cssW, cssH, dpr);
      else this.octx.clearRect(0, 0, this.overlayCanvas.width, this.overlayCanvas.height);
    }

    _drawStructuralLens(viewProj) {
      const gl = this.gl;
      gl.useProgram(this.lineProg);
      gl.uniformMatrix4fv(gl.getUniformLocation(this.lineProg, "uViewProj"), false, viewProj);
      this._setClipUniforms(this.lineProg, false, 1.0);
      gl.bindVertexArray(this.dynVao); gl.bindBuffer(gl.ARRAY_BUFFER, this.dynVbo);

      if (this.lensBonds.length) {
        const bv = [];
        for (const b of this.lensBonds) {
          const c0 = cpkColor(b.e0), c1 = cpkColor(b.e1);
          bv.push(b.p0[0], b.p0[1], b.p0[2], ...c0, b.p1[0], b.p1[1], b.p1[2], ...c1);
        }
        const arr = new Float32Array(bv);
        gl.bufferData(gl.ARRAY_BUFFER, arr, gl.DYNAMIC_DRAW);
        gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 28, 0);
        gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 28, 12);
        gl.uniform1f(gl.getUniformLocation(this.lineProg, "uIsPoint"), 0.0);
        gl.drawArrays(gl.LINES, 0, arr.length / 7);
      }
      if (this.lensContacts.length) {
        const cv = [];
        for (const seg of this.lensContacts) {
          const p0 = seg.p0 || seg[0], p1 = seg.p1 || seg[1];
          for (let k = 0; k < 6; k += 2) {
            const t0 = k / 6, t1 = Math.min(1, (k + 1) / 6);
            cv.push(
              p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0, p0[2] + (p1[2] - p0[2]) * t0, 0.89, 0.63, 0.31, 0.95,
              p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1, p0[2] + (p1[2] - p0[2]) * t1, 0.89, 0.63, 0.31, 0.95
            );
          }
        }
        const arr = new Float32Array(cv);
        gl.bufferData(gl.ARRAY_BUFFER, arr, gl.DYNAMIC_DRAW);
        gl.uniform1f(gl.getUniformLocation(this.lineProg, "uIsPoint"), 0.0);
        gl.drawArrays(gl.LINES, 0, arr.length / 7);
      }
      if (this.lensAtoms.length) {
        const av = [];
        for (const a of this.lensAtoms) av.push(a.pos[0], a.pos[1], a.pos[2], ...cpkColor(a.elem));
        const arr = new Float32Array(av);
        gl.bufferData(gl.ARRAY_BUFFER, arr, gl.DYNAMIC_DRAW);
        gl.uniform1f(gl.getUniformLocation(this.lineProg, "uIsPoint"), 1.0);
        gl.uniform1f(gl.getUniformLocation(this.lineProg, "uPointSize"), 7.5);
        gl.drawArrays(gl.POINTS, 0, arr.length / 7);
      }
    }

    _drawTracers(viewProj, dpr, tracers, dim, clipEnabled, clipSign) {
      const gl = this.gl, lv = [], hv = [];
      const rgbFor = (k) => k === "water" ? [0.46, 0.78, 0.78] : k === "na" ? [0.34, 0.60, 0.92] : [0.85, 0.42, 0.38];
      const dFade = 1 - dim * 0.75;
      for (const p of tracers) {
        if (!this.tracerConfig[p.kind] || p.trail.length < 2) continue;
        const [r, g, b] = rgbFor(p.kind), n = p.trail.length;
        for (let i = 0; i < n - 1; i++) {
          const p0 = p.trail[i], p1 = p.trail[i + 1];
          if (Math.hypot(p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]) > 1.2) continue;
          lv.push(p0[0], p0[1], p0[2], r, g, b, (i / (n - 1)) * 0.62 * dFade, p1[0], p1[1], p1[2], r, g, b, ((i + 1) / (n - 1)) * 0.88 * dFade);
        }
        const h = p.trail[n - 1];
        hv.push(h[0], h[1], h[2], r, g, b, 0.94 * dFade);
      }
      if (!lv.length) return;
      gl.useProgram(this.lineProg);
      gl.uniformMatrix4fv(gl.getUniformLocation(this.lineProg, "uViewProj"), false, viewProj);
      this._setClipUniforms(this.lineProg, clipEnabled, clipSign);
      gl.bindVertexArray(this.dynVao); gl.bindBuffer(gl.ARRAY_BUFFER, this.dynVbo);
      gl.depthMask(false);
      const la = new Float32Array(lv);
      gl.bufferData(gl.ARRAY_BUFFER, la, gl.DYNAMIC_DRAW);
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 28, 0);
      gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 28, 12);
      gl.uniform1f(gl.getUniformLocation(this.lineProg, "uIsPoint"), 0.0);
      gl.drawArrays(gl.LINES, 0, la.length / 7);
      const ha = new Float32Array(hv);
      gl.bufferData(gl.ARRAY_BUFFER, ha, gl.DYNAMIC_DRAW);
      gl.uniform1f(gl.getUniformLocation(this.lineProg, "uIsPoint"), 1.0);
      gl.uniform1f(gl.getUniformLocation(this.lineProg, "uPointSize"), 3.6 * dpr);
      gl.drawArrays(gl.POINTS, 0, ha.length / 7);
      gl.depthMask(true);
    }

    _projectRing(viewProj, radiusNm, zNm, cssW, cssH, segs = 36, halfOnly = false) {
      const pts = [], start = halfOnly ? Math.PI : 0, span = halfOnly ? Math.PI : Math.PI * 2;
      for (let i = 0; i <= segs; i++) {
        const th = start + (i / segs) * span;
        const p = projectPoint(viewProj, radiusNm * Math.cos(th), radiusNm * Math.sin(th), zNm, cssW, cssH);
        if (p) pts.push(p);
      }
      return pts;
    }

    _drawMicroPill(ctx, text, x, y, color, align = "left") {
      ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
      const tw = ctx.measureText(text).width + 10, th = 17;
      const bx = align === "right" ? x - tw : x, by = y - th * 0.5;
      ctx.fillStyle = this.theme === "light" ? "rgba(250, 248, 243, 0.92)" : "rgba(16, 17, 20, 0.84)";
      ctx.fillRect(bx, by, tw, th);
      ctx.fillStyle = color;
      ctx.textAlign = "left"; ctx.textBaseline = "middle";
      ctx.fillText(text, bx + 5, y + 0.5);
    }

    _drawOverlay(viewProj, cssW, cssH, dpr) {
      const ctx = this.octx;
      ctx.save();
      ctx.scale(dpr, dpr);
      ctx.clearRect(0, 0, cssW, cssH);

      const isLight = this.theme === "light";
      const amberCol = isLight ? "#b45309" : "#e2a04f";
      const cobaltCol = isLight ? "#2563eb" : "#4a8fe7";
      const sageCol = isLight ? "#1e7a56" : "#5ea98b";

      // Standalone 3D Protein (v1.5) overlay
      if (this.domainMode === "protein3d") {
        const cPt = projectPoint(viewProj, 0, 0, this.dhfrZ, cssW, cssH);
        const shellPts = this._projectRing(viewProj, 2.65, this.dhfrZ, cssW, cssH, 48, false);
        if (shellPts.length > 4) {
          ctx.strokeStyle = sageCol; ctx.lineWidth = 1.3; ctx.setLineDash([4, 4]);
          ctx.beginPath(); shellPts.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y))); ctx.closePath(); ctx.stroke();
          ctx.setLineDash([]);
        }
        // Reaction-coordinate substrate steering path s in [0, 8 nm]
        ctx.strokeStyle = amberCol; ctx.lineWidth = 1.8;
        ctx.beginPath();
        for (let i = 0; i <= 20; i++) {
          const t = i / 20;
          const pt = projectPoint(viewProj, 0.4 + t * 3.8, -0.3 * Math.sin(t * Math.PI), this.dhfrZ + 0.6 + t * 2.2, cssW, cssH);
          if (pt) { if (i === 0) ctx.moveTo(pt.x, pt.y); else ctx.lineTo(pt.x, pt.y); }
        }
        ctx.stroke();
        if (cPt) {
          this._drawMicroPill(ctx, "1RX2 DHFR · Open Electrolyte (v1.5 Core 3D Preview)", cPt.x - 120, cPt.y - 128, amberCol, "left");
          this._drawMicroPill(ctx, `λ_D = ${this.lambdaD_nm.toFixed(2)} nm Debye shell`, cPt.x + 110, cPt.y + 84, sageCol, "left");
          this._drawMicroPill(ctx, "Reaction path PMF(s) → k_on steering", cPt.x + 110, cPt.y - 68, amberCol, "left");
        }
        ctx.restore();
        return;
      }

      // 1. Subtle bilayer midplane z = 0
      const midRing = this._projectRing(viewProj, 6.0, 0.0, cssW, cssH, 40, true);
      if (midRing.length > 2) {
        ctx.strokeStyle = isLight ? "rgba(26, 25, 23, 0.16)" : "rgba(236, 234, 228, 0.14)";
        ctx.lineWidth = 1; ctx.setLineDash([3, 4]);
        ctx.beginPath(); midRing.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y))); ctx.stroke(); ctx.setLineDash([]);
      }

      // 2. Diegetic 1:1 Debye annulus
      if (this.showDebye) {
        const zCon = -0.35, rOuter = 1.65, rInner = Math.max(0.15, rOuter - this.lambdaD_nm);
        const outerPts = this._projectRing(viewProj, rOuter, zCon, cssW, cssH, 36, false);
        const innerPts = this._projectRing(viewProj, rInner, zCon, cssW, cssH, 36, false);
        if (outerPts.length > 4 && innerPts.length > 4) {
          ctx.beginPath(); outerPts.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y))); ctx.closePath();
          for (let i = innerPts.length - 1; i >= 0; i--) i === innerPts.length - 1 ? ctx.moveTo(innerPts[i].x, innerPts[i].y) : ctx.lineTo(innerPts[i].x, innerPts[i].y);
          ctx.closePath();
          ctx.fillStyle = "rgba(94, 169, 139, 0.18)"; ctx.fill("evenodd");
          ctx.strokeStyle = "rgba(94, 169, 139, 0.65)"; ctx.lineWidth = 1;
          ctx.beginPath(); outerPts.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y))); ctx.stroke();
          const lblPt = projectPoint(viewProj, -rOuter - 0.4, 0, zCon, cssW, cssH);
          if (lblPt && !this.altMode) this._drawMicroPill(ctx, `λ_D ${this.lambdaD_nm.toFixed(2)} nm`, lblPt.x - 4, lblPt.y, sageCol, "right");
        }
      }

      // 3. Elevation drop-line + 2D Projected Leader Line to Right Linear Axial Spine bead!
      if (this.showAnalyte) {
        const pTop = projectPoint(viewProj, 0, 0, this.dhfrZ, cssW, cssH);
        const pMid = projectPoint(viewProj, 0, 0, 0, cssW, cssH);
        if (pTop && pMid) {
          ctx.strokeStyle = isLight ? "rgba(180, 83, 9, 0.42)" : "rgba(226, 160, 79, 0.42)";
          ctx.lineWidth = 1; ctx.setLineDash([2, 3]);
          ctx.beginPath(); ctx.moveTo(pTop.x, pTop.y); ctx.lineTo(pMid.x, pMid.y); ctx.stroke(); ctx.setLineDash([]);
          ctx.beginPath(); ctx.arc(pMid.x, pMid.y, 2.5, 0, Math.PI * 2); ctx.fillStyle = amberCol; ctx.fill();
          this._drawMicroPill(ctx, `Δz +${this.dhfrZ.toFixed(1)} nm`, pMid.x + 8, (pTop.y + pMid.y) * 0.5 + 16, amberCol, "left");

          // Subtle projected 2D leader line from 3D DHFR to Right Linear Axial Spine bead
          if (this.spineBeadScreenPos) {
            const rect = this.glCanvas.getBoundingClientRect();
            const bx = this.spineBeadScreenPos.x - rect.left;
            const by = this.spineBeadScreenPos.y - rect.top;
            ctx.save();
            ctx.strokeStyle = isLight ? "rgba(180, 83, 9, 0.34)" : "rgba(226, 160, 79, 0.34)";
            ctx.lineWidth = 1; ctx.setLineDash([3, 4]);
            ctx.beginPath(); ctx.moveTo(pTop.x + 18, pTop.y); ctx.lineTo(bx - 8, by); ctx.stroke();
            ctx.restore();
          }
        }
      }

      // 4. Unified Collision-Solved 3D Margin Callout Rail
      const leftCalls = [], rightCalls = [];
      const agentResids = new Set(this.annotations.map((a) => a.resid).filter(Boolean));

      // 4a. DHFR Force Vectors (dual vectors for Split-Wipe A|B OR Analyte Compare Apo vs +NADPH!)
      if (this.showAnalyte && this.forceData) {
        const origin = projectPoint(viewProj, 0, 0, this.dhfrZ, cssW, cssH);
        const upUnit = projectPoint(viewProj, 0, 0, this.dhfrZ + 1.0, cssW, cssH);
        if (origin && upUnit) {
          const dirY = upUnit.y < origin.y ? -1 : 1;
          const drawArrow = (xOff, f_pN, color, label, side, dashed = false) => {
            if (!Number.isFinite(f_pN)) return;
            const len = Math.max(12, Math.min(68, Math.abs(f_pN) * 5.8)) * (f_pN >= 0 ? 1 : -1);
            const sx = origin.x + xOff, sy = origin.y, ey = sy + dirY * len;
            ctx.save();
            ctx.strokeStyle = color; ctx.fillStyle = color; ctx.lineWidth = label.includes("F_net") ? 2.1 : 1.35;
            if (dashed) ctx.setLineDash([4, 3]);
            ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx, ey); ctx.stroke();
            ctx.setLineDash([]);
            const ah = 6 * (len >= 0 ? dirY : -dirY);
            ctx.beginPath(); ctx.moveTo(sx, ey); ctx.lineTo(sx - 3, ey - ah); ctx.lineTo(sx + 3, ey - ah); ctx.closePath(); ctx.fill();
            ctx.restore();
            const dirTag = label.includes("F_net") ? (f_pN < 0 ? " ↓cap" : " ↑ej") : "";
            const entry = { ax: sx, ay: ey, idealY: ey, title: `${label} ${f_pN >= 0 ? "+" : ""}${f_pN.toFixed(1)} pN${dirTag}`, detail: "", color, dashed };
            (side === "left" ? leftCalls : rightCalls).push(entry);
          };

          if (this.analyteCompare && this.forceDataB) {
            drawArrow(-10, this.forceData.f_net, cobaltCol, "Apo F_net", "left", true);
            drawArrow(10, this.forceDataB.f_net, amberCol, "+NADPH F_net", "right", false);
          } else if (this.splitMode === "wipe" && this.forceDataB) {
            drawArrow(-10, this.forceData.f_net, cobaltCol, "A F_net", "left", false);
            drawArrow(10, this.forceDataB.f_net, amberCol, "B F_net", "right", false);
          } else {
            drawArrow(-13, this.forceData.f_ep, cobaltCol, "F_EP", "left");
            drawArrow(13, this.forceData.f_eof, sageCol, "F_EOF", "right");
            drawArrow(0, this.forceData.f_net, amberCol, "F_net", "right");
          }
        }
      }

      for (const ann of this.annotations) {
        const pt = projectPoint(viewProj, ann.r_nm, 0, ann.z_nm, cssW, cssH);
        if (!pt) continue;
        const entry = { ax: pt.x, ay: pt.y, idealY: pt.y, title: ann.title, detail: ann.detail || "", color: ann.tone === "warm" ? amberCol : cobaltCol, dot: true };
        ((ann.side || (ann.r_nm >= 0 ? "right" : "left")) === "left" ? leftCalls : rightCalls).push(entry);
      }

      for (const g of this.ghosts) {
        const pts = this._projectRing(viewProj, g.r_lumen_nm || 2.1, g.z_nm || 0, cssW, cssH, 32, true);
        if (pts.length > 2) {
          ctx.strokeStyle = amberCol; ctx.lineWidth = 1.6; ctx.setLineDash([5, 3]);
          ctx.beginPath(); pts.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y))); ctx.stroke(); ctx.setLineDash([]);
        }
        const pt = projectPoint(viewProj, (g.r_lumen_nm || 2.1), 0, g.z_nm || 0, cssW, cssH);
        if (pt) rightCalls.push({ ax: pt.x, ay: pt.y, idealY: pt.y, title: `GHOST ${g.code}`, detail: "", color: amberCol, dashed: true, dot: true });
      }

      if (this.altMode && this.residues) {
        for (const rid of [18, 11, 21, 64, 292]) {
          if (agentResids.has(rid)) continue;
          const info = this.residues.get(rid);
          if (!info) continue;
          const side = rid === 21 || rid === 64 ? "left" : "right";
          const pt = projectPoint(viewProj, (side === "right" ? 1 : -1) * info.r_lumen_nm, 0, info.z_nm, cssW, cssH);
          if (!pt) continue;
          const sb = info.contacts?.find((c) => Number(c.dist_A) < 4.0);
          const title = sb ? `${info.label} · ${sb.partner} ${Number(sb.dist_A).toFixed(1)} Å` : `${info.label} · 0 contacts <4 Å`;
          const entry = { ax: pt.x, ay: pt.y, idealY: pt.y, title, detail: "", color: sb ? amberCol : sageCol, dot: true };
          (side === "left" ? leftCalls : rightCalls).push(entry);
        }
      }

      const renderRailSide = (list, isRight) => {
        if (!list.length) return;
        list.sort((a, b) => a.idealY - b.idealY);
        const minY = 58, maxY = cssH - 96;
        let cursorY = minY;
        const railX = isRight ? Math.min(cssW - 184, cssW * 0.69) : Math.max(276, cssW * 0.36);

        for (const it of list) {
          const bh = it.detail ? 28 : 17;
          const y = Math.max(cursorY, Math.min(maxY - bh, it.idealY - bh * 0.5));
          cursorY = y + bh + 6;
          const midY = y + bh * 0.5;

          if (it.dot) {
            ctx.beginPath(); ctx.arc(it.ax, it.ay, 3, 0, Math.PI * 2);
            ctx.fillStyle = isLight ? "#f3f1ec" : "#101114"; ctx.fill(); ctx.strokeStyle = it.color; ctx.lineWidth = 1.2; ctx.stroke();
          }
          const elbowX = isRight ? Math.max(it.ax + 14, railX - 12) : Math.min(it.ax - 14, railX + 12);
          ctx.strokeStyle = it.color; ctx.globalAlpha = 0.60; ctx.lineWidth = 0.9;
          ctx.beginPath(); ctx.moveTo(it.ax, it.ay); ctx.lineTo(elbowX, midY); ctx.lineTo(railX, midY); ctx.stroke();
          ctx.globalAlpha = 1;

          ctx.font = "500 10px ui-monospace, SFMono-Regular, Menlo, monospace";
          const bw = Math.max(ctx.measureText(it.title).width, it.detail ? ctx.measureText(it.detail).width : 0) + 12;
          const bx = isRight ? Math.min(cssW - 172 - bw, railX + 3) : Math.max(270, railX - 3 - bw);

          ctx.fillStyle = isLight ? "rgba(252, 250, 246, 0.92)" : "rgba(18, 19, 24, 0.90)";
          ctx.fillRect(bx, y, bw, bh);
          if (it.dashed) { ctx.strokeStyle = it.color; ctx.setLineDash([3, 2]); ctx.strokeRect(bx, y, bw, bh); ctx.setLineDash([]); }
          else { ctx.fillStyle = it.color; ctx.fillRect(isRight ? bx : bx + bw - 2, y, 2, bh); }
          ctx.textAlign = "left"; ctx.textBaseline = "top";
          ctx.fillStyle = isLight ? "#1a1917" : "#eceae4"; ctx.fillText(it.title, bx + 6, y + 3);
          if (it.detail) { ctx.fillStyle = isLight ? "#646159" : "#9a9890"; ctx.fillText(it.detail, bx + 6, y + 15); }
        }
      };

      renderRailSide(leftCalls, false);
      renderRailSide(rightCalls, true);
      ctx.restore();
    }
  }

  global.NanopnpSceneV10 = NanopnpSceneV10;
})(window);
