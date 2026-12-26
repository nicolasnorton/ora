import { useState } from 'react'
import { ArrowLong, ArrowUpRight, HeroCrest } from './icons.jsx'
import './Footer.css'

const COLUMNS = [
  {
    title: 'Modelos & Ficha',
    links: [
      { label: 'Hunk 160R 4V · Naked', href: '#top' },
      { label: 'Ficha Técnica Oficial (PDF)', href: '/official/FichaTecnicaHunk160R4V.pdf', external: true },
      { label: 'Manual de Usuario (PDF)', href: '/official/manualUsuario-Hunk160R4V.pdf', external: true },
      { label: 'Garantía 5 Años / 60,000 km', href: '#assurances' },
    ],
  },
  {
    title: 'Red Oficial Ecuador',
    links: [
      { label: 'Concesionarios Quito & Sierra', href: '#contact' },
      { label: 'Agencias Guayaquil & Costa', href: '#contact' },
      { label: 'Cuenca, Austro & Sur', href: '#contact' },
      { label: 'Talleres Autorizados Hero', href: '#assurances' },
    ],
  },
  {
    title: 'Soporte & Finanzas',
    links: [
      { label: 'Repuestos Genuinos Hero', href: '#assurances' },
      { label: 'Planes de Crédito Directo', href: '#cotizador' },
      { label: 'Simulador de Cuotas $3,565', href: '#cotizador' },
      { label: 'Atención al Cliente WhatsApp', href: '#cotizador' },
    ],
  },
]

const currentYear = new Date().getFullYear()

