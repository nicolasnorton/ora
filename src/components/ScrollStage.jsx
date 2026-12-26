import { useEffect, useRef } from 'react'
import {
  TOTAL_FRAMES,
  CHAPTER_FRAMES,
  FPS,
  resolveFramePair,
} from '../hooks/useFrameSequence'
import { usePrefersReducedMotion } from '../hooks/usePrefersReducedMotion'
import {
  ArrowLong,
  EngineGlyph,
  Movement,
  SealCheck,
  Play,
} from './icons.jsx'
import './ScrollStage.css'

const CHAPTERS = TOTAL_FRAMES / CHAPTER_FRAMES // 4
const CHAPTER_VH = 185 // scroll distance per 2.5s chapter -> ~3vh per frame
const CLIP_SECONDS = TOTAL_FRAMES / FPS

const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v)
const easeOut = (t) => 1 - Math.pow(1 - t, 3)

/** Timecode for the HUD, e.g. 00:04.21 */
function timecode(seconds) {
  const m = Math.floor(seconds / 60)
  const s = Math.floor(seconds % 60)
  const cs = Math.floor((seconds * 100) % 100)
  const pad = (n) => String(n).padStart(2, '0')
  return pad(m) + ':' + pad(s) + '.' + pad(cs)
}

const CHAPTER_LABELS = [
  '01 Hero',
  '02 Chasis',
  '03 Despiece',
  '04 Motor 4V',
]

const MOTOR_STATS = [
  { metric: 'hp', initial: '0.0', unit: 'HP', label: '16.63 HP @ 8,500 rpm' },
  { metric: 'rpm', initial: '0', unit: 'RPM', label: 'Corte de potencia' },
  { metric: 'nm', initial: '0.0', unit: 'Nm', label: 'Torque @ 6,500 rpm' },
  { metric: 'accel', initial: '0.0s', unit: '', label: 'De 0 a 60 km/h' },
]

