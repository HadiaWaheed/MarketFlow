import { motion } from 'framer-motion'
import { LockKeyhole } from 'lucide-react'
import { Surface } from '../components/ui/surface'

export function UpcomingPage({ title }: { title: string }) {
  return (
    <div className="upcoming-page">
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
        <Surface className="upcoming-card">
          <div className="upcoming-icon"><LockKeyhole size={22} /></div>
          <span>Upcoming module</span>
          <h1>{title}</h1>
          <p>This workspace section will connect to MarketFlow’s authenticated backend APIs in a later phase.</p>
          <small>No data or functionality is simulated on this page.</small>
        </Surface>
      </motion.div>
    </div>
  )
}
