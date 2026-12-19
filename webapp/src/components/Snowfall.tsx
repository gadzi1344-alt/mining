import { memo, useMemo } from 'react'

/** Падающий снег на CSS-keyframes (без JS-анимации — не грузит телефон) */
function Snowfall({ count = 38 }: { count?: number }) {
  const flakes = useMemo(
    () => Array.from({ length: count }, (_, i) => ({
      id: i, left: Math.random() * 100, size: 6 + Math.random() * 12,
      dur: 9 + Math.random() * 11, delay: -Math.random() * 20, drift: (Math.random() - 0.5) * 80, op: 0.35 + Math.random() * 0.5,
    })), [count])
  return (
    <div aria-hidden>
      {flakes.map((f) => (
        <svg key={f.id} className="flake" width={f.size} height={f.size} viewBox="0 0 24 24"
          style={{ left: `${f.left}%`, opacity: f.op, animationDuration: `${f.dur}s`, animationDelay: `${f.delay}s`, ['--drift' as any]: `${f.drift}px` }}>
          <g stroke="#fff" strokeWidth="2" strokeLinecap="round" fill="none"><path d="M12 2v20M3.3 7l17.4 10M20.7 7L3.3 17" /></g>
        </svg>
      ))}
    </div>
  )
}
export default memo(Snowfall)
