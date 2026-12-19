import { create } from 'zustand'
import type { Me } from '../api'

export type Tab = 'home' | 'devices' | 'bank' | 'p2p' | 'top' | 'profile' | 'referrals' | 'promo'

interface State {
  me: Me | null
  tab: Tab
  toast: { text: string; kind: 'ok' | 'err' } | null
  setMe: (me: Me) => void
  patchMe: (p: Partial<Me>) => void
  setTab: (t: Tab) => void
  notify: (text: string, kind?: 'ok' | 'err') => void
}

let timer: number | undefined

export const useStore = create<State>((set) => ({
  me: null,
  tab: 'home',
  toast: null,
  setMe: (me) => set({ me }),
  patchMe: (p) => set((s) => (s.me ? { me: { ...s.me, ...p } } : s)),
  setTab: (tab) => set({ tab }),
  notify: (text, kind = 'ok') => {
    set({ toast: { text, kind } })
    window.clearTimeout(timer)
    timer = window.setTimeout(() => set({ toast: null }), 2600)
  },
}))
