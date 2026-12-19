import { useState } from 'react'
import { api } from '../api'
import { useApi } from '../hooks/useApi'
import { useStore } from '../store/useStore'
import DeviceCard, { Device } from '../components/DeviceCard'
import Page from '../components/Page'
import { fmt } from '../api'

/** Страница «Устройства» */
export default function Mining() {
  const { data, loading, error, reload } = useApi<{ devices: Device[]; rate: number }>('/devices')
  const { me, setMe, notify } = useStore()
  const [busy, setBusy] = useState(false)

  const buy = async (code: string) => {
    setBusy(true)
    try {
      await api('/devices/buy', 'POST', { code })
      setMe(await api('/me'))
      await reload()
      notify('Готово!')
    } catch (e: any) { notify(e.message, 'err') } finally { setBusy(false) }
  }

  return (
    <Page title="Устройства" icon="server">
      {data && <div className="card flex justify-between text-sm"><span className="text-frost/70">Общий доход</span><b className="text-gold">{fmt(data.rate)} / ч</b></div>}
      {loading && <div className="text-center text-frost/60 py-8">Загрузка…</div>}
      {error && <div className="card text-berry">{error}</div>}
      {data?.devices.map((d) => <DeviceCard key={d.code} d={d} balance={me?.balance ?? 0} busy={busy} onBuy={() => buy(d.code)} />)}
    </Page>
  )
}
