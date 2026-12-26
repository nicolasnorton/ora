import { useEffect, useState } from 'react'
import { Menu, Close, ArrowLong, HeroCrest, Sun, Moon } from './icons.jsx'
import './Navbar.css'

const LINKS = [
  { label: 'Arquitectura 4V', href: '#top' },
  { label: 'Especificaciones', href: '#featured' },
  { label: 'Pilares de Ingeniería', href: '#maisons' },
  { label: 'Garantía 5 Años', href: '#assurances' },
  { label: 'Colores & Ficha', href: '#collection' },
  { label: 'Banco de Pruebas CIT', href: '#atelier' },
]

export default function Navbar({ theme = 'dark', onToggleTheme }) {
  const [open, setOpen] = useState(false)
  const [lifted, setLifted] = useState(false)
  const [quoteOpen, setQuoteOpen] = useState(false)
  const [selectedColor, setSelectedColor] = useState('neon') // 'neon' | 'rojo'
  const [submitted, setSubmitted] = useState(false)
  const [formData, setFormData] = useState({
    nombre: '',
    telefono: '',
    ciudad: 'Quito',
    financiamiento: 'credito',
  })

  useEffect(() => {
    const onScroll = () => setLifted(window.scrollY > 24)
    onScroll()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => window.removeEventListener('scroll', onScroll)
  }, [])

  useEffect(() => {
    document.body.style.overflow = open || quoteOpen ? 'hidden' : ''
    return () => {
      document.body.style.overflow = ''
    }
  }, [open, quoteOpen])

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') {
        setOpen(false)
        setQuoteOpen(false)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const handleQuoteSubmit = (e) => {
    e.preventDefault()
    setSubmitted(true)
    setTimeout(() => {
      // keep open with success state
    }, 400)
  }

  const closeQuote = () => {
    setQuoteOpen(false)
    setSubmitted(false)
  }

  const isLight = theme === 'light'
  const logoSrc = isLight ? '/official/hero-logo-light.png' : '/official/hero-logo.png'
  const logoSrcSet = isLight
    ? '/official/hero-logo-light@2x.png 2x'
    : '/official/hero-logo@2x.png 2x'

  return (
    <>
      <header className={'nav' + (lifted ? ' is-lifted' : '')}>
        <button
          className="nav__icon nav__menu"
          onClick={() => setOpen(true)}
          aria-label="Abrir menú de navegación"
          aria-expanded={open}
        >
          <Menu className="nav__glyph" />
        </button>

        <a className="nav__brand" href="#top" aria-label="Hero MotoCorp — Hunk 160R 4V · Ecuador">
          <img
            src={logoSrc}
            srcSet={logoSrcSet}
            alt="Hero MotoCorp"
            className="nav__logo-img"
            width="90"
            height="30"
          />
          <span className="nav__city">HUNK 160R 4V · ECUADOR</span>
        </a>

        <div className="nav__actions">
          {onToggleTheme && (
            <button
              className="nav__icon nav__theme-btn"
              onClick={onToggleTheme}
              aria-label={
                isLight
                  ? 'Cambiar a modo oscuro (Obsidian Dark)'
                  : 'Cambiar a modo claro (Studio White)'
              }
              title={isLight ? 'Modo Oscuro' : 'Modo Claro'}
            >
              {isLight ? <Moon className="nav__glyph" /> : <Sun className="nav__glyph" />}
            </button>
          )}

          <button
            className="nav__cta-btn"
            onClick={() => setQuoteOpen(true)}
            aria-label="Cotizar · $3,565 — Hero Hunk 160R 4V Ecuador"
          >
            <span>Cotizar · $3,565</span>
          </button>
        </div>
      </header>

      {/* Full-screen Drawer Menu */}
      <div
        className={'menu' + (open ? ' is-open' : '')}
        {...(open ? {} : { inert: '' })}
      >
        <div className="menu__bar">
          <span className="eyebrow">Navegación</span>
          <div className="menu__bar-actions">
            {onToggleTheme && (
              <button
                className="nav__icon nav__theme-btn"
                onClick={onToggleTheme}
                aria-label={isLight ? 'Cambiar a modo oscuro' : 'Cambiar a modo claro'}
                title={isLight ? 'Modo Oscuro' : 'Modo Claro'}
              >
                {isLight ? <Moon className="nav__glyph" /> : <Sun className="nav__glyph" />}
              </button>
            )}
            <button
              className="nav__icon"
              onClick={() => setOpen(false)}
              aria-label="Cerrar menú"
            >
              <Close className="nav__glyph" />
            </button>
          </div>
        </div>

        <nav className="menu__links" aria-label="Principal">
          {LINKS.map((link, i) => (
            <a
              key={link.label}
              href={link.href}
              onClick={() => setOpen(false)}
              style={{ '--i': i }}
            >
              <span className="menu__no">{String(i + 1).padStart(2, '0')}</span>
              <span className="menu__label">{link.label}</span>
            </a>
          ))}
        </nav>

        <div className="menu__cta-box">
          <button
            className="solid-btn menu__btn"
            onClick={() => {
              setOpen(false)
              setQuoteOpen(true)
            }}
          >
            <span>Cotizar Ahora · $3,565 USD</span>
            <ArrowLong className="solid-btn__arrow" />
          </button>
        </div>

        <footer className="menu__foot">
          <p className="eyebrow">Quilmotors · Distribuidor Oficial Hero MotoCorp Ecuador</p>
          <p className="eyebrow">Av. 10 de Agosto & Naciones Unidas · Quito, Ecuador</p>
        </footer>
      </div>

      {/* Interactive Quick Quote & Test Ride Modal */}
      {quoteOpen && (
        <div className="quote-modal" role="dialog" aria-modal="true" aria-label="Cotizar Hero Hunk 160R 4V">
          <div className="quote-modal__backdrop" onClick={closeQuote} />
          <div className="quote-modal__card">
            <button
              className="quote-modal__close"
              onClick={closeQuote}
              aria-label="Cerrar cotizador"
            >
              <Close className="nav__glyph" />
            </button>

            <div className="quote-modal__grid">
              <div className="quote-modal__visual">
                <div className="quote-modal__badge">
                  <HeroCrest className="quote-modal__badge-icon" />
                  <span>PRECIO OFICIAL ECUADOR</span>
                </div>
                <div className="quote-modal__price-tag">
                  <span className="quote-modal__currency">$</span>
                  <span className="quote-modal__num">3,565</span>
                  <span className="quote-modal__tax">USD (Incluye IVA)</span>
                </div>
                <div className="quote-modal__preview">
                  <img
                    src={
                      selectedColor === 'neon'
                        ? '/stills/hero-hunk-neon-matte.png'
                        : '/stills/hero-hunk-racing-red.png'
                    }
                    alt={
                      selectedColor === 'neon'
                        ? 'Hero Hunk 160R 4V Azul y Lima Neón'
                        : 'Hero Hunk 160R 4V Negro y Rojo Racing'
                    }
                    className="quote-modal__bike-img"
                    width="320"
                    height="180"
                  />
                </div>
                <div className="quote-modal__color-pick">
                  <span className="eyebrow">Color Seleccionado</span>
                  <div className="quote-modal__swatches">
                    <button
                      type="button"
                      className={'swatch-btn' + (selectedColor === 'neon' ? ' is-active' : '')}
                      onClick={() => setSelectedColor('neon')}
                    >
                      <span className="swatch-btn__dot swatch-btn__dot--neon" />
                      <span>Azul / Lima Neón</span>
                    </button>
                    <button
                      type="button"
                      className={'swatch-btn' + (selectedColor === 'rojo' ? ' is-active' : '')}
                      onClick={() => setSelectedColor('rojo')}
                    >
                      <span className="swatch-btn__dot swatch-btn__dot--rojo" />
                      <span>Negro / Rojo Racing</span>
                    </button>
                  </div>
                </div>
                <ul className="quote-modal__quick-specs">
                  <li>Motor: <strong>163cc OHC 4V Oil-Cooled</strong></li>
                  <li>Potencia: <strong>16.63 HP @ 8,500 rpm</strong></li>
                  <li>Frenos: <strong>ABS Monocanal 276mm</strong></li>
                  <li>Garantía: <strong>5 Años / 60,000 km</strong></li>
                </ul>
              </div>

              <div className="quote-modal__form-side">
                {submitted ? (
                  <div className="quote-modal__success">
                    <div className="quote-success-badge">✓</div>
                    <h3>¡Solicitud Enviada!</h3>
                    <p>
                      Gracias <strong>{formData.nombre || 'estimado cliente'}</strong>. Un asesor oficial de
                      Hero MotoCorp / Quilmotors te contactará de inmediato por WhatsApp al{' '}
                      <strong>{formData.telefono}</strong> con la corrida de crédito para{' '}
                      <strong>{formData.ciudad}</strong>.
                    </p>
                    <button
                      type="button"
                      className="solid-btn"
                      onClick={closeQuote}
                      style={{ marginTop: '1.5rem' }}
                    >
                      <span>Entendido</span>
                    </button>
                  </div>
                ) : (
                  <>
                    <span className="eyebrow">Atención Inmediata</span>
                    <h3 className="quote-modal__title">Cotiza tu Hunk 160R 4V</h3>
                    <p className="quote-modal__desc">
                      Respuesta oficial en menos de 15 minutos en horario comercial. Sin compromiso.
                    </p>

                    <form className="quote-modal__form" onSubmit={handleQuoteSubmit}>
                      <div className="modal-field">
                        <label htmlFor="m-nombre">Nombre y Apellidos</label>
                        <input
                          id="m-nombre"
                          type="text"
                          required
                          placeholder="Tu nombre completo"
                          value={formData.nombre}
                          onChange={(e) => setFormData({ ...formData, nombre: e.target.value })}
                        />
                      </div>

                      <div className="modal-field">
                        <label htmlFor="m-telefono">Teléfono / WhatsApp</label>
                        <input
                          id="m-telefono"
                          type="tel"
                          required
                          placeholder="099 123 4567"
                          value={formData.telefono}
                          onChange={(e) => setFormData({ ...formData, telefono: e.target.value })}
                        />
                      </div>

                      <div className="modal-field">
                        <label htmlFor="m-ciudad">Ciudad en Ecuador</label>
                        <select
                          id="m-ciudad"
                          value={formData.ciudad}
                          onChange={(e) => setFormData({ ...formData, ciudad: e.target.value })}
                        >
                          <option value="Quito">Quito / Pichincha</option>
                          <option value="Guayaquil">Guayaquil / Guayas</option>
                          <option value="Cuenca">Cuenca / Azuay</option>
                          <option value="Santo Domingo">Santo Domingo</option>
                          <option value="Ambato">Ambato / Tungurahua</option>
                          <option value="Manta">Manta / Portoviejo</option>
                          <option value="Machala">Machala / El Oro</option>
                          <option value="Loja">Loja</option>
                          <option value="Otra">Otra Ciudad</option>
                        </select>
                      </div>

                      <div className="modal-field">
                        <label htmlFor="m-financiamiento">Modalidad de Adquisición</label>
                        <select
                          id="m-financiamiento"
                          value={formData.financiamiento}
                          onChange={(e) =>
                            setFormData({ ...formData, financiamiento: e.target.value })
                          }
                        >
                          <option value="credito">Crédito Directo / Bancario (Cuotas)</option>
                          <option value="contado">Pago de Contado ($3,565)</option>
                          <option value="tarjeta">Tarjeta de Crédito (Meses sin intereses)</option>
                          <option value="test-ride">Agendar Test Ride Primero</option>
                        </select>
                      </div>

                      <button type="submit" className="solid-btn" style={{ marginTop: '0.5rem' }}>
                        <span>Solicitar Cotización por WhatsApp</span>
                        <ArrowLong className="solid-btn__arrow" />
                      </button>
                    </form>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
