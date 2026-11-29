import type { ReactNode } from 'react'
import type { LucideIcon } from 'lucide-react'
import { useTranslation } from '../../../i18n'

export function Field({ id, label, icon: Icon, error, children }: {
  id: string; label: string; icon: LucideIcon; error?: string; children: ReactNode
}) {
  const t = useTranslation()
  return <div className={`field${error ? ' field--error' : ''}`}>
    <label htmlFor={id}>{t(label)} <span className="required" aria-hidden="true">*</span></label>
    <div className="field-control"><Icon size={18} aria-hidden="true" />{children}</div>
    {error && <p className="field-error" id={`${id}-error`}>{t(error)}</p>}
  </div>
}

