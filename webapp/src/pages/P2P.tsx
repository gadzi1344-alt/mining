import { useState } from 'react'
import { api, fmt } from '../api'
import { useApi } from '../hooks/useApi'
import { useStore } from '../store/useStore'
import Page from '../components/Page'
import SvgIcon from '../components/SvgIcon'

interface Order { id: number; side: 'sell' | 'buy'; amount: number; price: number; status: string; owner: string; owner_username: string | null; mine: boolean }
const FILTERS = [['all', 'Все'], ['sell', 'Продают'], ['buy', 'Покупают'], ['mine', 'Мои']] as const

export default function P2P() {
  const [filter, setFilter] = useState<(typeof FILTERS)[number][0]>('all')
  const [form, setForm] = useState(false)
  const [side, setSide] = useState<'sell' | 'buy'>('sell')
  const [amount, setAmount] = useState(''); const [price, setPrice] = useState('')
  const [busy, setBusy] = useState(false)
  const q = filter === 'mine' ? '?mine=true' : filter === 'all' ? '' : `?side=${filter}`
  const { data, reload } = useApi<{ items: Order[] }>(`/p2p/orders${q}`)
  const { setMe, notify } = useStore()

  const act = async (fn: () => Promise<unknown>, okText: string) => {
    setBusy(true)
    try { await fn(); setMe(await api('/me')); await reload(); notify(okText) } catch (e: any) { notify(e.message, 'err') } finally { setBusy(false) }
  }
  const create = () => act(async () => {
    await api('/p2p/orders', 'POST', { side, amount: parseInt(amount, 10) || 0, price: parseInt(price, 10) || 0 })
    setForm(false); setAmount(''); setPrice('')
  }, 'Ордер создан')

  return (
    <Page title="P2P" icon="swap" right={<button className="btn-gold !py-2 flex items-center gap-1" onClick={() => setForm(!form)}><SvgIcon name="plus" size={18} />Ордер</button>}>
      <div className="text-xs text-frost/60">Обмен монет на ёлочные шары между игроками. Средства замораживаются до сделки.</div>
      {form && (
        <div className="card space-y-3">
          <div className="grid grid-cols-2 gap-2">
            <button className={side === 'sell' ? 'btn-gold' : 'btn-ghost'} onClick={() => setSide('sell')}>Продать монеты</button>
            <button className={side === 'buy' ? 'btn-gold' : 'btn-ghost'} onClick={() => setSide('buy')}>Купить монеты</button>
          </div>
          <input className="input" inputMode="numeric" placeholder="Количество монет" value={amount} onChange={(e) => setAmount(e.target.value.replace(/\D/g, ''))} />
          <input className="input" inputMode="numeric" placeholder="Цена в ёлочных шарах" value={price} onChange={(e) => setPrice(e.target.value.replace(/\D/g, ''))} />
          <button className="btn-gold w-full" disabled={busy} onClick={create}>Создать</button>
        </div>
      )}
      <div className="flex gap-2 overflow-x-auto">
        {FILTERS.map(([id, label]) => (
          <button key={id} onClick={() => setFilter(id)} className={`px-3 py-1.5 rounded-full text-sm whitespace-nowrap border ${filter === id ? 'bg-gold text-night border-gold font-bold' : 'border-gold/30 text-frost/70'}`}>{label}</button>
        ))}
      </div>
      <div className="space-y-2">
        {data?.items.map((o) => (
          <div key={o.id} className="card !p-3 space-y-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 font-semibold">
                <span className={`px-2 py-0.5 rounded-md text-xs ${o.side === 'sell' ? 'bg-pine/20 text-pine' : 'bg-berry/20 text-berry'}`}>{o.side === 'sell' ? 'Продажа' : 'Покупка'}</span>
                {o.owner}{o.mine && <span className="text-gold text-xs">вы</span>}
              </div>
              <span className="text-xs text-frost/50">{o.status === 'open' ? 'открыт' : o.status === 'done' ? 'исполнен' : 'отменён'}</span>
            </div>
            <div className="flex items-center gap-4 text-sm">
              <span className="flex items-center gap-1"><SvgIcon name="coin" size={16} /><b>{fmt(o.amount)}</b></span>
              <SvgIcon name="swap" size={16} className="text-frost/50" />
              <span className="flex items-center gap-1"><SvgIcon name="gem" size={16} /><b>{fmt(o.price)}</b></span>
            </div>
            {o.status === 'open' && (
              <div className="flex gap-2">
                {o.mine
                  ? <button className="btn-ghost flex-1 !py-2" disabled={busy} onClick={() => act(() => api(`/p2p/orders/${o.id}/cancel`, 'POST'), 'Ордер отменён')}>Отменить</button>
                  : <button className="btn-gold flex-1 !py-2" disabled={busy} onClick={() => act(() => api(`/p2p/orders/${o.id}/accept`, 'POST'), 'Сделка совершена')}>{o.side === 'sell' ? 'Купить' : 'Продать'}</button>}
                {!o.mine && <button className="btn-ghost !py-2" onClick={() => notify('Чат с контрагентом скоро появится')}><SvgIcon name="chat" size={18} /></button>}
              </div>
            )}
          </div>
        ))}
        {data && !data.items.length && <div className="card text-center text-frost/60">Ордеров нет</div>}
      </div>
    </Page>
  )
}
