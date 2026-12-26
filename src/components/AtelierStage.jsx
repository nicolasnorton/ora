import { useEffect, useRef, useState } from 'react'
import {
  ATELIER_FRAMES,
  ATELIER_CHAPTER_FRAMES,
  useFrameSequence,
  resolveFramePair,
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

  const { framesRef, subscribe } = useFrameSequence({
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
    let lastTs = 0
    let targetP = 0
    let currentP = 0
    let initialized = false
    let lastKey = ''
    let needsRedraw = true

    const isHardCut = (aIdx, bIdx) => aIdx <= 59 && bIdx >= 60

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
      const focusX = isMobile ? 0.38 : 0.5
      const focusY = isMobile ? 0.38 : 0.5
      const scale = Math.max(cw / img.width, ch / img.height)
      const w = img.width * scale
      const h = img.height * scale
      ctx.globalAlpha = alpha
      ctx.drawImage(img, (cw - w) * focusX, (ch - h) * focusY, w, h)
    }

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

    const readTarget = () => {
      const travel = stage.offsetHeight - window.innerHeight
      const scrolled = clamp(-stage.getBoundingClientRect().top, 0, travel)
      return travel > 0 ? scrolled / travel : 0
    }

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

      const floatFrame = currentP * (ATELIER_FRAMES - 1)
      const drew = draw(floatFrame, settled)
      if (drew) needsRedraw = false

      const scaled = currentP * CHAPTERS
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
        barRef.current.style.transform = 'scaleX(' + currentP.toFixed(4) + ')'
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
