import { useState, useRef, useEffect, useCallback } from 'react'
import { ArrowLong, ArrowUpRight, Play, Rotate360Glyph } from './icons.jsx'
import './NewCollection.css'

const TOTAL_360_FRAMES = 24
const PX_PER_FRAME = 16
const FRICTION = 0.92 // per 60fps tick

const wrapAngle = (a) => {
  const m = a % TOTAL_360_FRAMES
  return m < 0 ? m + TOTAL_360_FRAMES : m
}

async function decode360Frame(index) {
  const url = `/official/360/Hunk160R4V(${index + 1}).webp`
  if (typeof createImageBitmap === 'function') {
    const res = await fetch(url)
    if (!res.ok) return null
    const blob = await res.blob()
    return createImageBitmap(blob)
  }
  return new Promise((resolve) => {
    const img = new Image()
    img.decoding = 'async'
    img.onload = () => resolve(img)
    img.onerror = () => resolve(null)
    img.src = url
  })
}

export default function NewCollection() {
  const [viewMode, setViewMode] = useState('360') // '360' | 'neon' | 'rojo'
  const [preloadArmed, setPreloadArmed] = useState(false)

  const sectionRef = useRef(null)
  const canvasRef = useRef(null)
  const readoutRef = useRef(null)
  const bitmapsRef = useRef(new Array(TOTAL_360_FRAMES).fill(null))
  const angleRef = useRef(0) // continuous float in [0, 24)
  const velocityRef = useRef(0) // frames per second
  const draggingRef = useRef(false)
  const lastXRef = useRef(0)
  const lastMoveTsRef = useRef(0)
  const rafRef = useRef(0)
  const lastTsRef = useRef(0)
  const drawFrameRef = useRef(() => {})

  // Defer 360° preload until the user scrolls near this section
  useEffect(() => {
    const el = sectionRef.current
    if (!el || preloadArmed) return
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setPreloadArmed(true)
          io.disconnect()
        }
      },
      { rootMargin: '120% 0px' },
    )
    io.observe(el)
    return () => io.disconnect()
  }, [preloadArmed])

  const drawCanvas = useCallback((settled = true) => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    const cw = Math.round(canvas.clientWidth * dpr)
    const ch = Math.round(canvas.clientHeight * dpr)
    if (cw === 0 || ch === 0) return
    if (canvas.width !== cw || canvas.height !== ch) {
      canvas.width = cw
      canvas.height = ch
    }

    const frames = bitmapsRef.current
    const a = wrapAngle(angleRef.current)
    const i0 = Math.floor(a) % TOTAL_360_FRAMES
    const i1 = (i0 + 1) % TOTAL_360_FRAMES
    const frac = a - Math.floor(a)

    // Find nearest decoded frame if still loading
    const findFrame = (idx) => {
      if (frames[idx]) return frames[idx]
      for (let d = 1; d < TOTAL_360_FRAMES; d += 1) {
        if (frames[(idx - d + TOTAL_360_FRAMES) % TOTAL_360_FRAMES]) {
          return frames[(idx - d + TOTAL_360_FRAMES) % TOTAL_360_FRAMES]
        }
        if (frames[(idx + d) % TOTAL_360_FRAMES]) {
          return frames[(idx + d) % TOTAL_360_FRAMES]
        }
      }
      return null
    }

    const img0 = frames[i0]
    const img1 = frames[i1]
    const fallback = img0 || img1 || findFrame(i0)
    if (!fallback) return

    ctx.clearRect(0, 0, cw, ch)

    const blit = (img, alpha) => {
      const iw = img.width || 1080
      const ih = img.height || 720
      const scale = Math.min(cw / iw, ch / ih)
      const w = iw * scale
      const h = ih * scale
      ctx.globalAlpha = alpha
      ctx.drawImage(img, (cw - w) * 0.5, (ch - h) * 0.5, w, h)
    }

    // Smooth sub-frame crossfade only while rotating; razor-sharp snap when settled
    if (!settled && img0 && img1 && frac > 0.03 && frac < 0.97) {
      blit(img0, 1 - frac * 0.9)
      blit(img1, frac)
      ctx.globalAlpha = 1
    } else {
      const exact = frac >= 0.5 && img1 ? img1 : img0 || fallback
      blit(exact, 1)
    }

    if (readoutRef.current) {
      const num = ((Math.round(a) % TOTAL_360_FRAMES) + TOTAL_360_FRAMES) % TOTAL_360_FRAMES + 1
      const label = `Arrastra horizontalmente para girar 360° · Cuadro ${num} / ${TOTAL_360_FRAMES}`
      if (readoutRef.current.textContent !== label) {
        readoutRef.current.textContent = label
      }
    }
  }, [])

  useEffect(() => {
    drawFrameRef.current = drawCanvas
  }, [drawCanvas])

  const startLoop = useCallback(() => {
    if (rafRef.current) return
    const tick = (ts) => {
      rafRef.current = 0
      const dt = lastTsRef.current ? Math.min(0.05, (ts - lastTsRef.current) / 1000) : 1 / 60
      lastTsRef.current = ts

      let active = draggingRef.current

      if (!draggingRef.current) {
        if (Math.abs(velocityRef.current) > 0.15) {
          angleRef.current = wrapAngle(angleRef.current + velocityRef.current * dt)
          velocityRef.current *= Math.pow(FRICTION, dt * 60)
          active = true
        } else {
          // Gently ease onto the nearest crisp integer frame when coasting ends
          velocityRef.current = 0
          const target = Math.round(angleRef.current)
          const diff = target - angleRef.current
          if (Math.abs(diff) > 0.01) {
            angleRef.current = wrapAngle(angleRef.current + diff * (1 - Math.exp(-14 * dt)))
            active = true
          } else {
            angleRef.current = wrapAngle(target)
          }
        }
      }

      drawFrameRef.current(!active)

      if (active) {
        rafRef.current = requestAnimationFrame(tick)
      } else {
        lastTsRef.current = 0
      }
    }
    rafRef.current = requestAnimationFrame(tick)
  }, [])

  // Pre-decode all 24 lossless WebP frames into ImageBitmaps (zero flicker, zero lag)
  useEffect(() => {
    if (!preloadArmed) return
    let cancelled = false
    const frames = bitmapsRef.current
    const queue = Array.from({ length: TOTAL_360_FRAMES }, (_, i) => i).filter(
      (i) => !frames[i],
    )
    let cursor = 0
    const POOL = 4

    const worker = async () => {
      while (!cancelled && cursor < queue.length) {
        const i = queue[cursor]
        cursor += 1
        try {
          const bmp = await decode360Frame(i)
          if (cancelled) {
            bmp?.close?.()
            return
          }
          frames[i] = bmp
          if (i === 0 || i === Math.round(wrapAngle(angleRef.current))) {
            drawFrameRef.current(!draggingRef.current && Math.abs(velocityRef.current) < 0.15)
          }
        } catch {
          /* ignore single frame error */
        }
      }
    }

    Array.from({ length: POOL }, worker)
    return () => {
      cancelled = true
    }
  }, [preloadArmed])

  // Redraw when returning to 360 mode or resizing
  useEffect(() => {
    if (viewMode !== '360') return
    const onResize = () => drawFrameRef.current(true)
    onResize()
    window.addEventListener('resize', onResize, { passive: true })
    return () => window.removeEventListener('resize', onResize)
  }, [viewMode])

  useEffect(() => {
    const bitmaps = bitmapsRef.current
    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current)
      bitmaps.forEach((bmp, i) => {
        bmp?.close?.()
        bitmaps[i] = null
      })
    }
  }, [])

  const handlePointerDown = (e) => {
    if (viewMode !== '360') return
    if (e.target.closest('.collection__controls')) return
    draggingRef.current = true
    velocityRef.current = 0
    lastXRef.current = e.clientX
    lastMoveTsRef.current = performance.now()
    try {
      e.currentTarget.setPointerCapture(e.pointerId)
    } catch {
      /* ignore if capture unsupported */
    }
    startLoop()
  }

  const handlePointerMove = useCallback(
    (e) => {
      if (!draggingRef.current || viewMode !== '360') return
      const now = performance.now()
      const dx = e.clientX - lastXRef.current
      const dt = Math.max(0.008, (now - lastMoveTsRef.current) / 1000)
      const deltaFrames = dx / PX_PER_FRAME
      angleRef.current = wrapAngle(angleRef.current + deltaFrames)
      // Exponentially smoothed velocity (frames/sec) for silky flick inertia
      const instVel = deltaFrames / dt
      velocityRef.current = velocityRef.current * 0.35 + instVel * 0.65
      lastXRef.current = e.clientX
      lastMoveTsRef.current = now
      startLoop()
    },
    [viewMode, startLoop],
  )

  const handlePointerUp = useCallback((e) => {
    if (!draggingRef.current) return
    draggingRef.current = false
    try {
      if (e?.pointerId != null && e.currentTarget.hasPointerCapture?.(e.pointerId)) {
        e.currentTarget.releasePointerCapture(e.pointerId)
      }
    } catch {
      /* ignore */
    }
    // Cap peak flick speed so inertia feels weighty and controlled
    velocityRef.current = Math.max(-28, Math.min(28, velocityRef.current))
    startLoop()
  }, [startLoop])

  const handleKeyDown = (e) => {
    if (viewMode !== '360') return
    if (e.key === 'ArrowLeft') {
      e.preventDefault()
      velocityRef.current = -10
      startLoop()
    } else if (e.key === 'ArrowRight') {
      e.preventDefault()
      velocityRef.current = 10
      startLoop()
    }
  }

  return (
    <section className="collection" id="collection" ref={sectionRef}>
      {/* Interactive 360 & Color Configurator Media Stage */}
      <div className="collection__media" data-reveal>
        <div
          className="collection__stage-wrap"
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={handlePointerUp}
          onPointerCancel={handlePointerUp}
          onKeyDown={handleKeyDown}
          tabIndex={viewMode === '360' ? 0 : -1}
          role="application"
          aria-label="Visor interactivo 360 grados Hero Hunk 160R 4V. Arrastra o usa las flechas izquierda y derecha."
        >
          {viewMode === '360' ? (
            <div className="collection__viewer-360">
              <div className="collection__canvas-wrap">
                <canvas
                  ref={canvasRef}
                  className="collection__bike-canvas"
                  aria-hidden="true"
                />
                <div className="collection__floor-shadow" aria-hidden="true" />
              </div>
              <div className="collection__drag-hint">
                <Rotate360Glyph className="collection__drag-icon" />
                <span ref={readoutRef}>
                  Arrastra horizontalmente para girar 360° · Cuadro 1 / {TOTAL_360_FRAMES}
                </span>
              </div>
            </div>
          ) : viewMode === 'neon' ? (
            <div className="collection__viewer-still">
              <img
                src="/official/Hunk160R-4VPro_verdeNeon.png"
                alt="Hero Hunk 160R 4V Pro Azul y Verde Lima Neón"
                className="collection__bike-img"
                decoding="async"
              />
              <span className="collection__color-pill">Edición Azul - Lima Neón · $3,565 USD</span>
            </div>
          ) : (
            <div className="collection__viewer-still">
              <img
                src="/official/Hunk160R-4VPro_negroRojo.png"
                alt="Hero Hunk 160R 4V Negro y Rojo Racing"
                className="collection__bike-img"
                decoding="async"
              />
              <span className="collection__color-pill">Edición Negro - Rojo Racing · $3,565 USD</span>
            </div>
          )}

          {/* Controls Bar */}
          <div className="collection__controls">
            <button
              type="button"
              className={'config-btn' + (viewMode === '360' ? ' is-active' : '')}
              onClick={() => setViewMode('360')}
            >
              <Rotate360Glyph className="config-btn__icon" />
              <span>Giro 360°</span>
            </button>
            <button
              type="button"
              className={'config-btn' + (viewMode === 'neon' ? ' is-active' : '')}
              onClick={() => setViewMode('neon')}
            >
              <span className="config-btn__dot config-btn__dot--neon" />
              <span>Azul / Lima Neón</span>
            </button>
            <button
              type="button"
              className={'config-btn' + (viewMode === 'rojo' ? ' is-active' : '')}
              onClick={() => setViewMode('rojo')}
            >
              <span className="config-btn__dot config-btn__dot--rojo" />
              <span>Negro / Rojo</span>
            </button>
          </div>
        </div>
      </div>

      {/* Editorial Content on Paper Background */}
      <div className="collection__body">
        <div className="collection__inner">
          <span className="eyebrow" style={{ color: 'rgba(18, 21, 27, 0.65)' }}>
            Gama Oficial Ecuador · $3,565 USD
          </span>
          <h2 className="collection__title" data-reveal>
            Configurador & Gama Oficial
          </h2>

          <blockquote className="collection__note" data-reveal style={{ '--i': 1 }}>
            <p>
              Diseñada para los motociclistas que exigen aceleración contundente,
              maniobrabilidad y tecnología de punta. Explora la Hunk 160R 4V en giro
              360°, selecciona tu combinación cromática preferida y descarga la
              documentación técnica de fábrica.
            </p>
          </blockquote>

          <div className="collection__cards">
            <figure data-reveal style={{ '--i': 2 }}>
              <img
                src="/stills/collection-a.webp"
                alt="Tablero Invertido — Indicador de marcha y llamadas"
                loading="lazy"
                decoding="async"
              />
              <figcaption>Tablero Invertido — Indicador de marcha y llamadas</figcaption>
            </figure>
            <figure data-reveal style={{ '--i': 3 }}>
              <img
                src="/stills/collection-b.webp"
                alt="Motor 4 Válvulas — 16.63 HP con radiador de aceite"
                loading="lazy"
                decoding="async"
              />
              <figcaption>Motor 4 Válvulas — 16.63 HP con radiador de aceite</figcaption>
            </figure>
          </div>

          {/* Official Document Downloads & Video Link */}
          <div className="collection__docs" data-reveal style={{ '--i': 4 }}>
            <a
              href="/official/FichaTecnicaHunk160R4V.pdf"
              target="_blank"
              rel="noreferrer"
              className="doc-link"
            >
              <ArrowUpRight className="doc-link__icon" />
              <span>Ficha Técnica Oficial (PDF)</span>
            </a>
            <a
              href="/official/manualUsuario-Hunk160R4V.pdf"
              target="_blank"
              rel="noreferrer"
              className="doc-link"
            >
              <ArrowUpRight className="doc-link__icon" />
              <span>Manual de Usuario (PDF)</span>
            </a>
            <a
              href="https://youtu.be/RtKBw22PHco"
              target="_blank"
              rel="noreferrer"
              className="doc-link doc-link--video"
            >
              <Play className="doc-link__icon" />
              <span>Ver Video Oficial</span>
            </a>
          </div>

          <div className="collection__action-row" data-reveal style={{ '--i': 5 }}>
            <a className="solid-btn collection__cta" href="#contact">
              <span>Cotizar mi Hunk 160R 4V</span>
              <ArrowLong className="solid-btn__arrow" />
            </a>
          </div>
        </div>
      </div>
    </section>
  )
}
