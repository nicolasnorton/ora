import { useEffect, useRef, useState } from 'react'
import { usePrefersReducedMotion } from '../hooks/usePrefersReducedMotion'
import { ArrowLong, Close, HeroCrest } from './icons.jsx'
import './FeaturedTimepieces.css'

const PRODUCTS = [
  {
    image: '/products/01.webp',
    brand: 'Hero MotoCorp · Urbana Naked',
    model: 'Edición Negro - Rojo Racing',
    ref: 'HR-160R-NR',
    price: '$3,565 USD',
    badge: 'PVP Oficial Ecuador',
    isEdition: true,
    status: 'Disponible',
    tone: 'ok',
    specs: ['163.24 cc 4V', '16.63 HP', 'ABS 276 mm', '146 kg'],
    details:
      'Acabado negro mate y carbón con acentos rojo Hero Racing. Motor 4 válvulas de 16.63 HP, refrigeración por radiador de aceite y frenos de disco lobulado con sistema antibloqueo ABS.',
  },
  {
    image: '/products/02.webp',
    brand: 'Hero MotoCorp · Edición Pro',
    model: 'Edición Azul - Lima Neón',
    ref: 'HR-160R-AL',
    price: '$3,565 USD',
    badge: 'PVP Oficial Ecuador',
    isEdition: true,
    status: 'Disponible',
    tone: 'ok',
    specs: ['163.24 cc 4V', 'Edición Neón', 'Tablero Invertido', 'Full LED'],
    details:
      'Diseño de alto impacto en azul deportivo con contrastes verde lima neón. Equipada con pantalla LCD en negativo, conectividad Bluetooth, óptica LED robótica y llanta trasera radial.',
  },
  {
    image: '/products/03.webp',
    brand: 'Ingeniería Motriz',
    model: 'Motor OHC 4 Válvulas FI',
    ref: 'ENG-163-4V',
    metric: '16.63 HP @ 8,500 rpm',
    badge: 'DE SERIE · INCLUIDO',
    isEdition: false,
    status: 'De Serie',
    tone: 'ok',
    specs: ['66.5 × 47.0 mm', 'Compresión 10.10:1', 'Inyección FI', '5 Velocidades'],
    details:
      'Planta motriz monocilíndrica de 4 válvulas OHC y 163.24 cc. Desarrolla 16.63 HP a 8,500 rpm y 14.6 Nm de torque a 6,500 rpm con inyección programada y aceleración 0 a 60 en 4.4 segundos.',
  },
  {
    image: '/products/04.webp',
    brand: 'Ciclística & Seguridad',
    model: 'Horquilla KYB 37 mm & ABS',
    ref: 'SUS-KYB-37',
    metric: 'KYB 37 mm / ABS 276 mm',
    badge: 'DE SERIE · INCLUIDO',
    isEdition: false,
    status: 'De Serie',
    tone: 'ok',
    specs: ['USD 37 mm · Disco 276 mm', 'Horquilla Invertida KYB', 'ABS Monocanal', 'Precisión en Curvas'],
    details:
      'Horquilla telescópica invertida KYB de 37 mm dorada anodizada para rigidez torsional superior en frenadas y curvas, acoplada a disco lobulado petaloide de 276 mm con ABS monocanal antibloqueo.',
  },
  {
    image: '/products/05.webp',
    brand: 'Instrumentación LCD',
    model: 'Tablero Digital Invertido',
    ref: 'HUD-LCD-BT',
    metric: 'Bluetooth Hero Connect',
    badge: 'DE SERIE · INCLUIDO',
    isEdition: false,
    status: 'De Serie',
    tone: 'ok',
    specs: ['Alerta de Llamadas', 'Indicador de Marcha', 'Tacómetro Digital', 'Brillo Ajustable'],
    details:
      'Consola 100% digital con panel LCD invertido en negativo para lectura óptima bajo sol directo. Integra indicador de marcha engranada, tacómetro, velocímetro, odómetro parcial y alertas móviles.',
  },
  {
    image: '/products/06.webp',
    brand: 'Gestión Térmica',
    model: 'Refrigeración Aire / Aceite',
    ref: 'COOL-OIL-4C',
    metric: 'Radiador 4-Core FI',
    badge: 'DE SERIE · INCLUIDO',
    isEdition: false,
    status: 'De Serie',
    tone: 'ok',
    specs: ['Radiador Dedicado', 'Filtro Centrífugo', '1,150 ml Capacidad', 'Alta Durabilidad'],
    details:
      'Sistema mixto de enfriamiento por aire inducido y radiador de aceite frontal de 4 núcleos. Mantiene la estabilidad térmica del lubricante en trayectos prolongados y tráfico urbano intenso.',
  },
  {
    image: '/products/07.webp',
    brand: 'Chasis & Amortiguación',
    model: 'Suspensión & Llanta Radial',
    ref: 'SUS-7P-130',
    metric: 'Monoshock 7 Posiciones',
    badge: 'DE SERIE · INCLUIDO',
    isEdition: false,
    status: 'De Serie',
    tone: 'ok',
    specs: ['Monoshock 7 Pasos', 'Del. 100/80-17', 'Tras. 130/70 R17 Radial', 'Sellomáticas'],
    details:
      'Suspensión trasera monoamortiguador regulable en 7 niveles de precarga, acoplada a una llanta radial trasera de 130/70 R17 sin cámara para máxima adherencia en curvas y asfaltos irregulares.',
  },
  {
    image: '/products/08.webp',
    brand: 'Óptica & Visibilidad',
    model: 'Iluminación 100% LED + Hazard',
    ref: 'LED-DRL-H',
    metric: 'Full LED Firma H',
    badge: 'DE SERIE · INCLUIDO',
    isEdition: false,
    status: 'De Serie',
    tone: 'ok',
    specs: ['Faro Robótico LED', 'Stop Firma H', 'Luces Estacionarias', 'DRL Diurno'],
    details:
      'Conjunto óptico frontal LED de diseño robótico con luces diurnas DRL, faro posterior con la icónica firma en "H" de Hero MotoCorp e intermitentes de emergencia (hazard) integrados de serie.',
  },
]

