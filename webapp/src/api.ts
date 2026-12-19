// Клиент API: JWT + initData уходят в каждом запросе (сервер проверяет оба)
export interface Me {
  id: number; telegram_id: number; username: string | null; first_name: string; photo_url: string | null
  created_at: string; balance: number; gems: number; vault: number; total_mined: number
  devices: number; devices_kinds: number; referrals: number; rank: number; ref_link: string
}

const tg = () => (window as any).Telegram?.WebApp
let token = ''

export const initData = (): string => tg()?.initData || ''

export async function authenticate(): Promise<void> {
  const res = await fetch('/api/auth', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ init_data: initData() }),
  })
  const body = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(body.detail || 'Не удалось войти')
  token = body.token
}

export async function api<T = any>(path: string, method = 'GET', body?: unknown, retried = false): Promise<T> {
  const res = await fetch('/api' + path, {
    method,
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}`, 'X-Init-Data': initData() },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (res.status === 401 && !retried) {      // JWT истёк — получаем новый и повторяем
    await authenticate()
    return api<T>(path, method, body, true)
  }
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Ошибка запроса')
  return data as T
}

export const fmt = (n: number) => Math.round(n).toLocaleString('ru-RU')