export default function Footer({ theme = 'dark' }) {
  const [submitted, setSubmitted] = useState(false)
  const [quoteData, setQuoteData] = useState({
    nombre: '',
    telefono: '',
    ciudad: 'Quito',
    color: 'neon',
    modalidad: 'credito',
  })

  const handleSubmit = (e) => {
    e.preventDefault()
    setSubmitted(true)
  }

  const isLight = theme === 'light'
  const logoSrc = isLight ? '/official/hero-logo-light.png' : '/official/hero-logo.png'
  const logoSrcSet = isLight
    ? '/official/hero-logo-light@2x.png 2x'
    : '/official/hero-logo@2x.png 2x'

  return (
    <footer className="footer" id="contact">
      <div className="shell">
        {/* Interactive Cotizador en 1 Minuto Form Block */}
        <section className="footer__quote-box" id="cotizador" data-reveal>
          <div className="footer__quote-header">
            <span className="eyebrow">Atención Inmediata Hero MotoCorp Ecuador</span>
            <h2 className="footer__quote-title">Cotizador en 1 Minuto</h2>
            <p className="footer__quote-sub">
              Estrena tu <strong>Hero Hunk 160R 4V</strong> a precio oficial de <strong>$3,565 USD</strong>.
              Completa tus datos y un asesor especializado te enviará la propuesta de financiamiento a tu WhatsApp.
            </p>
          </div>

          {submitted ? (
            <div className="footer__quote-success">
              <div className="quote-success-badge">✓</div>
              <h3 className="quote-success-title">¡Cotización Registrada con Éxito!</h3>
              <p className="quote-success-text">
                Estimado(a) <strong>{quoteData.nombre || 'Motero'}</strong>, hemos recibido tu solicitud para la{' '}
                <strong>
                  Hero Hunk 160R 4V ({quoteData.color === 'neon' ? 'Azul - Lima Neón' : 'Negro - Rojo Racing'})
                </strong>{' '}
                en la ciudad de <strong>{quoteData.ciudad}</strong>.
              </p>
              <p className="quote-success-meta">
                Un asesor oficial te escribirá al <strong>{quoteData.telefono}</strong> con la tabla de cuotas y
                los requisitos para aprobación inmediata.
              </p>
              <button
                type="button"
                className="solid-btn"
                onClick={() => setSubmitted(false)}
                style={{ marginTop: '1.25rem' }}
              >
                <span>Cotizar Otra Configuración</span>
              </button>
            </div>
          ) : (
            <form className="footer__quote-form" onSubmit={handleSubmit}>
              <div className="footer__form-grid">
                <div className="f-field">
                  <label htmlFor="f-nombre">Nombre y Apellidos</label>
                  <input
                    id="f-nombre"
                    type="text"
                    required
                    autoComplete="name"
                    placeholder="Ej. Andrés Paredes"
                    value={quoteData.nombre}
                    onChange={(e) => setQuoteData({ ...quoteData, nombre: e.target.value })}
                  />
                </div>

                <div className="f-field">
                  <label htmlFor="f-tel">Cédula o Celular WhatsApp</label>
                  <input
                    id="f-tel"
                    type="tel"
                    required
                    autoComplete="tel"
                    inputMode="tel"
                    placeholder="Ej. 098 765 4321 / 1712345678"
                    value={quoteData.telefono}
                    onChange={(e) => setQuoteData({ ...quoteData, telefono: e.target.value })}
                  />
                </div>

                <div className="f-field">
                  <label htmlFor="f-ciudad">Ciudad en Ecuador</label>
                  <select
                    id="f-ciudad"
                    value={quoteData.ciudad}
                    onChange={(e) => setQuoteData({ ...quoteData, ciudad: e.target.value })}
                  >
                    <option value="Quito">Quito (Pichincha)</option>
                    <option value="Guayaquil">Guayaquil (Guayas)</option>
                    <option value="Cuenca">Cuenca (Azuay)</option>
                    <option value="Ambato">Ambato (Tungurahua)</option>
                    <option value="Santo Domingo">Santo Domingo de los Tsáchilas</option>
                    <option value="Manta">Manta (Manabí)</option>
                    <option value="Portoviejo">Portoviejo (Manabí)</option>
                    <option value="Loja">Loja</option>
                    <option value="Machala">Machala (El Oro)</option>
                    <option value="Riobamba">Riobamba (Chimborazo)</option>
                    <option value="Ibarra">Ibarra (Imbabura)</option>
                    <option value="Esmeraldas">Esmeraldas</option>
                    <option value="Quevedo">Quevedo (Los Ríos)</option>
                  </select>
                </div>

                <div className="f-field">
                  <label htmlFor="f-color">Color Preferido</label>
                  <select
                    id="f-color"
                    value={quoteData.color}
                    onChange={(e) => setQuoteData({ ...quoteData, color: e.target.value })}
                  >
                    <option value="neon">Azul - Lima Neón (Edición Pro)</option>
                    <option value="rojo">Negro - Rojo (Hero Racing)</option>
                  </select>
                </div>

                <div className="f-field f-field--full">
                  <label htmlFor="f-modalidad">Modalidad de Adquisición</label>
                  <select
                    id="f-modalidad"
                    value={quoteData.modalidad}
                    onChange={(e) => setQuoteData({ ...quoteData, modalidad: e.target.value })}
                  >
                    <option value="credito">Crédito Directo Quilmotors (Desde $98/mes con entrada)</option>
                    <option value="contado">Pago de Contado ($3,565 USD Incluye IVA)</option>
                    <option value="tarjeta">Diferido con Tarjeta de Crédito (Hasta 24 meses)</option>
                  </select>
                </div>
              </div>

              <div className="footer__form-footer">
                <span className="footer__form-guarantee">
                  <HeroCrest className="footer__form-guarantee-icon" />
                  <span>Incluye 5 años o 60,000 km de garantía oficial + kit de bienvenida</span>
                </span>
                <button type="submit" className="solid-btn footer__submit-btn">
                  <span>Solicitar Cotización Inmediata</span>
                  <ArrowLong className="solid-btn__arrow" />
                </button>
              </div>
            </form>
          )}
        </section>

        {/* Brand & Directory Links */}
        <div className="footer__top">
          <div className="footer__brand" data-reveal>
            <img
              src={logoSrc}
              srcSet={logoSrcSet}
              alt="Hero MotoCorp"
              className="footer__logo-img"
              width="108"
              height="36"
            />
            <span className="footer__city">ECUADOR · QUILMOTORS S.A.</span>
            <p className="footer__blurb">
              Líder mundial en movilidad de dos ruedas. En Ecuador, la Hero Hunk 160R 4V redefine
              el segmento naked de 160cc con 4 válvulas, refrigeración por aceite y la garantía
              más extensa del país.
            </p>
          </div>

          <nav className="footer__cols" aria-label="Enlaces de Pie">
            {COLUMNS.map((col, i) => (
              <div key={col.title} data-reveal style={{ '--i': i + 1 }}>
                <h3 className="eyebrow">{col.title}</h3>
                <ul>
                  {col.links.map((link) => (
                    <li key={link.label}>
                      <a
                        href={link.href}
                        {...(link.external ? { target: '_blank', rel: 'noreferrer' } : {})}
                      >
                        <span>{link.label}</span>
                        {link.external && <ArrowUpRight className="footer__ext-icon" />}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
        </div>

        {/* Legal Credits */}
        <div className="footer__legal">
          <p>© {currentYear} Hero MotoCorp Ecuador · Quilmotors S.A. Todos los derechos reservados.</p>
          <ul>
            <li>
              <a href="#top">Aviso Legal</a>
            </li>
            <li>
              <a href="#assurances">Términos de Garantía</a>
            </li>
            <li>
              <a href="#cotizador">Política de Privacidad</a>
            </li>
          </ul>
        </div>
      </div>
    </footer>
  )
}
