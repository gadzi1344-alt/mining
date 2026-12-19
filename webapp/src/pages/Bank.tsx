import { useState } from 'react'
import { api, fmt } from '../api'
import { useApi } from '../hooks/useApi'
import { useStore } from '../store/useStore'
import BalanceCard from '../components/BalanceCard'
import Page from '../components/Page'
import SvgIcon, { IconName } from '../components/SvgIcon'

interface Tx { id: number; type: string; amount: number; currency: string; note: string; created_at: string }
interface BankData { balance: number; gems: number; vault: number; interest_percent: number; items: Tx[] }

const ICON: Record<string, IconName> = {
  mining: 'pickaxe', tap: 'pickaxe', buy_device: 'server', deposit: 'bank', withdraw: 'bank', interest: 'up',
  referral: 'users', promo: 'gift', admin: 'star', p2p_buy: 'swap', p2p_sell: 'swap', p2p_escrow: 'swap', p2p_refund: 'swap',
}

export default function Bank() {
  const { data, reload } = useApi<BankData>('/bank/transactions')
  const { setMe, notify } = useStore()
  const [amount, setAmount] = useState('')
  const [busy, setBusy] = useState(false)

  const run = async (kind: 'deposit' | 'withdraw') => {
    const n = parseInt(amount, 10)
    if (!n || n <= 0) return notify('Введите сумму', 'err')
    setBusy(true)
    try {
      await api(`/bank/${kind}`, 'POST', { amount: n })
      setAmount(''); setMe(await api('/me')); await reload()
      notify(kind === 'deposit' ? 'Вклад пополнен' : 'Средства сняты')
    } catch (e: any) { notify(e.message, 'err') } finally { setBusy(false) }
  }

  return (
    <Page title="Банк" icon="bank">
      <BalanceCard balance={data?.balance ?? 0} gems={data?.gems ?? 0} vault={data?.vault ?? 0} />
      <div className="card space-y-3">
        <div className="text-sm text-frost/70">Вклад приносит <b className="text-gold">{data?.interest_percent ?? 2}%</b> в сутки. Вклад: <b className="text-gold">{fmt(data?.vault ?? 0)}</b></div>
        <input className="input" inputMode="numeric" placeholder="Сумма" value={amount} onChange={(e) => setAmount(e.target.value.replace(/\D/g, ''))} />
        <div className="grid grid-cols-2 gap-3">
          <button className="btn-gold flex items-center justify-center gap-2" disabled={busy} onClick={() => run('deposit')}><SvgIcon name="down" size={18} />Пополнить</button>
          <button className="btn-ghost flex items-center justify-center gap-2" disabled={busy} onClick={() => run('withdraw')}><SvgIcon name="up" size={18} />Вывести</button>
        </div>
      </div>
      <div className="text-sm font-semibold text-frost/80 pt-1">История</div>
      <div className="space-y-2">
        {data?.items.map((t) => (
          <div key={t.id} className="card !p-3 flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-night/60 grid place-items-center text-gold"><SvgIcon name={ICON[t.type] ?? 'coin'} size={20} /></div>
            <div className="flex-1 min-w-0">
              <div className="text-sm truncate">{t.note || t.type}</div>
              <div className="text-[11px] text-frost/50">{new Date(t.created_at).toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })}</div>
            </div>
            <div className={`font-bold flex items-center gap-1 ${t.amount > 0 ? 'text-pine' : 'text-berry'}`}>
              {t.amount > 0 ? '+' : ''}{fmt(t.amount)}<SvgIcon name={t.currency === 'gem' ? 'gem' : 'coin'} size={14} />
            </div>
          </div>
        ))}
        {data && !data.items.length && <div className="card text-center text-frost/60">Операций пока нет</div>}
      </div>
    </Page>
  )
}