const PIN_VH = 300
const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v)

export default function FeaturedTimepieces() {
  const reduced = usePrefersReducedMotion()
  const sectionRef = useRef(null)
  const trackRef = useRef(null)
  const viewportRef = useRef(null)
  const washRef = useRef(null)
  const barRef = useRef(null)
  const cardRefs = useRef([])
  const [activeModal, setActiveModal] = useState(null)

  useEffect(() => {
    const section = sectionRef.current
    const track = trackRef.current
    const viewport = viewportRef.current
    if (!section || !track || !viewport) return

    const narrow = window.matchMedia('(max-width: 900px)')
    let raf = 0
    let lastX = null

    const isStatic = () => narrow.matches || reduced

    const clearTransforms = () => {
      track.style.transform = ''
      if (washRef.current) washRef.current.style.transform = ''
      cardRefs.current.forEach((el) => {
        if (el) el.style.transform = ''
      })
      lastX = null
    }

    const render = () => {
      raf = 0

      if (isStatic()) {
        if (lastX !== null) clearTransforms()
        return
      }

      const travel = section.offsetHeight - window.innerHeight
      const scrolled = clamp(-section.getBoundingClientRect().top, 0, travel)
      const p = travel > 0 ? scrolled / travel : 0

      const distance = Math.max(0, track.scrollWidth - viewport.clientWidth)
      const x = -p * distance
      if (x !== lastX) {
        track.style.transform = 'translate3d(' + x.toFixed(2) + 'px,0,0)'

        if (washRef.current) {
          washRef.current.style.transform =
            'translate3d(' + (x * 0.28).toFixed(2) + 'px,0,0)'
        }
        cardRefs.current.forEach((el, i) => {
          if (!el) return
          const lag = (i % 3) * 18 * (1 - p)
          el.style.transform = 'translate3d(0,' + lag.toFixed(2) + 'px,0)'
        })
        if (barRef.current) {
          barRef.current.style.transform = 'scaleX(' + p.toFixed(4) + ')'
        }
        lastX = x
      }
    }

    const schedule = () => {
      if (!raf) raf = requestAnimationFrame(render)
    }

    const onChange = () => {
      clearTransforms()
      schedule()
    }
    narrow.addEventListener('change', onChange)
    window.addEventListener('scroll', schedule, { passive: true })
    window.addEventListener('resize', schedule, { passive: true })
    schedule()

    return () => {
      if (raf) cancelAnimationFrame(raf)
      narrow.removeEventListener('change', onChange)
      window.removeEventListener('scroll', schedule)
      window.removeEventListener('resize', schedule)
    }
  }, [reduced])

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') setActiveModal(null)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  return (
    <section
      className="featured"
      id="featured"
      ref={sectionRef}
      style={{ height: PIN_VH + 'vh' }}
      data-static={reduced ? '' : undefined}
      aria-label="Subsistemas & Especificaciones Hero Hunk 160R 4V"
    >
      <div className="featured__pin">
        <span className="featured__wash" ref={washRef} aria-hidden="true">
          HUNK 160R 4V
        </span>

        <div className="shell featured__head">
          <div>
            <span className="eyebrow">Ingeniería & Variantes</span>
            <h2 className="featured__title">Subsistemas & Ediciones</h2>
          </div>
          <a className="featured__all" href="#collection">
            <span>Configurador & Ficha</span>
            <ArrowLong className="featured__all-arrow" />
          </a>
        </div>

        <div className="featured__viewport" ref={viewportRef}>
          <ul className="featured__track" ref={trackRef}>
            {PRODUCTS.map((p, i) => (
              <li
                className="p-card"
                key={p.ref}
                ref={(el) => {
                  cardRefs.current[i] = el
                }}
                onClick={() => setActiveModal(p)}
                style={{ cursor: 'pointer' }}
              >
                <div className="p-card__plate">
                  <img src={p.image} alt={p.brand + ' ' + p.model} loading="lazy" decoding="async" />
                  <span className="p-card__index" aria-hidden="true">
                    {String(i + 1).padStart(2, '0')}
                  </span>
                </div>

                <div className="p-card__body">
                  <h3 className="p-card__brand">{p.brand}</h3>
                  <p className="p-card__model">{p.model}</p>
                  <p className="p-card__ref">{p.ref}</p>

                  <div className="p-card__price-row">
                    {p.isEdition ? (
                      <>
                        <span className="p-card__price">{p.price}</span>
                        <span className="p-card__price-badge">{p.badge}</span>
                      </>
                    ) : (
                      <>
                        <span className="p-card__metric-val">{p.metric}</span>
                        <span className="p-card__serie-badge">{p.badge}</span>
                      </>
                    )}
                  </div>

                  <ul className="p-card__spec-tags">
                    {p.specs.map((spec) => (
                      <li key={spec}>{spec}</li>
                    ))}
                  </ul>
                </div>

                <div className="p-card__foot">
                  <span className={'p-card__status is-' + p.tone}>
                    {p.status}
                    <i aria-hidden="true" />
                  </span>
                  <button
                    className="p-card__go"
                    aria-label={'Ver ficha técnica de ' + p.model}
                    onClick={(e) => {
                      e.stopPropagation()
                      setActiveModal(p)
                    }}
                  >
                    <ArrowLong className="p-card__go-arrow" />
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="shell">
          <div className="featured__progress" aria-hidden="true">
            <span ref={barRef} />
          </div>
        </div>
      </div>

      {/* Quick View Tech Dialog Modal */}
      {activeModal && (
        <div
          className="product-modal"
          role="dialog"
          aria-modal="true"
          aria-label={activeModal.model}
        >
          <div className="product-modal__backdrop" onClick={() => setActiveModal(null)} />
          <div className="product-modal__dialog">
            <button
              className="product-modal__close"
              onClick={() => setActiveModal(null)}
              aria-label="Cerrar modal"
            >
              <Close className="nav__glyph" />
            </button>

            <div className="product-modal__media">
              <img src={activeModal.image} alt={activeModal.model} />
            </div>

            <div className="product-modal__info">
              <div className="product-modal__head">
                <span className="eyebrow">{activeModal.brand}</span>
                <span className="product-modal__ref">{activeModal.ref}</span>
              </div>
              <h3 className="product-modal__title">{activeModal.model}</h3>

              <div className="product-modal__price-wrap">
                {activeModal.isEdition ? (
                  <>
                    <span className="product-modal__price">{activeModal.price}</span>
                    <span className="product-modal__price-badge">{activeModal.badge}</span>
                  </>
                ) : (
                  <>
                    <span className="product-modal__metric-val">{activeModal.metric}</span>
                    <span className="product-modal__serie-badge">{activeModal.badge}</span>
                  </>
                )}
              </div>

              <p className="product-modal__desc">{activeModal.details}</p>

              <div className="product-modal__specs-wrap">
                <h4 className="eyebrow">Especificaciones Destacadas</h4>
                <ul className="product-modal__specs-list">
                  {activeModal.specs.map((sp) => (
                    <li key={sp}>
                      <HeroCrest className="product-modal__crest-icon" />
                      <span>{sp}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="product-modal__actions">
                <a
                  className="solid-btn"
                  href="#collection"
                  onClick={() => setActiveModal(null)}
                >
                  <span>Cotizar en Configurador</span>
                  <ArrowLong className="solid-btn__arrow" />
                </a>
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  )
}
