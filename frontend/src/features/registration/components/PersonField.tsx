import type { ChangeEvent } from 'react'
import { ChevronDown } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { useTranslation } from '../../../i18n'
import { majors } from '../types'
import type { Person, Leader, Errors } from '../types'
import { Field } from './Field'

export function PersonField({ prefix, person, field, label, icon: Icon, placeholder, onChange, errors }: { prefix: string; person: Person | Leader; field: keyof Leader; label: string; icon: LucideIcon; placeholder: string; onChange: (value: string) => void; errors: Errors }) {
  const key = field
  const t = useTranslation()
  const id = `${prefix}.${key}`
  const value = person[key as keyof Person] ?? (person as Leader)[key]
  const attrs = { id, name: id, required: true, 'aria-invalid': Boolean(errors[id]), 'aria-describedby': errors[id] ? `${id}-error` : undefined, value, onChange: (event: ChangeEvent<HTMLInputElement | HTMLSelectElement>) => onChange(event.target.value) }
  return <Field id={id} label={label} icon={Icon} error={errors[id]}>
    {key === 'major' || key === 'academic_year' ? <>
      <select {...attrs} autoComplete="off"><option value="" disabled>{t(placeholder)}</option>
        {key === 'major' ? majors.map(major => <option key={major} value={major}>{t(major)}</option>) : Array.from({ length: 10 }, (_, index) => <option value={index + 1} key={index}>{t(index < 5 ? ['First year', 'Second year', 'Third year', 'Fourth year', 'Fifth year'][index] : `Year ${index + 1}`)}</option>)}
      </select><ChevronDown className="select-chevron" size={16} aria-hidden="true" />
    </> : <input {...attrs} placeholder={t(placeholder)} type={key === 'email' ? 'email' : key === 'whatsapp' ? 'tel' : 'text'} inputMode={key === 'student_id' ? 'numeric' : undefined} maxLength={key === 'student_id' ? 12 : key === 'full_name' ? 120 : key === 'email' ? 254 : 40} autoComplete={key === 'full_name' ? 'name' : key === 'email' ? 'email' : key === 'whatsapp' ? 'tel' : 'off'} dir={key === 'full_name' ? 'auto' : 'ltr'} />}
  </Field>
}

