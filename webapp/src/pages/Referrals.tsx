import { useApi } from '../hooks/useApi'
import { useStore } from '../store/useStore'
import Page from '../components/Page'
import SvgIcon from '../components/SvgIcon'
import { copyText, useTelegram } from '../hooks/useTelegram'
import { fmt } from '../api'

interface RefData { link: string; count: number; earned: number; bonus_inviter: number; percent: number; items: { name: string; username: string | null; earned: number; created_at: string }[] }

export default function Referrals() {
  const { data } = useApi<RefData>('/referrals')
  const notify = useStore((s) => s.notify)
  const { share } = useTelegram()
  return (
    <Page title="Рефералы" icon="users">
      <div className="card space-y-3">
        <div className="text-sm text-frost/70">За каждого друга: <b className="text-gold">{fmt(data?.bonus_inviter ?? 0)}</b> монет и <b className="text-gold">{data?.percent ?? 0}%</b> от его майнинга.</div>
        <div className="text-sm break-all text-gold">{data?.link}</div>
        <div className="flex gap-2">
          <button className="btn-gold flex-1 flex items-center justify-center gap-2" onClick={() => data && share(data.link, 'Майним вместе в новогоднем боте!')}><SvgIcon name="share" size={18} />Поделиться</button>
          <button className="btn-ghost" onClick={async () => data && notify((await copyText(data.link)) ? 'Ссылка скопирована' : 'Не удалось скопировать')}><SvgIcon name="copy" size={20} /></button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div className="card text-center"><div className="text-xs text-frost/60">Приглашено</div><div className="text-2xl font-extrabold">{data?.count ?? 0}</div></div>
        <div className="card text-center"><div className="text-xs text-frost/60">Заработано</div><div className="text-2xl font-extrabold text-gold">{fmt(data?.earned ?? 0)}</div></div>
      </div>
      <div className="space-y-2">
        {data?.items.map((r, i) => (
          <div key={i} className="card !p-3 flex items-center justify-between">
            <div><div className="font-semibold">{r.name}</div>{r.username && <div className="text-xs text-frost/50">@{r.username}</div>}</div>
            <div className="text-gold font-bold">+{fmt(r.earned)}</div>
          </div>
        ))}
        {data && !data.items.length && <div className="card text-center text-frost/60">Пока никого. Поделись ссылкой!</div>}
      </div>
    </Page>
  )
}
