import { useState, useRef, useEffect, useCallback } from 'react'
import { ArrowLong, ArrowUpRight, Play, Rotate360Glyph } from './icons.jsx'
import './NewCollection.css'

const TOTAL_360_FRAMES = 24

export default function NewCollection() {
  const [viewMode, setViewMode] = useState('360') // '360' | 'neon' | 'rojo'
  const [currentFrame, setCurrentFrame] = useState(1)
  const [preloadArmed, setPreloadArmed] = useState(false)
  const sectionRef = useRef(null)
  const isDraggingRef = useRef(false)
  const startXRef = useRef(0)
  const startFrameRef = useRef(1)

  // Defer 360° sequence preload until the user scrolls near this section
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

  // Preload 360° lossless WebP frames with small concurrency pool (frame 1 first)
  useEffect(() => {
    if (!preloadArmed) return
    let cancelled = false
    const queue = Array.from({ length: TOTAL_360_FRAMES }, (_, idx) => idx + 1)
    let cursor = 0
    const POOL = 4
    const loadOne = (i) =>
      new Promise((resolve) => {
        const img = new Image()
        img.decoding = 'async'
        img.onload = resolve
        img.onerror = resolve
        img.src = `/official/360/Hunk160R4V(${i}).webp`
      })
    const worker = async () => {
      while (!cancelled && cursor < queue.length) {
        const i = queue[cursor]
        cursor += 1
        await loadOne(i)
      }
    }
    Array.from({ length: POOL }, worker)
    return () => {
      cancelled = true
    }
  }, [preloadArmed])

  const handlePointerDown = (e) => {
    if (viewMode !== '360') return
    isDraggingRef.current = true
    startXRef.current = e.clientX || (e.touches && e.touches[0]?.clientX) || 0
    startFrameRef.current = currentFrame
  }

  const handlePointerMove = useCallback(
    (e) => {
      if (!isDraggingRef.current || viewMode !== '360') return
      const clientX = e.clientX || (e.touches && e.touches[0]?.clientX) || 0
      const deltaX = clientX - startXRef.current
      // Sensitivity: ~15px per frame
      const frameDelta = Math.floor(deltaX / 14)
      let nextFrame = ((startFrameRef.current - 1 + frameDelta) % TOTAL_360_FRAMES) + 1
      if (nextFrame < 1) nextFrame += TOTAL_360_FRAMES
      setCurrentFrame(nextFrame)
    },
    [viewMode],
  )

  const handlePointerUp = () => {
    isDraggingRef.current = false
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
          onPointerLeave={handlePointerUp}
          onTouchStart={handlePointerDown}
          onTouchMove={handlePointerMove}
          onTouchEnd={handlePointerUp}
        >
          {viewMode === '360' ? (
            <div className="collection__viewer-360">
              <img
                src={`/official/360/Hunk160R4V(${currentFrame}).webp`}
                alt={`Hero Hunk 160R 4V vista interactiva 360 cuadro ${currentFrame}`}
                className="collection__bike-img"
                draggable={false}
                loading="lazy"
                decoding="async"
              />
              <div className="collection__drag-hint">
                <Rotate360Glyph className="collection__drag-icon" />
                <span>Arrastra horizontalmente para girar 360° · Cuadro {currentFrame} / 24</span>
              </div>
            </div>
          ) : viewMode === 'neon' ? (
            <div className="collection__viewer-still">
              <img
                src="/official/Hunk160R-4VPro_verdeNeon.png"
                alt="Hero Hunk 160R 4V Pro Azul y Verde Lima Neón"
                className="collection__bike-img"
              />
              <span className="collection__color-pill">Edición Azul - Lima Neón · $3,565 USD</span>
            </div>
          ) : (
            <div className="collection__viewer-still">
              <img
                src="/official/Hunk160R-4VPro_negroRojo.png"
                alt="Hero Hunk 160R 4V Negro y Rojo Racing"
                className="collection__bike-img"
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
