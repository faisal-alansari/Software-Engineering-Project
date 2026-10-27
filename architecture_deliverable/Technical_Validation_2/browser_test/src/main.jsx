// OQ12: load one full-resolution page PNG into a react-konva Stage (as planned in ADR-006/ADR-010),
// then run a scripted pan/zoom and record frame times. Results are exposed on window.__bench.
import { createRoot } from 'react-dom/client'
import { useEffect, useRef, useState } from 'react'
import { Stage, Layer, Image as KImage, Rect } from 'react-konva'

const params = new URLSearchParams(location.search)
const src = params.get('img')
const W = window.innerWidth, H = window.innerHeight

function App() {
  const [img, setImg] = useState(null)
  const stage = useRef(null)
  useEffect(() => {
    const t0 = performance.now()
    const im = new window.Image()
    im.onload = async () => {
      await im.decode()
      window.__loadMs = performance.now() - t0
      setImg(im)
    }
    im.onerror = () => { window.__bench = { error: 'image failed to load' } }
    im.src = src
  }, [])
  useEffect(() => {
    if (!img) return
    const s = stage.current
    const fit = Math.min(W / img.width, H / img.height)
    const frames = []
    let last = performance.now(), start = last
    const tick = (now) => {
      frames.push(now - last); last = now
      const t = (now - start) / 1000
      const scale = fit + (1 - fit) * (0.5 - 0.5 * Math.cos(t * 1.2))   // zoom out <-> 100 %
      s.scale({ x: scale, y: scale })
      s.position({ x: -(img.width * scale - W) * (0.5 + 0.5 * Math.sin(t * 0.7)),
                   y: -(img.height * scale - H) * (0.5 + 0.5 * Math.cos(t * 0.5)) })
      s.batchDraw()
      if (now - start < 8000) requestAnimationFrame(tick)
      else {
        const f = frames.slice(5).sort((a, b) => a - b)
        const mean = f.reduce((a, b) => a + b, 0) / f.length
        window.__bench = { width: img.width, height: img.height, loadMs: Math.round(window.__loadMs),
          frames: f.length, meanFps: +(1000 / mean).toFixed(1),
          p95FrameMs: +f[Math.floor(0.95 * (f.length - 1))].toFixed(1), maxFrameMs: +f[f.length - 1].toFixed(1) }
      }
    }
    requestAnimationFrame(tick)
  }, [img])
  return (
    <Stage width={W} height={H} ref={stage}>
      <Layer>
        {img && <KImage image={img} />}
        {img && Array.from({ length: 200 }, (_, i) => (
          <Rect key={i} x={(i % 20) * img.width / 20 + 50} y={Math.floor(i / 20) * img.height / 10 + 50}
                width={60} height={40} stroke="green" strokeWidth={3} />))}
      </Layer>
    </Stage>
  )
}
createRoot(document.getElementById('root')).render(<App />)
