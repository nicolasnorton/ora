import { useCallback, useEffect, useRef, useState } from 'react'

/**
 * Loads an exported frame sequence into an array of pre-decoded <img> elements
 * so a canvas can scrub through them at 60–120fps with minimal decode jank.
 *
 * Loading happens in progressive passes:
 *   1. coarse keyframes (frame 0 pinned first, then every 4th frame) — unlocks
 *      `ready` quickly while already providing dense, smooth scrubbing;
 *   2. mid pass (remaining even frames -> 120 frames);
 *   3. fill pass (remaining odd frames -> full 240 frames).
 *
 * Each loaded frame calls `img.decode()` off the paint path before entering the
 * array, and notifies canvas subscribers via `subscribe` with zero React
 * re-renders after the coarse pass.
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

const COARSE_STRIDE = 4
const COARSE_POOL_SIZE = 12
const FILL_POOL_SIZE = 8

const FRAME_VERSION = '2'

export const frameUrl = (i, dir = 'frames') =>
  `/${dir}/frame_${String(i).padStart(4, '0')}.webp?v=${FRAME_VERSION}`

function loadImage(src) {
  return new Promise((resolve) => {
    const img = new Image()
    img.decoding = 'async'
    img.onload = () => {
      if (typeof img.decode === 'function') {
        img.decode().catch(() => {}).finally(() => resolve(img))
      } else {
        resolve(img)
      }
    }
    // resolve on error too - one missing frame must not stall the preloader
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

    // Build progressive passes: stride 4 -> remaining even -> remaining odd
    const coarse = []
    const mid = []
    const fill = []
    for (let i = 0; i < total; i += 1) {
      if (!frames[i]) {
        if (i % COARSE_STRIDE === 0) coarse.push(i)
        else if (i % 2 === 0) mid.push(i)
        else fill.push(i)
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

      // Phase 2 & 3: double density (even), then full 240 frames (odd)
      await runPool(mid, FILL_POOL_SIZE)
      if (cancelled) return
      await runPool(fill, FILL_POOL_SIZE)
    })()

    return () => {
      cancelled = true
    }
  }, [dir, total, enabled, notify])

  return { framesRef, progress, ready, subscribe }
}

/**
 * Nearest already-decoded frame at or around `index`, so a scrub during the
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

/**
 * Resolves the nearest decoded frame at or before `index` and at or after
 * `index` (returning their indices so callers can skip blending across hard
 * cuts or large gaps).
 */
export function resolveFramePair(frames, floatIndex) {
  if (!frames || frames.length === 0) return null
  const max = frames.length - 1
  const i0 = Math.max(0, Math.min(max, Math.floor(floatIndex)))
  const i1 = Math.max(0, Math.min(max, i0 + 1))

  let aIdx = -1
  let bIdx = -1
  for (let i = i0; i >= 0; i -= 1) {
    if (frames[i]) {
      aIdx = i
      break
    }
  }
  for (let i = i1; i <= max; i += 1) {
    if (frames[i]) {
      bIdx = i
      break
    }
  }

  if (aIdx === -1 && bIdx === -1) return null
  if (aIdx === -1) return { a: frames[bIdx], b: null, aIdx: bIdx, bIdx: bIdx, t: 0 }
  if (bIdx === -1 || bIdx === aIdx) return { a: frames[aIdx], b: null, aIdx, bIdx: aIdx, t: 0 }

  const span = bIdx - aIdx
  const t = Math.max(0, Math.min(1, (floatIndex - aIdx) / span))
  return { a: frames[aIdx], b: frames[bIdx], aIdx, bIdx, t }
}
