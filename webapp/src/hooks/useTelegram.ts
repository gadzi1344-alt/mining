const tg = () => (window as any).Telegram?.WebApp

export function initTelegram() {
  const w = tg()
  if (!w) return
  w.ready(); w.expand()
  try { w.setHeaderColor?.('#0a1128'); w.setBackgroundColor?.('#0a1128') } catch { /* старые клиенты */ }
}

export function useTelegram() {
  const w = tg()
  return {
    inTelegram: !!w?.initData,
    user: w?.initDataUnsafe?.user as { first_name?: string; photo_url?: string } | undefined,
    haptic: (kind: 'light' | 'success' | 'error' = 'light') => {
      try {
        if (kind === 'light') w?.HapticFeedback?.impactOccurred('light')
        else w?.HapticFeedback?.notificationOccurred(kind)
      } catch { /* нет вибро */ }
    },
    share: (url: string, text: string) => {
      const link = `https://t.me/share/url?url=${encodeURIComponent(url)}&text=${encodeURIComponent(text)}`
      if (w?.openTelegramLink) w.openTelegramLink(link); else window.open(link, '_blank')
    },
  }
}

export async function copyText(text: string): Promise<boolean> {
  try { await navigator.clipboard.writeText(text); return true } catch {
    const el = document.createElement('textarea'); el.value = text; document.body.appendChild(el); el.select()
    const ok = document.execCommand('copy'); el.remove(); return ok
  }
}
