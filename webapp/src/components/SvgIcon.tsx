import type { ReactElement } from 'react'

export type IconName =
  | 'coin' | 'pickaxe' | 'bank' | 'phone' | 'laptop' | 'server' | 'farm' | 'gift' | 'home' | 'user' | 'users'
  | 'swap' | 'trophy' | 'medal' | 'copy' | 'share' | 'flake' | 'tree' | 'ornament' | 'clock' | 'bolt' | 'up' | 'down'
  | 'check' | 'plus' | 'chat' | 'star' | 'gem'

const G = '#ffd700'
const stroke = { fill: 'none', stroke: 'currentColor', strokeWidth: 1.8, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const }

const P: Record<IconName, ReactElement> = {
  coin: (<><circle cx="12" cy="12" r="9" fill={G} /><circle cx="12" cy="12" r="6.4" fill="none" stroke="#b8860b" strokeWidth="1.4" /><path d="M12 7.6l1.3 2.7 3 .4-2.2 2.1.5 3-2.6-1.4-2.6 1.4.5-3-2.2-2.1 3-.4z" fill="#b8860b" /></>),
  pickaxe: (<g {...stroke}><path d="M5 5c4-2.5 10-1.5 14 3" /><path d="M5 5c-.5 4.5 1 8 4 10" /><path d="M13 7L4 20" /></g>),
  bank: (<g {...stroke}><path d="M3 9l9-5 9 5" /><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8" /><path d="M3 20h18" /></g>),
  phone: (<g {...stroke}><rect x="7" y="2.5" width="10" height="19" rx="2.5" /><path d="M11 18.5h2" /></g>),
  laptop: (<g {...stroke}><rect x="4.5" y="5" width="15" height="10" rx="1.5" /><path d="M2.5 19h19" /></g>),
  server: (<g {...stroke}><rect x="4" y="3.5" width="16" height="7" rx="1.8" /><rect x="4" y="13.5" width="16" height="7" rx="1.8" /><path d="M7.5 7h.01M7.5 17h.01M12 7h5M12 17h5" /></g>),
  farm: (<g {...stroke}><rect x="2.5" y="4" width="19" height="16" rx="2" /><circle cx="8" cy="10" r="2.4" /><circle cx="16" cy="10" r="2.4" /><circle cx="8" cy="16" r="1.2" /><circle cx="16" cy="16" r="1.2" /></g>),
  gift: (<g {...stroke}><rect x="3.5" y="9" width="17" height="11" rx="1.5" /><path d="M2.5 9h19v-3h-19zM12 6v14" /><path d="M12 6c-1-3-5-3.5-5-1.2C7 6 9 6 12 6zM12 6c1-3 5-3.5 5-1.2C17 6 15 6 12 6z" /></g>),
  home: (<g {...stroke}><path d="M3.5 11L12 4l8.5 7" /><path d="M6 10v9.5h12V10" /><path d="M10 19.5v-5h4v5" /></g>),
  user: (<g {...stroke}><circle cx="12" cy="8" r="4" /><path d="M4.5 20c.8-4 4-6 7.5-6s6.7 2 7.5 6" /></g>),
  users: (<g {...stroke}><circle cx="9" cy="8.5" r="3.5" /><path d="M2.5 19.5c.7-3.4 3.2-5 6.5-5s5.8 1.6 6.5 5" /><circle cx="17" cy="9.5" r="2.5" /><path d="M17.5 14.5c2.2.2 3.6 1.6 4 4" /></g>),
  swap: (<g {...stroke}><path d="M4 8h15l-3.5-3.5M20 16H5l3.5 3.5" /></g>),
  trophy: (<g {...stroke}><path d="M7 4h10v5a5 5 0 01-10 0z" /><path d="M7 6H4v1.5A3.5 3.5 0 007.5 11M17 6h3v1.5a3.5 3.5 0 01-3.5 3.5" /><path d="M12 14v4M8 20h8" /></g>),
  medal: (<><path d="M8 2l4 7 4-7" fill="none" stroke="currentColor" strokeWidth="1.6" /><circle cx="12" cy="15" r="6" fill="currentColor" /><circle cx="12" cy="15" r="3.8" fill="none" stroke="rgba(0,0,0,.35)" strokeWidth="1.2" /></>),
  copy: (<g {...stroke}><rect x="8.5" y="8.5" width="12" height="12" rx="2" /><path d="M15.5 8.5v-3a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2h3" /></g>),
  share: (<g {...stroke}><circle cx="6" cy="12" r="2.6" /><circle cx="17.5" cy="5.5" r="2.6" /><circle cx="17.5" cy="18.5" r="2.6" /><path d="M8.3 10.7l7-4M8.3 13.3l7 4" /></g>),
  flake: (<g {...stroke}><path d="M12 2.5v19M3.8 7.2l16.4 9.6M20.2 7.2L3.8 16.8" /><path d="M9.5 4.5L12 7l2.5-2.5M9.5 19.5L12 17l2.5 2.5" /></g>),
  tree: (<><path d="M12 2.5l-4.5 6h2.5l-4 5.5h3L5 20h14l-4-6h3l-4-5.5h2.5z" fill="#2fbf71" /><rect x="10.7" y="20" width="2.6" height="2" fill="#8b5a2b" /><circle cx="10" cy="12" r="1" fill={G} /><circle cx="14" cy="16.5" r="1" fill="#e0405a" /><path d="M12 1.2l.7 1.4 1.5.2-1.1 1 .3 1.5-1.4-.8-1.4.8.3-1.5-1.1-1 1.5-.2z" fill={G} /></>),
  ornament: (<><path d="M12 2v3" stroke="currentColor" strokeWidth="1.6" /><rect x="10" y="4" width="4" height="2.2" rx=".6" fill={G} /><circle cx="12" cy="14" r="7.5" fill="#e0405a" /><path d="M6 12.5c3-2 9-2 12 0" stroke={G} strokeWidth="1.4" fill="none" /><ellipse cx="9.2" cy="10.6" rx="1.6" ry="2.4" fill="rgba(255,255,255,.35)" transform="rotate(30 9.2 10.6)" /></>),
  clock: (<g {...stroke}><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3.2 2" /></g>),
  bolt: (<path d="M13.5 2L5 13.5h6l-1 8.5 8.5-11.5h-6z" fill={G} />),
  up: (<g {...stroke}><path d="M12 19V5M6 11l6-6 6 6" /></g>),
  down: (<g {...stroke}><path d="M12 5v14M6 13l6 6 6-6" /></g>),
  check: (<g {...stroke}><path d="M4.5 12.5l5 5 10-11" /></g>),
  plus: (<g {...stroke}><path d="M12 5v14M5 12h14" /></g>),
  chat: (<g {...stroke}><path d="M4 5h16v11H9.5L5 20v-4H4z" /></g>),
  star: (<path d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3-5.6-3-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z" fill="currentColor" />),
  gem: (<><path d="M6 4h12l4 5-10 12L2 9z" fill="#5cc8ff" /><path d="M2 9h20M9 4l-2 5 5 12 5-12-2-5" fill="none" stroke="rgba(255,255,255,.7)" strokeWidth="1.2" /></>),
}

export default function SvgIcon({ name, size = 24, className = '', color }: { name: IconName; size?: number; className?: string; color?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" className={className} style={color ? { color } : undefined} aria-hidden>
      {P[name]}
    </svg>
  )
}
