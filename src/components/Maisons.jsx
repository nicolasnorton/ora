import { ArrowLong } from './icons.jsx'
import './Maisons.css'

const PILLARS = [
  {
    image: '/stills/maison-1.webp',
    pillar: 'Pilar 01 · Dinámica',
    title: 'Aceleración Líder',
    stat: '0–60 km/h en 4.4s',
    desc: 'Arquitectura de carrera corta 66.5 × 47.0 mm con 4 válvulas OHC y relación de compresión 10.10:1. Optimiza el flujo volumétrico para un despegue fulgurante en semáforos y avenidas.',
    badge: '16.63 HP @ 8,500 rpm',
  },
  {
    image: '/stills/maison-2.webp',
    pillar: 'Pilar 02 · Maniobrabilidad',
    title: 'Ciclística Urbana',
    stat: 'Chasis de Cuna Dividida',
    desc: 'Distribución balanceada con solo 146 kg de peso en orden de marcha, 1,329 mm de distancia entre ejes y 165 mm de despeje al suelo, calibrados para el asfalto y topografía del Ecuador.',
    badge: '146 kg en Orden de Marcha',
  },
  {
    image: '/stills/maison-3.webp',
    pillar: 'Pilar 03 · Telemetría',
    title: 'Cabina Conectada',
    stat: 'Tablero LCD Invertido',
    desc: 'Instrumentación digital en negativo que garantiza contraste supremo bajo el sol ecuatorial. Integra tacómetro, indicador de marcha, velocímetro, alertas Bluetooth y luces de emergencia.',
    badge: 'Conectividad & Hazard',
  },
  {
    image: '/stills/maison-4.webp',
    pillar: 'Pilar 04 · Confianza',
    title: 'Respaldo Total',
    stat: 'Centro de Tecnología Hero',
    desc: 'Diseñada y testeada en el Centro de Innovación y Tecnología (CIT) en Jaipur y el Hero Tech Centre Germany (TCG). Respaldada en Ecuador con la garantía líder de 5 años o 60,000 km.',
    badge: '5 Años · 60,000 km',
  },
]

export default function Maisons() {
  return (
    <section className="maisons" id="maisons" aria-label="Pilares de Ingeniería & Diseño — Hero Hunk 160R 4V">
      <div className="shell">
        <header className="maisons__head" data-reveal>
          <span className="eyebrow">ADN Urbano · Pilares de Ingeniería</span>
          <h2 className="maisons__title">Pilares de Ingeniería & Diseño</h2>
          <p className="maisons__sub">
            Cuatro fundamentos mecánicos que colocan a la Hero Hunk 160R 4V en la cúspide de su categoría en Ecuador.
          </p>
        </header>

        <ul className="maisons__grid">
          {PILLARS.map((p, i) => (
            <li
              className="m-card maisons__card"
              key={p.title}
              data-reveal
              style={{ '--i': i }}
            >
              <img
                className="m-card__bg maisons__card-bg"
                src={p.image}
                alt={p.title}
                loading="lazy"
                decoding="async"
              />
              <div className="m-card__scrim maisons__card-scrim" />

              <div className="m-card__content">
                <span className="m-card__pillar-tag">{p.pillar}</span>
                <h3 className="m-card__name">{p.title}</h3>
                <span className="m-card__stat">{p.stat}</span>
                <p className="m-card__desc">{p.desc}</p>
                <div className="m-card__badge-pill">{p.badge}</div>
              </div>

              <div className="m-card__hover">
                <span>Ver especificación</span>
                <ArrowLong className="m-card__arrow" />
              </div>
            </li>
          ))}
        </ul>

        <a className="ghost-btn maisons__cta" href="#collection" data-reveal>
          <span>Explorar Ficha Técnica Completa</span>
          <ArrowLong className="ghost-btn__arrow" />
        </a>
      </div>
    </section>
  )
}
