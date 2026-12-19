import { motion } from 'framer-motion'
import type { ReactNode } from 'react'
import SvgIcon, { IconName } from './SvgIcon'

export default function Page({ title, icon, children, right }: { title: string; icon: IconName; children: ReactNode; right?: ReactNode }) {
  return (
    <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.25 }} className="space-y-3">
      <div className="flex items-center justify-between">
        <h1 className="flex items-center gap-2 text-2xl font-extrabold"><SvgIcon name={icon} size={26} className="text-gold" />{title}</h1>
        {right}
      </div>
      {children}
    </motion.div>
  )
}
