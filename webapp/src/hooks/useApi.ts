import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'

/** GET-запрос с загрузкой, ошибкой и ручным обновлением */
export function useApi<T>(path: string) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const reload = useCallback(async () => {
    try { setData(await api<T>(path)); setError('') } catch (e: any) { setError(e.message) } finally { setLoading(false) }
  }, [path])

  useEffect(() => { setLoading(true); reload() }, [reload])
  return { data, error, loading, reload }
}

export async function refreshMe(setMe: (m: any) => void) {
  setMe(await api('/me'))
}
