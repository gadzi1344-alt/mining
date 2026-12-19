import { useMining } from '../hooks/useMining'
import { useStore } from '../store/useStore'
import BalanceCard from '../components/BalanceCard'
import MiningButton from '../components/MiningButton'
import SvgIcon from '../components/SvgIcon'
import Page from '../components/Page'
import { fmt } from '../api'

const mmss = (s: number) => {
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60
  return `${h ? h + ':' : ''}${String(m).padStart(h ? 2 : 1, '0')}:${String(x).padStart(2, '0')}`
}

export default function Home() {
  const me = useStore((s) => s.me)!
  const setTab = useStore((s) => s.setTab)
  const { st, left, start, claim, tap } = useMining()
  const progress = st && st.state !== 'idle' ? Math.min(100, ((st.duration - left) / st.duration) * 100) : 0

  return (
    <Page title="Майнинг" icon="pickaxe" right={
      <button onClick={() => setTab('profile')} className="w-10 h-10 rounded-full border border-gold/50 bg-night/60 grid place-items-center overflow-hidden text-gold">
        {me.photo_url ? <img src={me.photo_url} alt="" className="w-full h-full object-cover" /> : <SvgIcon name="user" size={22} />}
      </button>}>
      <BalanceCard balance={me.balance} gems={me.gems} vault={me.vault} />

      <div className="py-3">
        <MiningButton active={st?.state === 'running'} reward={st?.tap_reward ?? 1} onTap={tap}
          label={st?.state === 'running' ? 'Нажимай на монету!' : st?.state === 'ready' ? 'Сессия завершена' : 'Запусти майнинг ниже'} />
      </div>

      <div className="card space-y-3">
        <div className="flex items-center justify-between text-sm">
          <span className="flex items-center gap-1.5 text-frost/80"><SvgIcon name="bolt" size={16} />Хешрейт</span>
          <span className="font-bold text-gold">{fmt(st?.rate ?? 0)} / ч{st && st.boost_percent > 0 && <span className="text-pine ml-1">(+{st.boost_percent}%)</span>}</span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <span className="flex items-center gap-1.5 text-frost/80"><SvgIcon name="clock" size={16} />Сессия</span>
          <span className="font-bold tabular-nums">{st?.state === 'idle' || !st ? '—' : st.state === 'ready' ? 'готово' : mmss(left)}</span>
        </div>
        <div className="h-3 rounded-full bg-night/70 overflow-hidden">
          <div className="h-full rounded-full bg-gradient-to-r from-gold to-[#ff9d00] transition-all duration-500" style={{ width: `${progress}%` }} />
        </div>
        <div className="text-xs text-frost/60 text-center">Награда за сессию: {fmt(st?.reward ?? 0)} монет + 1 ёлочный шар</div>
        {(!st || st.state === 'idle') && <button className="btn-gold w-full" onClick={start}>Майнить</button>}
        {st?.state === 'running' && <button className="btn-ghost w-full" disabled>Идёт майнинг…</button>}
        {st?.state === 'ready' && <button className="btn-gold w-full" onClick={claim}>Забрать {fmt(st.reward)} монет</button>}
      </div>
    </Page>
  )
}
