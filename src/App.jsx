import { useCallback, useEffect, useState } from 'react'
import { useFrameSequence } from './hooks/useFrameSequence'
import { useReveal } from './hooks/useReveal'
import Preloader from './components/Preloader.jsx'
import Navbar from './components/Navbar.jsx'
import ScrollStage from './components/ScrollStage.jsx'
import FeaturedTimepieces from './components/FeaturedTimepieces.jsx'
import Marquee from './components/Marquee.jsx'
import Maisons from './components/Maisons.jsx'
import Assurances from './components/Assurances.jsx'
import NewCollection from './components/NewCollection.jsx'
import AtelierStage from './components/AtelierStage.jsx'
import Footer from './components/Footer.jsx'

export default function App() {
  const [theme, setTheme] = useState(() => {
    if (typeof window !== 'undefined') {
      const saved = localStorage.getItem('theme')
      if (saved === 'light' || saved === 'dark') return saved
      if (window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches) {
        return 'light'
      }
    }
    return 'dark'
  })

  const { framesRef, progress, ready, subscribe } = useFrameSequence({
    dir: theme === 'light' ? 'frames-light' : 'frames',
  })
  const [started, setStarted] = useState(false)

  useReveal([started])

  // Sync theme with document element and metadata
  useEffect(() => {
    document.documentElement.dataset.theme = theme

    let metaThemeColor = document.querySelector('meta[name="theme-color"]')
    if (!metaThemeColor) {
      metaThemeColor = document.createElement('meta')
      metaThemeColor.name = 'theme-color'
      document.head.appendChild(metaThemeColor)
    }
    metaThemeColor.content = theme === 'light' ? '#f6f5f1' : '#06070a'

    let metaColorScheme = document.querySelector('meta[name="color-scheme"]')
    if (!metaColorScheme) {
      metaColorScheme = document.createElement('meta')
      metaColorScheme.name = 'color-scheme'
      document.head.appendChild(metaColorScheme)
    }
    metaColorScheme.content = theme
  }, [theme])

  const toggleTheme = useCallback(() => {
    setTheme((prev) => {
      const next = prev === 'light' ? 'dark' : 'light'
      try {
        localStorage.setItem('theme', next)
      } catch {
        /* ignore localStorage quota/privacy errors */
      }
      return next
    })
  }, [])

  // Scrolling the stage before the frames exist just shows a canvas, so
  // the page is held still until the curtain lifts.
  useEffect(() => {
    if (started) return
    const { scrollBehavior } = document.documentElement.style
    document.documentElement.style.scrollBehavior = 'auto'
    window.scrollTo(0, 0)
    document.body.style.overflow = 'hidden'
    return () => {
      document.body.style.overflow = ''
      document.documentElement.style.scrollBehavior = scrollBehavior
    }
  }, [started])

  const onDone = useCallback(() => setStarted(true), [])

  return (
    <>
      <Preloader progress={progress} ready={ready} onDone={onDone} />

      <a className="sr-only" href="#featured">
        Saltar la animación de cuadros e ir a las especificaciones
      </a>

      <div id="top" />
      <Navbar theme={theme} onToggleTheme={toggleTheme} />

      <main>
        <ScrollStage framesRef={framesRef} subscribe={subscribe} started={started} theme={theme} />
        <FeaturedTimepieces />
        <Marquee />
        <Maisons />
        <Assurances />
        <NewCollection />
        <AtelierStage theme={theme} />
      </main>

      <Footer theme={theme} />
    </>
  )
}
