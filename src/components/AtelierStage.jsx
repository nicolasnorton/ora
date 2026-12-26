import { useEffect, useRef, useState } from 'react'
import {
  ATELIER_FRAMES,
  ATELIER_CHAPTER_FRAMES,
  useFrameSequence,
  resolveFrame,
} from '../hooks/useFrameSequence'
import { usePrefersReducedMotion } from '../hooks/usePrefersReducedMotion'
import { ArrowLong } from './icons.jsx'
import './AtelierStage.css'

const CHAPTERS = ATELIER_FRAMES / ATELIER_CHAPTER_FRAMES // 2
const CHAPTER_VH = 160

const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v)
const easeOut = (t) => 1 - Math.pow(1 - t, 3)

const STEPS = [
  {
    no: '01',
    name: 'Termodinámica 4V',
    meta: 'Cabezote de 4 válvulas y radiador de aceite validados en banco dinamométrico',
  },
  {
    no: '02',
    name: 'Ciclística & ABS',
    meta: 'Calibración de frenado ABS de 276 mm y monoamortiguador de 7 posiciones',
  },
  {
    no: '03',
    name: 'Certificación 60,000 km',
    meta: 'Protocolo de resistencia respaldado por 5 años de garantía en Ecuador',
  },
]

export default function AtelierStage({ theme = 'dark' }) {
  const reduced = usePrefersReducedMotion()
  const [armed, setArmed] = useState(false)

  const { framesRef } = useFrameSequence({
    dir: theme === 'light' ? 'atelier-light' : 'atelier',
    total: ATELIER_FRAMES,
    enabled: armed,
  })

  const stageRef = useRef(null)
  const canvasRef = useRef(null)
  const chapterRefs = useRef([])
  const barRef = useRef(null)

  useEffect(() => {
    const stage = stageRef.current
    if (!stage || armed) return
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setArmed(true)
          io.disconnect()
        }
      },
      { rootMargin: '150% 0px' },
    )
    io.observe(stage)
    return () => io.disconnect()
  }, [armed])

  useEffect(() => {
    const stage = stageRef.current
    const canvas = canvasRef.current
    if (!stage || !canvas) return

    const ctx = canvas.getContext('2d', { alpha: false })
    let raf = 0
    let lastFrame = -1
    let needsRedraw = true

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

    const draw = (index) => {
      const img = resolveFrame(framesRef.current, index)
      if (!img) return false
      const cw = canvas.width
      const ch = canvas.height
      const isMobile = cw / ch < 1.1
      const focusX = isMobile ? 0.38 : 0.5
      const focusY = isMobile ? 0.38 : 0.5
      const scale = Math.max(cw / img.width, ch / img.height)
      const w = img.width * scale
      const h = img.height * scale
      ctx.fillStyle = theme === 'light' ? '#f6f5f1' : '#06070a'
      ctx.fillRect(0, 0, cw, ch)
      ctx.drawImage(img, (cw - w) * focusX, (ch - h) * focusY, w, h)
      return true
    }

    const render = () => {
      raf = requestAnimationFrame(render)

      const travel = stage.offsetHeight - window.innerHeight
      const scrolled = clamp(-stage.getBoundingClientRect().top, 0, travel)
      const p = travel > 0 ? scrolled / travel : 0

      const frame = Math.min(
        ATELIER_FRAMES - 1,
        Math.round(p * (ATELIER_FRAMES - 1)),
      )
      if (frame !== lastFrame || needsRedraw) {
        const drew = draw(frame)
        if (drew) {
          lastFrame = frame
          needsRedraw = false
        }
      }

      const scaled = p * CHAPTERS
      chapterRefs.current.forEach((el, i) => {
        if (!el) return
        const lp = clamp(scaled - i, 0, 1)
        const fadeIn = i === 0 ? 1 : clamp(lp / 0.22, 0, 1)
        const fadeOut = clamp((1 - lp) / 0.22, 0, 1)
        const opacity = Math.min(fadeIn, fadeOut)
        el.style.opacity = opacity.toFixed(3)
        el.style.pointerEvents = opacity > 0.6 ? 'auto' : 'none'
        if (!reduced) {
          const rise = (1 - easeOut(fadeIn)) * 34 - (1 - easeOut(fadeOut)) * 34
          el.style.transform = 'translate3d(0,' + rise.toFixed(2) + 'px,0)'
        }
      })

      if (barRef.current) {
        barRef.current.style.transform = 'scaleX(' + p.toFixed(4) + ')'
      }
    }

    const onResize = () => {
      sizeCanvas()
      needsRedraw = true
    }

    sizeCanvas()
    window.addEventListener('resize', onResize)
    raf = requestAnimationFrame(render)

    return () => {
      cancelAnimationFrame(raf)
      window.removeEventListener('resize', onResize)
    }
  }, [framesRef, reduced, theme])

  const setChapter = (i) => (el) => {
    chapterRefs.current[i] = el
  }

  return (
    <section
      className="atelier"
      id="atelier"
      ref={stageRef}
      style={{ height: CHAPTERS * CHAPTER_VH + 'vh' }}
      aria-label="Centro de Innovación y Tecnología (CIT) — Banco de Pruebas Hero MotoCorp"
    >
      <div className="atelier__pin">
        <canvas className="atelier__canvas" ref={canvasRef} aria-hidden="true" />

        {/* ----------------------------- 01 - CREED ---------------------- */}
        <article className="a-chapter a-chapter--creed" ref={setChapter(0)}>
          <div className="a-chapter__inner">
            <div className="a-chapter__scrim-box atelier__telemetry-card">
              <h2 className="atelier__title">
                <span>La potencia</span>
                <span>no es un accesorio.</span>
                <span>Es nuestra</span>
                <span>arquitectura.</span>
              </h2>
              <a className="ghost-btn atelier__cta" href="#collection">
                <span>Configurar mi Hunk 160R 4V</span>
                <ArrowLong className="ghost-btn__arrow" />
              </a>
            </div>
          </div>
        </article>

        {/* ----------------------------- 02 - THE BENCH ------------------ */}
        <article className="a-chapter a-chapter--bench" ref={setChapter(1)}>
          <div className="a-chapter__inner">
            <div className="a-chapter__scrim-box atelier__telemetry-card">
              <p className="eyebrow">Centro de I+D CIT Jaipur · Hero MotoCorp</p>
              <h2 className="atelier__title atelier__title--sm">
                <span>Cada milímetro</span>
                <span>probado al límite.</span>
              </h2>
              <ol className="bench-list">
                {STEPS.map((step) => (
                  <li key={step.no}>
                    <span className="bench-list__no">{step.no}</span>
                    <span className="bench-list__text">
                      <strong>{step.name}</strong>
                      <small>{step.meta}</small>
                    </span>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        </article>

        <div className="atelier__progress" aria-hidden="true">
          <span ref={barRef} />
        </div>
      </div>
    </section>
  )
}
