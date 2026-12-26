import { useCallback, useEffect, useRef, useState } from 'react'

/**
 * Loads an exported frame sequence into an array of decoded <img> elements so a
 * canvas can scrub through them at scroll speed.
 *
 * Loading happens in two passes:
 *   1. a coarse keyframe pass over every Nth frame (with frame 0 pinned first),
 *      which unlocks `ready` as soon as it finishes so the hero appears and is
 *      immediately scrubbable with crisp keyframes;
 *   2. a background fill pass over the remaining frames at lower concurrency,
 *      notifying canvas subscribers via `subscribe` with zero React re-renders.
 *
 * Includes directory-level caching so switching themes (e.g. 'frames' <-> 'frames-light')
 * reuses already-decoded <img> objects with zero network delay and zero black-screen flashes.
 */

export const FPS = 24

/* the hero clip: 240 frames at 24fps (10.005s), four 60-frame / 2.5s chapters */
export const TOTAL_FRAMES = 240
export const CHAPTER_FRAMES = 60

/* the atelier clip: the same 10.005s sampled at 12fps, since it is a slow
   push-in and scrubbing is driven by scroll position rather than time - two
   60-frame / 5s chapters */
export const ATELIER_FRAMES = 120
export const ATELIER_CHAPTER_FRAMES = 60

const COARSE_STRIDE = 8
const COARSE_POOL_SIZE = 10
const FILL_POOL_SIZE = 6

export const frameUrl = (i, dir = 'frames') =>
  `/${dir}/frame_${String(i).padStart(4, '0')}.webp`

function loadImage(src) {
  return new Promise((resolve) => {
    const img = new Image()
    img.decoding = 'async'
    // resolve on error too - one missing frame must not stall the preloader
    img.onload = () => resolve(img)
    img.onerror = () => resolve(null)
    img.src = src
  })
}

export function useFrameSequence({
  dir = 'frames',
  total = TOTAL_FRAMES,
  enabled = true,
} = {}) {
  const cacheRef = useRef({})
  const framesRef = useRef(new Array(total).fill(null))
  const listenersRef = useRef(new Set())
  const [progress, setProgress] = useState(0)
  const [ready, setReady] = useState(false)

  const subscribe = useCallback((fn) => {
    listenersRef.current.add(fn)
    return () => {
      listenersRef.current.delete(fn)
    }
  }, [])

  const notify = useCallback((index) => {
    listenersRef.current.forEach((fn) => fn(index))
  }, [])

  useEffect(() => {
    if (!enabled) return
    let cancelled = false

    if (!cacheRef.current[dir]) {
      cacheRef.current[dir] = new Array(total).fill(null)
    }
    const frames = cacheRef.current[dir]
    framesRef.current = frames

    // Build coarse pass (frame 0 always first) and remaining fill pass
    const coarse = []
    const fill = []
    for (let i = 0; i < total; i += 1) {
      if (!frames[i]) {
        ;(i % COARSE_STRIDE === 0 ? coarse : fill).push(i)
      }
    }

    const coarseTotal = Math.max(1, coarse.length)
    let coarseSettled = 0

    // Already have all coarse frames decoded (e.g., instant theme switch back)
    if (coarse.length === 0) {
      Promise.resolve().then(() => {
        if (!cancelled) {
          setProgress(1)
          setReady(true)
          notify(-1)
        }
      })
    }

    const runPool = async (queue, poolSize, onSettled) => {
      if (queue.length === 0) return
      let cursor = 0
      const worker = async () => {
        while (!cancelled && cursor < queue.length) {
          const index = queue[cursor]
          cursor += 1
          const img = await loadImage(frameUrl(index, dir))
          if (cancelled) return
          frames[index] = img
          notify(index)
          if (onSettled) onSettled()
        }
      }
      await Promise.all(
        Array.from({ length: Math.min(poolSize, queue.length) }, worker),
      )
    }

    ;(async () => {
      // Phase 1: prioritize frame 0, then remaining coarse keyframes
      if (coarse.length > 0) {
        if (coarse[0] === 0) {
          const first = coarse.shift()
          const img = await loadImage(frameUrl(first, dir))
          if (cancelled) return
          frames[first] = img
          notify(first)
          coarseSettled += 1
          setProgress(coarseSettled / coarseTotal)
        }

        await runPool(coarse, COARSE_POOL_SIZE, () => {
          coarseSettled += 1
          setProgress(coarseSettled / coarseTotal)
        })

        if (cancelled) return
        setProgress(1)
        setReady(true)
      }

      // Phase 2: stream remaining fill frames silently in the background
      await runPool(fill, FILL_POOL_SIZE)
    })()

    return () => {
      cancelled = true
    }
  }, [dir, total, enabled, notify])

  return { framesRef, progress, ready, subscribe }
}

/**
 * Nearest already-decoded frame at or before `index`, so a scrub during the
 * fill pass shows the closest coarse frame instead of going black.
 */
export function resolveFrame(frames, index) {
  if (!frames || frames.length === 0) return null
  const exact = frames[index]
  if (exact) return exact
  for (let d = 1; d < frames.length; d += 1) {
    const before = frames[index - d]
    if (before) return before
    const after = frames[index + d]
    if (after) return after
  }
  return null
}
