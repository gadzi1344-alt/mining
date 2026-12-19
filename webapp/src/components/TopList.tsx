import SvgIcon from './SvgIcon'
import { fmt } from '../api'

export interface TopRow { rank: number; user_id: number; name: string; username: string | null; value: number }
const MEDAL = ['#ffd700', '#cfd8e3', '#cd7f32']

export default function TopList({ rows, meId }: { rows: TopRow[]; meId: number }) {
  if (!rows.length) return <div className="card text-center text-frost/60">Пока никого нет</div>
  return (
    <div className="space-y-2">
      {rows.map((r) => (
        <div key={r.user_id} className={`card !p-3 flex items-center gap-3 ${r.user_id === meId ? '!border-gold !bg-gold/10' : ''}`}>
          <div className="w-8 grid place-items-center font-bold text-frost/70">
            {r.rank <= 3 ? <SvgIcon name="medal" size={28} color={MEDAL[r.rank - 1]} /> : r.rank}
          </div>
          <div className="flex-1 min-w-0">
            <div className="font-semibold truncate">{r.name}{r.user_id === meId && <span className="text-gold text-xs ml-2">вы</span>}</div>
            {r.username && <div className="text-xs text-frost/50 truncate">@{r.username}</div>}
          </div>
          <div className="font-bold text-gold">{fmt(r.value)}</div>
        </div>
      ))}
    </div>
  )
}
