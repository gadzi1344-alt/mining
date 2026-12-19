import SvgIcon, { IconName } from './SvgIcon'
import { Tab, useStore } from '../store/useStore'

const TABS: { id: Tab; icon: IconName; label: string }[] = [
  { id: 'home', icon: 'pickaxe', label: 'Майнинг' },
  { id: 'devices', icon: 'server', label: 'Устройства' },
  { id: 'bank', icon: 'bank', label: 'Банк' },
  { id: 'p2p', icon: 'swap', label: 'P2P' },
  { id: 'top', icon: 'trophy', label: 'Топ' },
]

export default function TabBar() {
  const { tab, setTab } = useStore()
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-20 px-3 pb-[max(8px,env(safe-area-inset-bottom))] pt-2 bg-gradient-to-t from-night via-night/95 to-transparent">
      <div className="flex rounded-2xl border border-gold/25 bg-navy/80 backdrop-blur-md p-1">
        {TABS.map((t) => {
          const on = tab === t.id
          return (
            <button key={t.id} onClick={() => setTab(t.id)}
              className={`flex-1 flex flex-col items-center gap-0.5 py-2 rounded-xl text-[11px] transition ${on ? 'bg-gold/15 text-gold' : 'text-frost/60'}`}>
              <SvgIcon name={t.icon} size={22} />{t.label}
            </button>
          )
        })}
      </div>
    </nav>
  )
}
