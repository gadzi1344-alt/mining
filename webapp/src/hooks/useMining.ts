import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from '../api'
import { useStore } from '../store/useStore'

export interface MiningStatus {
  state: 'idle' | 'running' | 'ready'; rate: number; duration: number; remaining: number
  ends_at: string | null; reward: number; taps: number; tap_reward: number; boost_percent: number; server_time: string
}

/** Состояние майнинга. Время считаем по серверным часам (offset), клиент только отображает. */
export function useMining() {
  const [st, setSt] = useState<MiningStatus | null>(null)
  const [left, setLeft] = useState(0)
  const offset = useRef(0)
  const { patchMe, notify, me } = useStore()
  const lastTap = useRef(0)

  const load = useCallback(async () => {
    const s = await api<MiningStatus>('/mining/status')
    offset.current = new Date(s.server_time).getTime() - Date.now()
    setSt(s); setLeft(s.remaining)
  }, [])

  useEffect(() => { load().catch((e) => notify(e.message, 'err')) }, [load, notify])

  useEffect(() => {
    if (!st || st.state !== 'running' || !st.ends_at) return
    const end = new Date(st.ends_at).getTime()
    const id = window.setInterval(() => {
      const r = Math.max(0, Math.ceil((end - (Date.now() + offset.current)) / 1000))
      setLeft(r)
      if (r === 0) { window.clearInterval(id); load() }
    }, 500)
    return () => window.clearInterval(id)
  }, [st, load])

  const start = async () => {
    try { setSt(await api<MiningStatus>('/mining/start', 'POST')); await load() } catch (e: any) { notify(e.message, 'err') }
  }

  const claim = async () => {
    try {
      const r = await api<{ reward: number; gems: number }>('/mining/claim', 'POST')
      patchMe({ balance: (me?.balance ?? 0) + r.reward, gems: (me?.gems ?? 0) + r.gems, total_mined: (me?.total_mined ?? 0) + r.reward })
      notify(`Получено ${r.reward.toLocaleString('ru-RU')} монет`)
      await load()
    } catch (e: any) { notify(e.message, 'err') }
  }

  /** Клик: оптимистично добавляем монету, сервер подтверждает (антифрод — на сервере) */
  const tap = async (): Promise<boolean> => {
    if (!st || st.state !== 'running') return false
    const now = Date.now()
    if (now - lastTap.current < 90) return false
    lastTap.current = now
    const cur = useStore.getState().me
    if (cur) patchMe({ balance: cur.balance + st.tap_reward, total_mined: cur.total_mined + st.tap_reward })
    api('/mining/tap', 'POST').catch(() => {
      const c = useStore.getState().me
      if (c) patchMe({ balance: c.balance - st.tap_reward, total_mined: c.total_mined - st.tap_reward })
    })
    return true
  }

  return { st, left, start, claim, tap, reload: load }
}
