import { AnimatePresence, motion } from 'framer-motion'
import { useStore } from '../store/useStore'

export default function Toast() {
  const toast = useStore((s) => s.toast)
  return (
    <AnimatePresence>
      {toast && (
        <motion.div initial={{ y: -40, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: -40, opacity: 0 }}
          className={`fixed top-[max(12px,env(safe-area-inset-top))] left-4 right-4 z-50 rounded-xl px-4 py-3 text-center font-semibold shadow-xl ${toast.kind === 'ok' ? 'bg-pine text-night' : 'bg-berry text-white'}`}>
          {toast.text}
        </motion.div>
      )}
    </AnimatePresence>
  )
}
