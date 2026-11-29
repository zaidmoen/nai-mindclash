import type { ReactNode } from 'react'
import { Check } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { useTranslation } from '../../../i18n'

export function Section({ number, title, description, icon: Icon, active, complete, children, className = '', displayNumber = number, totalSteps = 4 }: {
  number: number; title: string; description: string; icon: LucideIcon;
  active: boolean; complete: boolean; children: ReactNode; className?: string; displayNumber?: number; totalSteps?: number
}) {
  const t = useTranslation()
  return <section id={`registration-section-${number}`} className={`form-section ${active ? 'is-active' : ''} ${complete ? 'is-complete' : ''} ${className}`} aria-labelledby={`section-${number}`}>
    <div className="section-heading"><span className="section-icon-tile"><Icon className="section-icon" size={27} strokeWidth={1.5} aria-hidden="true" /></span>
      <div><h2 id={`section-${number}`}>{t(title)}</h2><p>{t(description)}</p></div>
      <span className={`section-status${complete ? ' section-status--filled' : ''}`}>{complete ? <><Check size={13} aria-hidden="true" />{t("Filled")}</> : t(`Step ${displayNumber} of ${totalSteps}`)}</span>
    </div>
    {children}
  </section>
}

