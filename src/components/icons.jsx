/* Inline SVG only - precision vector geometry drawn on a 24/32-unit grid
   with 1px hairlines to match ultra-luxury automotive and moto engineering. */

const base = {
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': true,
  focusable: false,
}

export function ArrowLong({ className }) {
  return (
    <svg className={className} viewBox="0 0 48 12" {...base}>
      <path d="M0 6h45" />
      <path d="M39.5 1.5 45 6l-5.5 4.5" />
    </svg>
  )
}

export function ArrowUpRight({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <path d="M7 17L17 7M7 7h10v10" />
    </svg>
  )
}

export function Menu({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <path d="M3 7h18M3 12h18M3 17h18" />
    </svg>
  )
}

export function Close({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <path d="M5 5l14 14M19 5L5 19" />
    </svg>
  )
}

export function Search({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <circle cx="11" cy="11" r="6.5" />
      <path d="m16 16 4.5 4.5" />
    </svg>
  )
}

export function Bag({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <path d="M5 8h14l-1 12H6L5 8Z" />
      <path d="M9 8V6.5a3 3 0 0 1 6 0V8" />
    </svg>
  )
}

/* --- Hero & Engineering Glyphs -------------------------------------------- */

export function HeroCrest({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      {/* Precision Hero stylized crest geometric lines */}
      <path d="M12 2.5L20 7v6.5c0 4.5-3.5 8-8 9-4.5-1-8-4.5-8-9V7l8-4.5z" />
      <path d="M12 6.5v11M8 10l4-3 4 3M8 14.5l4 3 4-3" />
    </svg>
  )
}

export function EngineGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      {/* 4V OHC cylinder & cooling fin motif */}
      <path d="M6 5h12v4H6z" />
      <path d="M4 9h16v3H4z" />
      <path d="M5 12h14v7H5z" />
      <path d="M8 19v3M16 19v3" />
      <path d="M9 14.5h6" />
      <circle cx="12" cy="7" r="1.2" fill="currentColor" />
    </svg>
  )
}

export function PistonGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <rect x="6" y="3" width="12" height="10" rx="1.5" />
      <path d="M6 6.5h12M6 9.5h12" />
      <path d="M10 13v5l-2 3M14 13v5l2 3" />
      <circle cx="12" cy="15" r="1.5" />
    </svg>
  )
}

/* Alias WatchGlyph to EngineGlyph so any legacy call renders a precision engine */
export function WatchGlyph(props) {
  return <EngineGlyph {...props} />
}

export function Movement({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      {/* 4-Valve Camshaft / Tachometer motif */}
      <circle cx="12" cy="12" r="8.5" />
      <path d="M12 12l4-3" />
      <circle cx="12" cy="12" r="1.8" />
      <path d="M12 4.5v1.8M19.5 12h-1.8M12 19.5v-1.8M4.5 12h1.8" />
    </svg>
  )
}

export function Play({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <circle cx="12" cy="12" r="9.2" />
      <path d="M10 8.6 15.6 12 10 15.4Z" />
    </svg>
  )
}
export const PlayTriangle = Play

/* --- Assurances & Specs --------------------------------------------------- */

export function SealCheck({ className }) {
  return (
    <svg className={className} viewBox="0 0 32 32" {...base}>
      <circle cx="16" cy="16" r="11" />
      <path d="m11 16.2 3.4 3.3L21 12.8" />
    </svg>
  )
}
export const CheckSeal = SealCheck

export function ShieldGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 32 32" {...base}>
      <path d="M16 4l10 4.5v8c0 6.5-4.5 11.5-10 13-5.5-1.5-10-6.5-10-13v-8L16 4z" />
      <path d="m11.5 15.5 3.2 3.2 6.3-6.4" />
    </svg>
  )
}

export function OilCoolerGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 32 32" {...base}>
      <rect x="5" y="8" width="22" height="16" rx="2" />
      <path d="M10 8v16M14 8v16M18 8v16M22 8v16" />
      <path d="M27 12h2v8h-2M5 12H3v8h2" />
    </svg>
  )
}

export function DiscBrakeGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 32 32" {...base}>
      <circle cx="16" cy="16" r="11" />
      <circle cx="16" cy="16" r="4.5" />
      <circle cx="16" cy="8.5" r="1" fill="currentColor" />
      <circle cx="23.5" cy="16" r="1" fill="currentColor" />
      <circle cx="16" cy="23.5" r="1" fill="currentColor" />
      <circle cx="8.5" cy="16" r="1" fill="currentColor" />
      <path d="M22 6a12 12 0 0 1 5 7l-4 1.5" />
    </svg>
  )
}

export function NetworkGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 32 32" {...base}>
      <circle cx="16" cy="10" r="3.5" />
      <circle cx="8" cy="23" r="3.5" />
      <circle cx="24" cy="23" r="3.5" />
      <path d="M14 13l-4 7M18 13l4 7M12 23h8" />
    </svg>
  )
}

export function CompassGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <circle cx="12" cy="12" r="9" />
      <polygon points="12 4 15 12 12 20 9 12" />
    </svg>
  )
}

export function SparkGlyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <path d="M12 2v20M2 12h20M5 5l14 14M19 5L5 19" />
    </svg>
  )
}

export function Rotate360Glyph({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <path d="M21 12a9 9 0 1 1-2.6-6.4L21 8" />
      <path d="M21 3v5h-5" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  )
}

export function Sun({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
    </svg>
  )
}

export function Moon({ className }) {
  return (
    <svg className={className} viewBox="0 0 24 24" {...base}>
      <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
    </svg>
  )
}

/* Keeping legacy aliases for any existing references */
export function Shipping(props) {
  return <OilCoolerGlyph {...props} />
}

export function Expert(props) {
  return <DiscBrakeGlyph {...props} />
}

export function SecureCard(props) {
  return <NetworkGlyph {...props} />
}