export default function ScrollStage({ framesRef, subscribe, started, theme = 'dark' }) {
  const reduced = usePrefersReducedMotion()

  const stageRef = useRef(null)
  const canvasRef = useRef(null)
  const chapterRefs = useRef([])
  const railFillRef = useRef(null)
  const railIndexRef = useRef(null)
  const timecodeRef = useRef(null)
  const frameReadoutRef = useRef(null)
  const progressBarRef = useRef(null)
  const countUpRefs = useRef([])

  useEffect(() => {
    const stage = stageRef.current
    const canvas = canvasRef.current
    if (!stage || !canvas) return

    const ctx = canvas.getContext('2d', { alpha: false })
    let raf = 0
    let lastTs = 0
    let targetP = 0
    let currentP = 0
    let initialized = false
    let lastChapter = -1
    let lastKey = ''
    let needsRedraw = true

    // Hard chapter transition cut (never crossfade across frame 179 -> 180)
    const isHardCut = (aIdx, bIdx) => aIdx <= 179 && bIdx >= 180

    /* --- canvas sizing ---------------------------------------------------- */
    const sizeCanvas = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      const w = Math.round(canvas.clientWidth * dpr)
      const h = Math.round(canvas.clientHeight * dpr)
      if (canvas.width !== w || canvas.height !== h) {
        canvas.width = w
        canvas.height = h
        needsRedraw = true
      }
    }

    const drawCover = (img, alpha) => {
      const cw = canvas.width
      const ch = canvas.height
      const isMobile = cw / ch < 1.1
      const focusX = isMobile ? 0.62 : 0.5
      const focusY = isMobile ? 0.35 : 0.5
      const scale = Math.max(cw / img.width, ch / img.height)
      const w = img.width * scale
      const h = img.height * scale
      ctx.globalAlpha = alpha
      ctx.drawImage(img, (cw - w) * focusX, (ch - h) * focusY, w, h)
    }

    /* --- cover-fit draw with smooth sub-frame blending -------------------- */
    const draw = (floatIndex, settled) => {
      const pair = resolveFramePair(framesRef.current, floatIndex)
      if (!pair) return false
      const { a, b, aIdx, bIdx, t } = pair
      const canBlend =
        !reduced &&
        !settled &&
        b &&
        b !== a &&
        bIdx - aIdx <= 2 &&
        !isHardCut(aIdx, bIdx) &&
        t > 0.02 &&
        t < 0.98

      const key = `${aIdx}:${canBlend ? `${bIdx}:${t.toFixed(2)}` : '0'}`
      if (key === lastKey && !needsRedraw) return true

      ctx.globalAlpha = 1
      ctx.fillStyle = theme === 'light' ? '#f6f5f1' : '#06070a'
      ctx.fillRect(0, 0, canvas.width, canvas.height)

      if (canBlend) {
        drawCover(a, 1)
        drawCover(b, t)
        ctx.globalAlpha = 1
      } else {
        drawCover(t >= 0.5 && b ? b : a, 1)
      }
      lastKey = key
      return true
    }

    /* --- compute target scroll progress ----------------------------------- */
    const readTarget = () => {
      const travel = stage.offsetHeight - window.innerHeight
      const scrolled = clamp(-stage.getBoundingClientRect().top, 0, travel)
      return travel > 0 ? scrolled / travel : 0
    }

    /* --- critically-damped lerp loop (stops completely when settled) ------- */
    const render = (ts) => {
      raf = 0
      const dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 1 / 60
      lastTs = ts

      targetP = readTarget()
      if (!initialized || reduced) {
        currentP = targetP
        initialized = true
      } else {
        const alpha = 1 - Math.exp(-12 * dt)
        currentP += (targetP - currentP) * alpha
      }

      const diff = Math.abs(targetP - currentP)
      const settled = diff < 0.00025
      if (settled) currentP = targetP

      const floatFrame = currentP * (TOTAL_FRAMES - 1)
      const frame = Math.min(TOTAL_FRAMES - 1, Math.round(floatFrame))
      const drew = draw(floatFrame, settled)
      if (drew) needsRedraw = false

      // chapter visibility
      const scaled = currentP * CHAPTERS
      const active = Math.min(CHAPTERS - 1, Math.floor(scaled))

      chapterRefs.current.forEach((el, i) => {
        if (!el) return
        const lp = clamp(scaled - i, 0, 1)
        // chapter 01 is fully present at rest: it is the hero on first paint
        const fadeIn = i === 0 ? 1 : clamp(lp / 0.18, 0, 1)
        const fadeOut = clamp((1 - lp) / 0.2, 0, 1)
        const opacity = Math.min(fadeIn, fadeOut)
        el.style.opacity = opacity.toFixed(3)
        el.style.pointerEvents = opacity > 0.6 ? 'auto' : 'none'
        if (!reduced) {
          const rise = (1 - easeOut(fadeIn)) * 40 - (1 - easeOut(fadeOut)) * 40
          el.style.transform = 'translate3d(0,' + rise.toFixed(2) + 'px,0)'
        }
      })

      // chapter 04's counters tick up as the exploded view opens
      const ch4 = clamp(scaled - 3, 0, 1)
      const countProgress = easeOut(clamp(ch4 / 0.7, 0, 1))
      countUpRefs.current.forEach((el) => {
        if (!el) return
        const metric = el.dataset.metric
        let next = ''
        if (metric === 'hp') {
          next = (16.6 * countProgress).toFixed(1)
        } else if (metric === 'rpm') {
          next = Math.round(8500 * countProgress).toLocaleString('es-EC')
        } else if (metric === 'nm') {
          next = (14.6 * countProgress).toFixed(1)
        } else if (metric === 'accel') {
          next = (4.4 * countProgress).toFixed(1) + 's'
        }
        if (el.textContent !== next) el.textContent = next
      })

      /* HUD */
      if (progressBarRef.current) {
        progressBarRef.current.style.transform = 'scaleX(' + currentP.toFixed(4) + ')'
      }
      if (railFillRef.current) {
        railFillRef.current.style.transform = 'scaleX(' + currentP.toFixed(4) + ')'
      }
      if (active !== lastChapter) {
        lastChapter = active
        if (railIndexRef.current) {
          railIndexRef.current.textContent = CHAPTER_LABELS[active] || String(active + 1).padStart(2, '0')
        }
        stage.dataset.chapter = String(active + 1)
      }
      if (timecodeRef.current) {
        timecodeRef.current.textContent = timecode(currentP * CLIP_SECONDS)
      }
      if (frameReadoutRef.current) {
        frameReadoutRef.current.textContent = String(frame + 1).padStart(3, '0')
      }

      if (!settled) {
        raf = requestAnimationFrame(render)
      } else {
        lastTs = 0
      }
    }

    const schedule = () => {
      if (!raf) raf = requestAnimationFrame(render)
    }

    const onFrameLoaded = () => {
      needsRedraw = true
      schedule()
    }

    const onResize = () => {
      sizeCanvas()
      needsRedraw = true
      lastKey = ''
      schedule()
    }

    const unsub = subscribe ? subscribe(onFrameLoaded) : null

    sizeCanvas()
    window.addEventListener('scroll', schedule, { passive: true })
    window.addEventListener('resize', onResize, { passive: true })
    schedule()

    return () => {
      if (raf) cancelAnimationFrame(raf)
      window.removeEventListener('scroll', schedule)
      window.removeEventListener('resize', onResize)
      if (unsub) unsub()
    }
  }, [framesRef, subscribe, reduced, theme])

  // nudge a redraw once the curtain lifts or theme flips
  useEffect(() => {
    if (started) window.dispatchEvent(new Event('resize'))
  }, [started, theme])

  const setChapter = (i) => (el) => {
    chapterRefs.current[i] = el
  }

  return (
    <section
      className="stage"
      ref={stageRef}
      data-chapter="1"
      style={{ height: CHAPTERS * CHAPTER_VH + 'vh' }}
      aria-label="Hero Hunk 160R 4V arquitectura al descubierto"
    >
      <div className="stage__pin">
        <canvas className="stage__canvas" ref={canvasRef} aria-hidden="true" />

        {/* overall progress through the clip */}
        <div className="stage__progress" aria-hidden="true">
          <span ref={progressBarRef} />
        </div>

        {/* ------------------------------ 01 - HERO ------------------------ */}
        <article className="chapter chapter--hero" ref={setChapter(0)}>
          <div className="chapter__inner">
            <div className="chapter__scrim-box">
              <p className="hero__eyebrow">
                <i className="hero__eyebrow-rule" aria-hidden="true" />
                <EngineGlyph className="hero__eyebrow-glyph" />
                <span>Urbana Naked · 4 Válvulas · $3,565 USD</span>
              </p>

              <h1 className="hero__title">
                <span>De 0 a 60</span>
                <span>en 4.4 segundos.</span>
              </h1>

              <p className="hero__lede">
                Máxima potencia y agilidad en una Naked urbana de 4 válvulas.
                Chasis tubular de cuna dividida, inyección electrónica y
                refrigeración mixta aire-aceite para dominar la ciudad.
              </p>

              <ul className="hero__features">
                <li>
                  <Movement className="hero__feature-icon" />
                  <div>
                    <h2>Motor 163.24 cc OHC 4V</h2>
                    <p>16.63 HP @ 8,500 rpm y 14.6 Nm @ 6,500 rpm con radiador de aceite de 4 núcleos.</p>
                  </div>
                </li>
                <li>
                  <SealCheck className="hero__feature-icon" />
                  <div>
                    <h2>Garantía Líder en Ecuador</h2>
                    <p>Respaldo oficial de 5 años o 60,000 km — la cobertura más extensa del mercado.</p>
                  </div>
                </li>
              </ul>

              <div className="hero__actions">
                <a className="solid-btn hero__cta" href="#featured">
                  <span>Explorar Ingeniería</span>
                  <ArrowLong className="solid-btn__arrow" />
                </a>
                <a
                  className="hero__film"
                  href="/official/FichaTecnicaHunk160R4V.pdf"
                  target="_blank"
                  rel="noreferrer"
                >
                  <Play className="hero__film-icon" />
                  <span>Descargar Ficha Técnica</span>
                </a>
              </div>
            </div>
          </div>

          <p className="hero__cue" aria-hidden="true">
            <span>Scroll</span>
            <i />
          </p>
        </article>

        {/* --------------------------- 02 - CHASIS & CICLÍSTICA -------------- */}
        <article className="chapter chapter--seal" ref={setChapter(1)}>
          <div className="chapter__inner">
            <div className="chapter__scrim-box">
              <p className="eyebrow">Capítulo 02 — Ciclística & Control</p>
              <h2 className="chapter__title">
                <span>La mejor relación</span>
                <span>peso / potencia.</span>
              </h2>
              <p className="chapter__body">
                Con solo 146 kg en orden de marcha y una distancia entre ejes de
                1,329 mm, el chasis tubular de cuna dividida entrega una rigidez
                torsional superior. Adelante, horquilla telescópica hidráulica y
                disco lobulado de 276 mm con ABS monocanal; atrás,
                monoamortiguador ajustable en 7 posiciones.
              </p>
              <ul className="spec-chips">
                <li>ABS Monocanal 276mm</li>
                <li>Monoamortiguador 7 pasos</li>
                <li>146 kg en marcha</li>
                <li>Radial 130/70 R17</li>
              </ul>
            </div>
          </div>
        </article>

        {/* --------------------------- 03 - DESPIECE MECÁNICO --------------- */}
        <article className="chapter chapter--layers" ref={setChapter(2)}>
          <div className="chapter__inner">
            <div className="chapter__scrim-box chapter__scrim-box--right">
              <p className="eyebrow">Capítulo 03 — Despiece Mecánico</p>
              <h2 className="chapter__title">
                <span>Cada componente,</span>
                <span>al descubierto.</span>
              </h2>
              <ol className="layer-list">
                <li>
                  <span className="layer-list__no">01</span>
                  <span className="layer-list__name">Cabezote OHC 4 Válvulas</span>
                  <span className="layer-list__meta">
                    Doble admisión y doble escape para llenado volumétrico óptimo
                  </span>
                </li>
                <li>
                  <span className="layer-list__no">02</span>
                  <span className="layer-list__name">Radiador de Aceite</span>
                  <span className="layer-list__meta">
                    Circuito térmico de 4 núcleos que estabiliza la viscosidad a alto régimen
                  </span>
                </li>
                <li>
                  <span className="layer-list__no">03</span>
                  <span className="layer-list__name">Inyección Electrónica FI</span>
                  <span className="layer-list__meta">
                    Sensores de última generación para respuesta inmediata y eficiencia
                  </span>
                </li>
                <li>
                  <span className="layer-list__no">04</span>
                  <span className="layer-list__name">Frenos de Disco + ABS</span>
                  <span className="layer-list__meta">
                    Disco delantero de 276 mm con ABS y disco trasero de 220 mm
                  </span>
                </li>
              </ol>
            </div>
          </div>
        </article>

        {/* ---------------------------- 04 - PLANTA MOTRIZ -------------------- */}
        <article className="chapter chapter--motor chapter--calibre" ref={setChapter(3)}>
          <div className="chapter__inner">
            <div className="chapter__scrim-box chapter__scrim-box--motor">
              <div className="calibre__head motor__head">
                <p className="eyebrow">Capítulo 04 — Planta Motriz 4 Válvulas</p>
                <h2 className="chapter__title">
                  <span>Motor 163.24 cc 4V OHC.</span>
                </h2>
              </div>
              <dl className="calibre__stats motor__stats">
                {MOTOR_STATS.map((stat, i) => (
                  <div className="calibre__stat motor__stat" key={stat.label}>
                    <dt>
                      <span
                        ref={(el) => {
                          countUpRefs.current[i] = el
                        }}
                        data-metric={stat.metric}
                      >
                        {stat.initial}
                      </span>
                      {stat.unit ? <em>{stat.unit}</em> : null}
                    </dt>
                    <dd>{stat.label}</dd>
                  </div>
                ))}
              </dl>
            </div>
          </div>
        </article>

        {/* ------------------------------- HUD ----------------------------- */}
        <div className="rail" aria-hidden="true">
          <span className="rail__index" ref={railIndexRef}>
            01 Hero
          </span>
          <span className="rail__track">
            <span className="rail__fill" ref={railFillRef} />
          </span>
          <span className="rail__total">04 Motor 4V</span>
        </div>

        <div className="readout" aria-hidden="true">
          <span className="readout__time" ref={timecodeRef}>
            00:00.00
          </span>
          <span className="readout__sep" />
          <span className="readout__label">Cuadro</span>
          <span className="readout__frame" ref={frameReadoutRef}>
            001
          </span>
          <span className="readout__total">/ {TOTAL_FRAMES}</span>
        </div>
      </div>
    </section>
  )
}
