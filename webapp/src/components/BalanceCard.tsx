import { animate, useMotionValue, useTransform, motion } from 'framer-motion'
import { useEffect } from 'react'
import SvgIcon from './SvgIcon'

/** Анимированный счётчик */
export function Counter({ value, className = '' }: { value: number; className?: string }) {
  const mv = useMotionValue(value)
  const text = useTransform(mv, (v) => Math.round(v).toLocaleString('ru-RU'))
  useEffect(() => { const c = animate(mv, value, { duration: 0.6, ease: 'easeOut' }); return () => c.stop() }, [value, mv])
  return <motion.span className={className}>{text}</motion.span>
}

export default function BalanceCard({ balance, gems, vault }: { balance: number; gems: number; vault?: number }) {
  return (
    <div className="card flex items-center justify-between">
      <div className="flex items-center gap-3">
        <SvgIcon name="coin" size={40} className="bob" />
        <div>
          <div className="text-xs text-frost/70">Баланс</div>
          <Counter value={balance} className="text-3xl font-extrabold text-gold leading-none" />
        </div>
      </div>
      <div className="text-right text-sm space-y-1">
        <div className="flex items-center justify-end gap-1.5"><SvgIcon name="gem" size={16} /><Counter value={gems} className="font-semibold" /></div>
        {vault !== undefined && <div className="flex items-center justify-end gap-1.5 text-frost/70"><SvgIcon name="bank" size={16} /><Counter value={vault} /></div>}
      </div>
    </div>
  )
}
