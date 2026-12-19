import { useEffect, useState } from 'react'
import { AnimatePresence } from 'framer-motion'
import { api, authenticate } from './api'
import { initTelegram, useTelegram } from './hooks/useTelegram'
import { useStore } from './store/useStore'
import Snowfall from './components/Snowfall'
import SvgIcon from './components/SvgIcon'
import TabBar from './components/TabBar'
import Toast from './components/Toast'
import Home from './pages/Home'
import Mining from './pages/Mining'
import Bank from './pages/Bank'
import P2P from './pages/P2P'
import Top from './pages/Top'
import Profile from './pages/Profile'
import Referrals from './pages/Referrals'
import Promo from './pages/Promo'

const PAGES = { home: Home, devices: Mining, bank: Bank, p2p: P2P, top: Top, profile: Profile, referrals: Referrals, promo: Promo }

export default function App() {
  const { me, setMe, tab, setTab } = useStore()
  const { inTelegram } = useTelegram()
  const [error, setError] = useState('')

  useEffect(() => {
    initTelegram()
    if (!inTelegram) { setError('Откройте приложение через Telegram-бота'); return }
    authenticate().then(() => api('/me')).then(setMe).catch((e) => setError(e.message))
  }, [inTelegram, setMe])

  // Кнопка «Назад» Telegram возвращает на главную
  useEffect(() => {
    const bb = (window as any).Telegram?.WebApp?.BackButton
    if (!bb) return
    const back = () => setTab('home')
    if (tab === 'home') bb.hide(); else bb.show()
    bb.onClick(back)
    return () => bb.offClick(back)
  }, [tab, setTab])

  const Page = PAGES[tab]
  return (
    <div className="relative h-full">
      <Snowfall />
      <Toast />
      {error ? (
        <div className="relative z-10 h-full grid place-items-center p-8 text-center">
          <div><SvgIcon name="tree" size={72} className="mx-auto bob" /><p className="mt-4 text-lg">{error}</p></div>
        </div>
      ) : !me ? (
        <div className="relative z-10 h-full grid place-items-center"><SvgIcon name="ornament" size={64} className="swing" /></div>
      ) : (
        <>
          <main className="relative z-10 h-full overflow-y-auto px-4 pt-4 pb-28"><AnimatePresence mode="wait"><Page key={tab} /></AnimatePresence></main>
          <TabBar />
        </>
      )}
    </div>
  )
}
