import { useStore } from '../store/useStore'
import ProfileInfo from '../components/ProfileInfo'
import Page from '../components/Page'
import SvgIcon from '../components/SvgIcon'
import { copyText, useTelegram } from '../hooks/useTelegram'

export default function Profile() {
  const { me, setTab, notify } = useStore()
  const { share } = useTelegram()
  if (!me) return null
  return (
    <Page title="Профиль" icon="user">
      <ProfileInfo me={me} />
      <div className="card space-y-2">
        <div className="text-xs text-frost/60">Реферальная ссылка</div>
        <div className="text-sm break-all text-gold">{me.ref_link}</div>
        <div className="flex gap-2">
          <button className="btn-gold flex-1 flex items-center justify-center gap-2" onClick={async () => notify((await copyText(me.ref_link)) ? 'Ссылка скопирована' : 'Не удалось скопировать', 'ok')}>
            <SvgIcon name="copy" size={18} />Копировать
          </button>
          <button className="btn-ghost" onClick={() => share(me.ref_link, 'Майним вместе в новогоднем боте!')}><SvgIcon name="share" size={20} /></button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <button className="btn-ghost flex items-center justify-center gap-2" onClick={() => setTab('referrals')}><SvgIcon name="users" size={20} />Рефералы</button>
        <button className="btn-ghost flex items-center justify-center gap-2" onClick={() => setTab('promo')}><SvgIcon name="gift" size={20} />Промокоды</button>
      </div>
    </Page>
  )
}
