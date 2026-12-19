import SvgIcon, { IconName } from './SvgIcon'
import { fmt } from '../api'

export interface Device {
  code: string; name: string; kind: string; desc: string; level: number; max_level: number
  rate: number; income: number; next_price: number | null
}

export default function DeviceCard({ d, balance, busy, onBuy }: { d: Device; balance: number; busy: boolean; onBuy: () => void }) {
  const owned = d.level > 0
  const maxed = d.next_price === null
  const afford = !maxed && balance >= (d.next_price ?? 0)
  return (
    <div className={`card ${owned ? 'border-gold/50' : ''}`}>
      <div className="flex gap-3">
        <div className="w-14 h-14 rounded-xl bg-night/60 border border-gold/30 grid place-items-center text-gold shrink-0">
          <SvgIcon name={d.kind as IconName} size={32} />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2">
            <div className="font-bold truncate">{d.name}</div>
            {owned && <div className="text-xs text-gold shrink-0">ур. {d.level}/{d.max_level}</div>}
          </div>
          <div className="text-xs text-frost/60">{d.desc}</div>
          <div className="mt-1 flex items-center gap-1 text-sm text-pine"><SvgIcon name="up" size={14} />+{fmt(d.rate)}/ч за уровень</div>
        </div>
      </div>
      {owned && (
        <div className="mt-3">
          <div className="flex justify-between text-xs text-frost/70 mb-1"><span>Доход: {fmt(d.income)}/ч</span><span>{d.level}/{d.max_level}</span></div>
          <div className="h-2 rounded-full bg-night/70 overflow-hidden"><div className="h-full bg-gradient-to-r from-gold to-[#ff9d00] transition-all" style={{ width: `${(d.level / d.max_level) * 100}%` }} /></div>
        </div>
      )}
      <button className="btn-gold w-full mt-3 flex items-center justify-center gap-2" disabled={busy || maxed || !afford} onClick={onBuy}>
        {maxed ? 'Максимальный уровень' : (<><SvgIcon name="coin" size={18} />{owned ? 'Улучшить' : 'Купить'} за {fmt(d.next_price!)}</>)}
      </button>
    </div>
  )
}
