import { ShieldGlyph, OilCoolerGlyph, DiscBrakeGlyph, NetworkGlyph } from './icons.jsx'
import './Assurances.css'

const ITEMS = [
  {
    Icon: ShieldGlyph,
    label: '5 Años o 60,000 km',
    desc: 'La garantía más extensa del mercado ecuatoriano con respaldo oficial Quilmotors.',
  },
  {
    Icon: OilCoolerGlyph,
    label: 'Inyección & Aceite',
    desc: 'Alimentación electrónica FI y radiador de aceite para máximo rendimiento en costa y sierra.',
  },
  {
    Icon: DiscBrakeGlyph,
    label: 'Seguridad Activa ABS',
    desc: 'Disco delantero de 276 mm con ABS antibloqueo, disco trasero de 220 mm y luces estacionarias.',
  },
  {
    Icon: NetworkGlyph,
    label: 'Repuestos & Talleres',
    desc: 'Red nacional de concesionarios, talleres autorizados y repuestos genuinos en todo el Ecuador.',
  },
]

export default function Assurances() {
  return (
    <section className="assurances" id="assurances">
      <div className="shell">
        <ul className="assurances__row">
          {ITEMS.map(({ Icon, label, desc }, i) => (
            <li key={label} data-reveal style={{ '--i': i }}>
              <Icon className="assurances__icon" />
              <h3 className="assurances__label">{label}</h3>
              <p className="assurances__copy">{desc}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
