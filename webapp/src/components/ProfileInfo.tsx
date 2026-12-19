import type { Me } from '../api'
import { fmt } from '../api'
import SvgIcon, { IconName } from './SvgIcon'
import { Counter } from './BalanceCard'

function Stat({ icon, label, value }: { icon: IconName; label: string; value: string }) {
  return (
    <div className="card !p-3 flex items-center gap-3">
      <SvgIcon name={icon} size={22} className="text-gold" />
      <div><div className="text-xs text-frost/60">{label}</div><div className="font-bold">{value}</div></div>
    </div>
  )
}

export default function ProfileInfo({ me }: { me: Me }) {
  return (
    <div className="space-y-3">
      <div className="card flex items-center gap-4">
        {me.photo_url
          ? <img src={me.photo_url} alt="" className="w-16 h-16 rounded-full border-2 border-gold object-cover" />
          : <div className="w-16 h-16 rounded-full border-2 border-gold bg-night grid place-items-center text-gold"><SvgIcon name="user" size={34} /></div>}
        <div className="min-w-0">
          <div className="text-xl font-extrabold truncate">{me.first_name}</div>
          {me.username && <div className="text-frost/60 text-sm">@{me.username}</div>}
          <div className="mt-1 flex items-center gap-1.5"><SvgIcon name="coin" size={18} /><Counter value={me.balance} className="font-bold text-gold" /></div>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <Stat icon="pickaxe" label="Всего намайнено" value={fmt(me.total_mined)} />
        <Stat icon="server" label="Устройств (уровней)" value={String(me.devices)} />
        <Stat icon="users" label="Рефералов" value={String(me.referrals)} />
        <Stat icon="trophy" label="Место в топе" value={`#${me.rank}`} />
        <Stat icon="gem" label="Ёлочные шары" value={fmt(me.gems)} />
        <Stat icon="clock" label="Регистрация" value={new Date(me.created_at).toLocaleDateString('ru-RU')} />
      </div>
    </div>
  )
}
