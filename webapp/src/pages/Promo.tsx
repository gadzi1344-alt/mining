import { useState } from 'react'
import { api } from '../api'
import { useApi } from '../hooks/useApi'
import { useStore } from '../store/useStore'
import Page from '../components/Page'

export default function Promo() {
  const [code, setCode] = useState('')
  const [busy, setBusy] = useState(false)
  const { data, reload } = useApi<{ items: { code: string; kind: string; value: number; created_at: string }[] }>('/promo/history')
  const { setMe, notify } = useStore()

  const activate = async () => {
    if (!code.trim()) return notify('Введите промокод', 'err')
    setBusy(true)
    try {
      const r = await api<{ message: string }>('/promo/activate', 'POST', { code })
      notify(r.message); setCode(''); setMe(await api('/me')); await reload()
    } catch (e: any) { notify(e.message, 'err') } finally { setBusy(false) }
  }

  return (
    <Page title="Промокоды" icon="gift">
      <div className="card space-y-3">
        <input className="input uppercase tracking-widest text-center" placeholder="ВВЕДИ КОД" value={code} onChange={(e) => setCode(e.target.value)} />
        <button className="btn-gold w-full" disabled={busy} onClick={activate}>Активировать</button>
      </div>
      <div className="text-sm font-semibold text-frost/80">История активаций</div>
      <div className="space-y-2">
        {data?.items.map((p, i) => (
          <div key={i} className="card !p-3 flex items-center justify-between">
            <b className="tracking-widest text-gold">{p.code}</b>
            <span className="text-xs text-frost/50">{new Date(p.created_at).toLocaleDateString('ru-RU')}</span>
          </div>
        ))}
        {data && !data.items.length && <div className="card text-center text-frost/60">Вы ещё не активировали промокоды</div>}
      </div>
    </Page>
  )
}
