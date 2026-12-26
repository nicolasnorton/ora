import './Marquee.css'

const WORDS = [
  '0 A 60 KM/H EN 4.4 SEGUNDOS',
  '163.24 CC · 4 VÁLVULAS OHC',
  '16.63 HP @ 8,500 RPM',
  'REFRIGERACIÓN POR ACEITE',
  'FRENOS ABS 276 MM',
  'TABLERO DIGITAL CON CONECTIVIDAD',
  'GARANTÍA 5 AÑOS O 60,000 KM',
  'HERO MOTOCORP ECUADOR',
]

/* A quiet transition strip between the pinned stage and the page proper, so
   the scroll does not slam from full-bleed footage straight into a grid. */
export default function Marquee() {
  const run = [...WORDS, ...WORDS]

  return (
    <div className="marquee" aria-hidden="true">
      <div className="marquee__track">
        {[0, 1].map((copy) => (
          <span className="marquee__run" key={copy}>
            {run.map((word, i) => (
              <span className="marquee__word" key={copy + '-' + i}>
                {word}
                <i />
              </span>
            ))}
          </span>
        ))}
      </div>
    </div>
  )
}
