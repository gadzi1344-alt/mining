import { AnimatePresence, motion } from 'framer-motion'
import { useRef, useState } from 'react'

interface Pop { id: number; x: number; y: number; v: number }

/** Большая SVG-монета: пульсирующие кольца, нажатие, всплывающие «+N» */
export default function MiningButton({ active, reward, onTap, label }: { active: boolean; reward: number; onTap: () => Promise<boolean>; label: string }) {
  const [pops, setPops] = useState<Pop[]>([])
  const id = useRef(0)

  const press = async (e: React.PointerEvent<HTMLDivElement>) => {
    if (!active) return
    const r = e.currentTarget.getBoundingClientRect()
    const ok = await onTap()
    if (!ok) return
    const p = { id: ++id.current, x: e.clientX - r.left + (Math.random() - 0.5) * 30, y: e.clientY - r.top - 10, v: reward }
    setPops((l) => [...l.slice(-8), p])
    setTimeout(() => setPops((l) => l.filter((x) => x.id !== p.id)), 800)
  }

  return (
    <div className="relative mx-auto" style={{ width: 240, height: 240 }}>
      {active && [0, 0.8, 1.6].map((d) => (
        <div key={d} className="ring absolute inset-4 rounded-full border-2 border-gold/60" style={{ animationDelay: `${d}s` }} />
      ))}
      <motion.div onPointerDown={press} whileTap={active ? { scale: 0.92 } : undefined}
        className={`absolute inset-4 select-none touch-manipulation ${active ? 'cursor-pointer' : 'opacity-60 grayscale-[.4]'}`}>
        <svg viewBox="0 0 200 200" className="w-full h-full drop-shadow-[0_8px_30px_rgba(255,215,0,.45)]">
          <defs>
            <radialGradient id="cg" cx="35%" cy="30%" r="80%"><stop offset="0" stopColor="#fff3a6" /><stop offset=".45" stopColor="#ffd700" /><stop offset="1" stopColor="#b8860b" /></radialGradient>
            <linearGradient id="cr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#fff7c2" /><stop offset="1" stopColor="#a8780a" /></linearGradient>
          </defs>
          <circle cx="100" cy="100" r="94" fill="url(#cg)" />
          <circle cx="100" cy="100" r="94" fill="none" stroke="url(#cr)" strokeWidth="5" />
          <circle cx="100" cy="100" r="72" fill="none" stroke="#b8860b" strokeWidth="3" strokeDasharray="3 7" strokeLinecap="round" />
          <g transform="translate(100 100)" stroke="#8a5f00" strokeWidth="6" strokeLinecap="round" fill="none">
            <path d="M0-48V48M-42-24L42 24M42-24L-42 24" />
            <path d="M-9-40L0-32l9-8M-9 40L0 32l9 8" strokeWidth="4" />
          </g>
          <circle cx="100" cy="100" r="9" fill="#fff3a6" stroke="#8a5f00" strokeWidth="3" />
          <ellipse cx="68" cy="58" rx="22" ry="11" fill="rgba(255,255,255,.35)" transform="rotate(-35 68 58)" />
        </svg>
      </motion.div>
      <div className="absolute -bottom-1 left-0 right-0 text-center text-xs text-frost/70 pointer-events-none">{label}</div>
      <AnimatePresence>
        {pops.map((p) => (
          <motion.div key={p.id} initial={{ opacity: 1, y: 0, scale: 0.8 }} animate={{ opacity: 0, y: -70, scale: 1.2 }} exit={{ opacity: 0 }} transition={{ duration: 0.8 }}
            className="absolute pointer-events-none font-extrabold text-gold text-xl" style={{ left: p.x, top: p.y }}>+{p.v}</motion.div>
        ))}
      </AnimatePresence>
    </div>
  )
}
