import { useState } from 'react'
import { useApi } from '../hooks/useApi'
import { useStore } from '../store/useStore'
import Page from '../components/Page'
import TopList, { TopRow } from '../components/TopList'
import { fmt } from '../api'

const TYPES = [['balance', 'Баланс'], ['mined', 'Намайнено'], ['referrals', 'Рефералы']] as const

export default function Top() {
  const [type, setType] = useState<(typeof TYPES)[number][0]>('balance')
  const { data, loading } = useApi<{ items: TopRow[]; me: { rank: number; value: number; user_id: number } }>(`/top?type=${type}`)
  const me = useStore((s) => s.me)!
  return (
    <Page title="Топ" icon="trophy">
      <div className="grid grid-cols-3 gap-2">
        {TYPES.map(([id, label]) => (
          <button key={id} onClick={() => setType(id)} className={`py-2 rounded-xl text-sm border ${type === id ? 'bg-gold text-night border-gold font-bold' : 'border-gold/30 text-frost/70'}`}>{label}</button>
        ))}
      </div>
      {data && <div className="card flex justify-between text-sm"><span className="text-frost/70">Ваше место</span><b className="text-gold">#{data.me.rank} · {fmt(data.me.value)}</b></div>}
      {loading && !data ? <div className="text-center text-frost/60 py-6">Загрузка…</div> : data && <TopList rows={data.items} meId={me.id} />}
    </Page>
  )
}
