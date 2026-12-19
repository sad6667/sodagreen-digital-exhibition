import { motion } from 'framer-motion'
import type { ReissueInfo } from '../../types/exhibition'

interface ToggleProps {
  originalYear: string
  reissue: ReissueInfo
  selected: boolean
  onChange: (selected: boolean) => void
}

export function ReissueToggle({ originalYear, reissue, selected, onChange }: ToggleProps) {
  return <button className="reissue-toggle" type="button" role="switch" aria-checked={selected}
    aria-label={`复刻版切换，${originalYear} 原版与 ${reissue.reissueYear} ${reissue.label}`}
    onClick={() => onChange(!selected)}>
    <span data-selected={!selected}>{originalYear} 原版</span>
    <span className="reissue-slider">
      <motion.span initial={false} animate={{ x: selected ? 25 : 0 }} transition={{ type: 'spring', stiffness: 540, damping: 29 }} />
    </span>
    <span data-selected={selected}>{reissue.reissueYear} {reissue.label}</span>
  </button>
}
