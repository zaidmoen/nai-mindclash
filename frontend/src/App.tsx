import { useEffect, useRef, useState } from 'react'
import type { FormEvent, ReactNode } from 'react'
import {
  ArrowRight, CalendarDays, Check, CheckCheck, ChevronDown, Copy,
  Crown, Lightbulb, Rocket, GraduationCap, IdCard, Info, Layers3, LoaderCircle,
  LockKeyhole, Mail, MessageCircle, RotateCcw, ShieldCheck,
  Trophy, UserRound, UsersRound, X, CircleAlert,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import { LanguageContext, useTranslation, translate } from './i18n'
import type { Language } from './i18n'
import { Languages } from 'lucide-react'

type Person = { full_name: string; student_id: string; major: string; whatsapp: string }
type Leader = Person & { academic_year: string; email: string }
type RegistrationConfig = { registration_open: boolean; min_team_size: number; max_team_size: number; individual_registration?: boolean }
type Receipt = { registration_code: string; team_name: string; team_size: number; status: string; missing_members?: number }
type Errors = Record<string, string>

const emptyPerson = (): Person => ({ full_name: '', student_id: '', major: '', whatsapp: '' })
const emptyLeader = (): Leader => ({ ...emptyPerson(), academic_year: '', email: '' })
const majors = ['Artificial Intelligence', 'Computer Science', 'Computer Engineering', 'Data Science', 'Information Technology', 'Management Information Systems', 'Cybersecurity', 'Electrical Engineering', 'Mathematics', 'Other']
const apiBase = (import.meta.env.VITE_API_BASE_URL || '/api/v1').replace(/\/$/, '')
const normalizePhone = (value: string) => {
  let phone = value.replace(/[\s().-]/g, '')
  if (phone.startsWith('00')) phone = `+${phone.slice(2)}`
  if (/^05[69]\d{7}$/.test(phone)) phone = `+970${phone.slice(1)}`
  return phone
}

function Field({ id, label, icon: Icon, error, children }: {
  id: string; label: string; icon: LucideIcon; error?: string; children: ReactNode
}) {
  const t = useTranslation()
  return <div className={`field${error ? ' field--error' : ''}`}>
    <label htmlFor={id}>{t(label)} <span className="required" aria-hidden="true">*</span></label>
    <div className="field-control"><Icon size={18} aria-hidden="true" />{children}</div>
    {error && <p className="field-error" id={`${id}-error`}>{t(error)}</p>}
  </div>
}

function Section({ number, title, description, icon: Icon, active, complete, children, className = '', displayNumber = number, totalSteps = 4 }: {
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

function BrandSidebar() {
  const t = useTranslation()
  return <aside className="brand-sidebar" aria-label={t("About NAI MINDCLASH")}>
    <div className="brand-header">
      <a className="society-brand" href="#registration" aria-label={t("Najah AI Society - team registration")}>
        <img src="/assets/nai-logo-transparent.png" width="1873" height="840" alt="NAI - Najah AI Society" />
      </a>
      <span className="competition-label">{t("University Tech Competition")}</span>
    </div>
    <div className="event-identity">
      <h2 className="event-wordmark" aria-label="NAI MINDCLASH"><span>NAI</span><strong>MINDCLASH</strong></h2>
      <p className="tagline"><span>{t("Think.")}</span> <span>{t("Compete.")}</span> <span>{t("Conquer.")}</span></p>
    </div>
    <p className="event-description">{t("A competitive experience that challenges your mind, teamwork, and problem-solving skills in a unique AI-inspired atmosphere.")}</p>
    <div className="hero-art"><img src="/assets/mindclash-brain-hero.webp" width="1122" height="1402" alt="A luminous violet glass brain floating above obsidian rocks, surrounded by a blue and purple holographic orbit" fetchPriority="high" /></div>
    <ul className="event-features">
      {([[Trophy, 'Compete', 'Rise to the challenge'], [Lightbulb, 'Innovate', 'Think beyond the ordinary'], [Rocket, 'Make Impact', 'Go further together']] as const).map(([Icon, title, description]) =>
        <li key={title}><Icon size={29} strokeWidth={1.4} aria-hidden="true" /><strong>{t(title)}</strong><span>{t(description)}</span></li>,
      )}
    </ul>
  </aside>
}

function PrivacyDialog({ onClose }: { onClose: () => void }) {
  const t = useTranslation()
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => { dialog.current?.showModal() }, [])
  return <dialog ref={dialog} className="privacy-dialog" aria-labelledby="privacy-title" onClose={onClose} onClick={event => { if (event.target === event.currentTarget) dialog.current?.close() }}>
    <div className="dialog-heading"><ShieldCheck size={27} /><h2 id="privacy-title">{t("Event privacy notice")}</h2><button type="button" className="icon-button" onClick={() => dialog.current?.close()} aria-label={t("Close privacy notice")}><X size={20} /></button></div>
    <p>{t("Najah AI Society collects the information in this form to organize NAI MINDCLASH, review team registrations, and contact participants about the event.")}</p>
    <p>{t("Authorized organizers can access your team’s details. Your team leader and members may be contacted via WhatsApp; the leader may also be contacted by email.")}</p>
    <p>{t("This form does not save your personal details in browser storage. Registration is subject to organizer approval.")}</p>
    <p>{t("For questions about your data, deletion, or the retention period, please contact Najah AI Society through the official channel where you received the event invitation.")}</p>
    <button className="secondary-button" type="button" onClick={() => dialog.current?.close()}>{t("Got it")}</button>
  </dialog>
}

export default function App() {
  const [lang, setLang] = useState<Language>(() => { try { return localStorage.getItem("mindclash-language") === "ar" ? "ar" : "en" } catch { return "en" } })
  const t = (value: string) => translate(lang, value)
  useEffect(() => { document.documentElement.lang = lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr"; try { localStorage.setItem("mindclash-language", lang) } catch { /* storage unavailable */ } }, [lang])
  const [teamName, setTeamName] = useState('')
  const [leader, setLeader] = useState<Leader>(emptyLeader)
  const [teamSize, setTeamSize] = useState<1 | 3 | 4>(4)
  const [members, setMembers] = useState<Person[]>(() => Array.from({ length: 3 }, emptyPerson))
  const [confirmations, setConfirmations] = useState([false, false, false])
  const [config, setConfig] = useState<RegistrationConfig | null>(null)
  const [configError, setConfigError] = useState(false)
  const [configAttempt, setConfigAttempt] = useState(0)
  const [errors, setErrors] = useState<Errors>({})
  const [notice, setNotice] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [retryAt, setRetryAt] = useState(0)
  const [secondsLeft, setSecondsLeft] = useState(0)
  const [receipt, setReceipt] = useState<Receipt | null>(null)
  const [copied, setCopied] = useState(false)
  const [showPrivacy, setShowPrivacy] = useState(false)
  const [activeSection, setActiveSection] = useState(1)
  const submitLock = useRef(false)
  const formRef = useRef<HTMLFormElement>(null)
  const receiptRef = useRef<HTMLDivElement>(null)
  const copyTimer = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    setConfigError(false)
    setConfig(null)
    const timeout = setTimeout(() => controller.abort(), 12000)
    fetch(`${apiBase}/registration/config/`, { signal: controller.signal, cache: 'no-store' })
      .then(async response => {
        if (!response.ok) throw new Error('config')
        const result: RegistrationConfig = await response.json()
        if (typeof result.registration_open !== 'boolean' || result.min_team_size !== 3 || result.max_team_size !== 4) throw new Error('config')
        setConfig(result)
      }).catch(() => { if (!cancelled) setConfigError(true) }).finally(() => clearTimeout(timeout))
    let cancelled = false
    return () => { cancelled = true; clearTimeout(timeout); controller.abort() }
  }, [configAttempt])

  useEffect(() => {
    if (!retryAt) return
    const tick = () => setSecondsLeft(Math.max(0, Math.ceil((retryAt - Date.now()) / 1000)))
    tick()
    const timer = setInterval(tick, 1000)
    return () => clearInterval(timer)
  }, [retryAt])

  useEffect(() => {
    if (receipt) receiptRef.current?.focus()
  }, [receipt])

  useEffect(() => () => { if (copyTimer.current) clearTimeout(copyTimer.current) }, [])

  const clearError = (path: string) => setErrors(previous => {
    const next = { ...previous }; delete next[path]; return next
  })
  const updateLeader = (key: keyof Leader, value: string) => { setLeader(previous => ({ ...previous, [key]: value })); clearError(`leader.${key}`) }
  const updateMember = (index: number, key: keyof Person, value: string) => {
    setMembers(previous => previous.map((member, i) => i === index ? { ...member, [key]: value } : member))
    clearError(`members.${index}.${key}`)
  }
  // One source of truth: the selected total includes the leader.
  const activeMembers = members.slice(0, teamSize - 1)
  const selectTeamSize = (size: 1 | 3 | 4) => {
    if (size === teamSize) return
    setTeamSize(size)
    setErrors(previous => Object.fromEntries(Object.entries(previous).filter(([key]) => !key.startsWith('members') && !key.startsWith('confirmation.') && key !== 'team_size')))
    setConfirmations([false, false, false])
    setNotice('')
  }
  const completion = [
    teamSize === 1 || teamName.trim().length > 0,
    Object.values(leader).every(value => value.trim().length > 0),
    activeMembers.every(member => Object.values(member).every(value => value.trim().length > 0)),
    confirmations.every(Boolean),
  ]

  function validate() {
    const next: Errors = {}
    const text = (value: string, path: string, name: string, max: number) => {
      if (!value.trim()) next[path] = `${name} is required.`
      else if (value.trim().length > max) next[path] = `Use ${max} characters or fewer.`
      else if (/[\p{Cc}\p{Cf}]/u.test(value)) next[path] = 'Please remove special control characters.'
    }
    if (teamSize !== 1) text(teamName, 'team_name', 'Team name', 80)
    const ids = new Map<string, string>()
    const validatePerson = (person: Person, prefix: string) => {
      text(person.full_name, `${prefix}.full_name`, 'Full name', 120)
      text(person.major, `${prefix}.major`, 'Major', 120)
      if (!/^\d{6,12}$/.test(person.student_id.trim())) next[`${prefix}.student_id`] = 'Enter a student ID with 6–12 digits.'
      else {
        const existing = ids.get(person.student_id.trim())
        if (existing) { next[`${prefix}.student_id`] = 'Each teammate needs a different student ID.'; next[existing] = 'Each teammate needs a different student ID.' }
        ids.set(person.student_id.trim(), `${prefix}.student_id`)
      }
      if (!/^\+[1-9]\d{7,14}$/.test(normalizePhone(person.whatsapp))) next[`${prefix}.whatsapp`] = 'Enter a valid WhatsApp number, e.g. +970 59 123 4567.'
    }
    validatePerson(leader, 'leader')
    if (!leader.academic_year) next['leader.academic_year'] = 'Select your academic year.'
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(leader.email.trim())) next['leader.email'] = 'Enter a valid email address.'
    activeMembers.forEach((member, index) => validatePerson(member, `members.${index}`))
    confirmations.forEach((checked, index) => { if (!checked) next[`confirmation.${index}`] = 'Please confirm before registering.' })
    return next
  }

  function focusFirstError(next: Errors) {
    requestAnimationFrame(() => {
      const control = formRef.current?.querySelector<HTMLElement>('[aria-invalid="true"]')
      control?.focus()
      control?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'center' })
    })
    setNotice(`Please check ${Object.keys(next).length === 1 ? 'the highlighted field' : 'the highlighted fields'} and try again.`)
  }

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (submitLock.current || !config?.registration_open || secondsLeft > 0) return
    const next = validate()
    setErrors(next)
    setNotice('')
    if (Object.keys(next).length) { focusFirstError(next); return }
    submitLock.current = true
    setSubmitting(true)
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 25000)
    try {
      const response = await fetch(`${apiBase}/registrations/`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: controller.signal,
        body: JSON.stringify({
          team_name: teamSize === 1 ? '' : teamName.trim(), team_size: teamSize,
          leader: { ...leader, full_name: leader.full_name.trim(), student_id: leader.student_id.trim(), email: leader.email.trim(), academic_year: Number(leader.academic_year), whatsapp: normalizePhone(leader.whatsapp) },
          members: activeMembers.map(member => ({ ...member, full_name: member.full_name.trim(), student_id: member.student_id.trim(), whatsapp: normalizePhone(member.whatsapp) })),
          consent: confirmations[0] && confirmations[2], information_accurate: confirmations[1],
        }),
      })
      const data = await response.json().catch(() => null)
      if (response.status === 201 && data && typeof data.registration_code === 'string' && typeof data.team_name === 'string' && data.team_size === teamSize) {
        setReceipt(data)
        setTeamName(''); setTeamSize(4); setLeader(emptyLeader()); setMembers(Array.from({ length: 3 }, emptyPerson)); setConfirmations([false, false, false]); setErrors({})
      } else if (response.status === 400 && data) {
        const serverErrors: Errors = {}
        const flatten = (value: unknown, path = '') => {
          if (Array.isArray(value) && value.every(item => typeof item === 'string')) serverErrors[path] = value.join(' ')
          else if (value && typeof value === 'object') Object.entries(value).forEach(([key, child]) => flatten(child, path ? `${path}.${key}` : key))
          else if (typeof value === 'string') serverErrors[path] = value
        }
        flatten(data)
        if (serverErrors.consent) serverErrors['confirmation.0'] = serverErrors.consent
        if (serverErrors.information_accurate) serverErrors['confirmation.1'] = serverErrors.information_accurate
        setErrors(serverErrors)
        focusFirstError(serverErrors)
        const generalErrors = Object.entries(serverErrors).filter(([key]) => key === 'members' || key === 'non_field_errors' || key === 'team_size')
        if (generalErrors.length) setNotice(generalErrors.map(([, message]) => message).join(' '))
      } else if (response.status === 403) {
        setConfig(previous => previous ? { ...previous, registration_open: false } : previous)
        setNotice('Registration is now closed. Please contact Najah AI Society for updates.')
      } else if (response.status === 409) {
        setNotice('This registration conflicts with an existing team or student. Check your team details or contact the organizers.')
      } else if (response.status === 429) {
        const value = response.headers.get('Retry-After') || '60'
        const delay = /^\d+$/.test(value) ? Number(value) * 1000 : Math.max(1000, Date.parse(value) - Date.now())
        setRetryAt(Date.now() + (Number.isFinite(delay) ? delay : 60000))
        setNotice('Too many registration attempts. Please wait before submitting again.')
      } else {
        setNotice('We could not confirm your registration. Please contact the organizers before submitting again, as your team may already have been received.')
      }
    } catch {
      setNotice('The connection was interrupted and we could not confirm your registration. Contact the organizers before trying again to avoid a duplicate.')
    } finally {
      clearTimeout(timeout); setSubmitting(false); submitLock.current = false
    }
  }

  function renderPersonField(prefix: string, person: Person | Leader, key: keyof Leader, label: string, Icon: LucideIcon, placeholder: string, onChange: (value: string) => void) {
    const id = `${prefix}.${key}`
    const value = person[key as keyof Person] ?? (person as Leader)[key]
    const attrs = { id, name: id, required: true, 'aria-invalid': Boolean(errors[id]), 'aria-describedby': errors[id] ? `${id}-error` : undefined, value, onChange: (event: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => onChange(event.target.value) }
    return <Field id={id} label={label} icon={Icon} error={errors[id]}>
      {key === 'major' || key === 'academic_year' ? <>
        <select {...attrs} autoComplete="off"><option value="" disabled>{t(placeholder)}</option>
          {key === 'major' ? majors.map(major => <option key={major} value={major}>{t(major)}</option>) : Array.from({ length: 10 }, (_, index) => <option value={index + 1} key={index}>{t(index < 5 ? ['First year', 'Second year', 'Third year', 'Fourth year', 'Fifth year'][index] : `Year ${index + 1}`)}</option>)}
        </select><ChevronDown className="select-chevron" size={16} aria-hidden="true" />
      </> : <input {...attrs} placeholder={t(placeholder)} type={key === 'email' ? 'email' : key === 'whatsapp' ? 'tel' : 'text'} inputMode={key === 'student_id' ? 'numeric' : undefined} maxLength={key === 'student_id' ? 12 : key === 'full_name' ? 120 : key === 'email' ? 254 : 40} autoComplete={key === 'full_name' ? 'name' : key === 'email' ? 'email' : key === 'whatsapp' ? 'tel' : 'off'} dir={key === 'full_name' ? 'auto' : 'ltr'} />}
    </Field>
  }

  const closed = config && !config.registration_open
  const navigateToSection = (number: number) => {
    setActiveSection(number)
    const section = document.getElementById(`registration-section-${number}`)
    section?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'start' })
    section?.querySelector<HTMLElement>('input, select')?.focus({ preventScroll: true })
  }
  return <LanguageContext.Provider value={lang}>
    <div className="ambient ambient--top" aria-hidden="true" /><div className="ambient ambient--bottom" aria-hidden="true" />
    <div className="page-shell">
      <BrandSidebar />
      <main className="registration-panel" id="registration">
        <div className="language-toolbar"><button type="button" className="language-switch" aria-label={lang === "ar" ? "Switch to English" : "التبديل إلى العربية"} onClick={() => setLang(current => current === "en" ? "ar" : "en")}><Languages size={18} aria-hidden="true" /><span lang={lang === "en" ? "ar" : "en"}>{lang === "en" ? "العربية" : "English"}</span></button></div>
        {receipt ? <div className="success-state" ref={receiptRef} tabIndex={-1}>
          <div className="success-icon"><CheckCheck size={44} strokeWidth={1.6} /></div>
          <p className="success-status">{t("REGISTRATION RECEIVED")}</p><h1>{t("You’re in the queue,")}<br /><span>{receipt.team_name}.</span></h1>
          <p className="success-description">{t(receipt.team_size === 1 ? 'Your individual registration is received. NAI organizers will contact you to help find your team.' : receipt.team_size === 3 ? 'Your provisional registration is received. The organizers will help find your fourth teammate before the competition.' : 'Four minds. One exciting challenge ahead. Your registration is now pending review by the NAI MINDCLASH organizers.')}</p>
          <div className="receipt"><span>{t("Your registration reference")}</span><code>{receipt.registration_code}</code>
            <button type="button" className="secondary-button" onClick={async () => { try { await navigator.clipboard.writeText(receipt.registration_code); setCopied(true); copyTimer.current = setTimeout(() => setCopied(false), 2500) } catch { setNotice('Copy is unavailable. Please select and copy your reference above.') } }}>{copied ? <Check size={16} /> : <Copy size={16} />}{t(copied ? 'Copied' : 'Copy reference')}</button>
          </div>
          <p className="success-next"><MessageCircle size={20} />{t("Keep an eye on WhatsApp and your email for updates from the organizers.")}</p>
          <p className="receipt-note">{t("Save your reference. This receipt confirms submission; it does not confirm acceptance.")}</p>
          {notice && <p role="status">{t(notice)}</p>}
          <button className="text-button" type="button" onClick={() => { setReceipt(null); setCopied(false); setNotice(''); setActiveSection(1) }}><RotateCcw size={15} />{t("Register another team")}</button>
        </div> : <>
          <header className="registration-header">
            <div className="header-copy"><h1>{t("Team Registration")}</h1><p>{t("Register your team for NAI MINDCLASH. Your next challenge starts here.")}</p></div>
            <div className="event-badge"><CalendarDays size={22} strokeWidth={1.5} aria-hidden="true" /><div><strong>NAI MINDCLASH</strong><span>{t("University Tech Competition")}</span></div></div>
          </header>
          <nav className={`progress${teamSize === 1 ? " progress--individual" : ""}`} aria-label={t("Registration sections")}>
            {['Team Information', 'Team Leader', 'Team Members', 'Final Confirmation'].map((label, index) => teamSize === 1 && index === 2 ? null : <button type="button" key={label} className={`progress-step ${index + 1 === activeSection ? 'is-current' : ''} ${completion[index] ? 'is-filled' : ''}`} aria-label={`${t(label)}${completion[index] ? ` — ${t("Filled")}` : ""}`} aria-current={index + 1 === activeSection ? 'step' : undefined} onClick={() => navigateToSection(index + 1)}><span className="progress-node">{completion[index] ? <Check size={16} /> : teamSize === 1 && index === 3 ? 3 : index + 1}</span><span className="progress-name">{t(teamSize === 1 && index === 0 ? "Registration type" : teamSize === 1 && index === 1 ? "Your Information" : label)}</span></button>)}
          </nav>

          {(configError || closed || notice) && <div className="notice" role="alert"><CircleAlert size={19} /><div>{configError ? <><p>{t("We couldn’t connect to registration. Check your connection and try again.")}</p><button type="button" className="text-button" onClick={() => setConfigAttempt(previous => previous + 1)}><RotateCcw size={14} />{t("Reconnect")}</button></> : <p>{t(closed ? 'Registration is currently closed. Please follow Najah AI Society for updates.' : notice)}</p>}</div></div>}

          <form ref={formRef} onSubmit={submit} noValidate>
            <fieldset className="registration-fields" disabled={submitting}>
              <div className="form-timeline">
                <div onFocusCapture={() => setActiveSection(1)}><Section number={1} totalSteps={teamSize === 1 ? 3 : 4} title={teamSize === 1 ? "Registration type" : "Team Information"} description={teamSize === 1 ? "Choose how you want to participate." : "Basic details about your team."} icon={Layers3} active={activeSection === 1} complete={completion[0]}>
                  <div className={`team-info-grid${teamSize === 1 ? " team-info-grid--individual" : ""}`}>{teamSize !== 1 && <Field id="team_name" label="Team Name" icon={UsersRound} error={errors.team_name}><input id="team_name" name="team_name" value={teamName} onChange={event => { setTeamName(event.target.value); clearError('team_name') }} placeholder={t("e.g. CodeStorm")} maxLength={80} required aria-invalid={Boolean(errors.team_name)} aria-describedby={errors.team_name ? 'team_name-error' : undefined} autoComplete="off" dir="auto" /></Field>}
                    <div className="team-size"><span className="field-label">{t("Number of Team Members")}</span><div className="roster-choice" role="radiogroup" aria-label={t("Current team size")}>{(config?.individual_registration ? [4, 3, 1] as const : [4, 3] as const).map(size => <label className="roster-option" key={size}><input type="radio" name="team_size" value={size} checked={teamSize === size} onChange={() => selectTeamSize(size)} /><span className="roster-option-copy"><strong>{t(size === 1 ? "Register individually" : `${size} members`)}</strong><small>{t(size === 1 ? 'Find me a team' : size === 4 ? 'Complete team' : 'Need one teammate')}</small></span></label>)}</div><span className="field-hint">{t(teamSize === 1 ? "Register on your own. Our organizers will help you join a four-person team." : "Every competing team must have 4 members. We can help complete a team of 3.")}</span></div>
                  </div>
                </Section></div>

                <div onFocusCapture={() => setActiveSection(2)}><Section number={2} totalSteps={teamSize === 1 ? 3 : 4} title={teamSize === 1 ? "Your Information" : "Team Leader Information"} description={teamSize === 1 ? "Enter your own contact and university details." : "Your team’s main point of contact. Lead the way."} icon={Crown} active={activeSection === 2} complete={completion[1]}>
                  <div className="leader-grid">
                    {renderPersonField('leader', leader, 'full_name', 'Full Name', UserRound, 'Enter your full name', value => updateLeader('full_name', value))}
                    {renderPersonField('leader', leader, 'student_id', 'Student ID', IdCard, 'e.g. 12428015', value => updateLeader('student_id', value))}
                    {renderPersonField('leader', leader, 'major', 'Major (Specialization)', GraduationCap, 'Select your major', value => updateLeader('major', value))}
                    {renderPersonField('leader', leader, 'academic_year', 'Academic Year', CalendarDays, 'Select your academic year', value => updateLeader('academic_year', value))}
                    {renderPersonField('leader', leader, 'whatsapp', 'WhatsApp Number', MessageCircle, 'e.g. +970 59 123 4567', value => updateLeader('whatsapp', value))}
                    {renderPersonField('leader', leader, 'email', 'Email Address', Mail, 'e.g. name@najah.edu', value => updateLeader('email', value))}
                  </div>
                </Section></div>

                {teamSize !== 1 && <div onFocusCapture={() => setActiveSection(3)}><Section number={3} title="Team Members" description={`${teamSize - 1} teammates + 1 team leader = ${teamSize} registered members.`} icon={UsersRound} active={activeSection === 3} complete={completion[2]} className="members-section">
                  <div className="members-list" id="team-members-list">{activeMembers.map((member, index) => <div className="member-row" key={index} role="group" aria-label={t(`Member ${index + 2}`)}>
                    <div className="member-badge"><UserRound size={21} strokeWidth={1.5} /><span>{t(`Member ${index + 2}`)}</span></div>
                    <div className="member-fields">
                      {renderPersonField(`members.${index}`, member, 'full_name', 'Full Name', UserRound, 'Full name', value => updateMember(index, 'full_name', value))}
                      {renderPersonField(`members.${index}`, member, 'student_id', 'Student ID', IdCard, 'e.g. 12428015', value => updateMember(index, 'student_id', value))}
                      {renderPersonField(`members.${index}`, member, 'major', 'Major', GraduationCap, 'Select major', value => updateMember(index, 'major', value))}
                      {renderPersonField(`members.${index}`, member, 'whatsapp', 'WhatsApp', MessageCircle, '+970 59 123 4567', value => updateMember(index, 'whatsapp', value))}
                    </div>
                  </div>)}</div>
                  <div className="roster-note"><Info size={14} /><span>{t(teamSize === 3 ? 'One seat is open. NAI organizers will help find your fourth teammate.' : 'Your team has all four members, including the leader.')}</span></div>
                </Section></div>}

                <div onFocusCapture={() => setActiveSection(4)}><Section number={4} displayNumber={teamSize === 1 ? 3 : 4} totalSteps={teamSize === 1 ? 3 : 4} title="Final Confirmation" description="One last check before the challenge begins." icon={ShieldCheck} active={activeSection === 4} complete={completion[3]}>
                  <div className="confirmations">{[
                    teamSize === 1 ? 'I agree to participate in NAI MINDCLASH and allow the organizers to use my information to arrange a team and contact me.' : 'All listed team members agree to participate in NAI MINDCLASH and to the collection and use of their details for event organization.',
                    'I confirm that all submitted information is accurate and complete.',
                    teamSize === 1 ? 'I understand the organizers may contact me via WhatsApp about my team and event details.' : 'I understand that organizers will contact the team leader and members via WhatsApp about event details and updates.',
                  ].map((label, index) => <div className="confirmation-item" key={index}><label className={`checkbox-label ${errors[`confirmation.${index}`] ? 'checkbox-label--error' : ''}`}><input id={`confirmation.${index}`} type="checkbox" checked={confirmations[index]} onChange={event => { setConfirmations(previous => previous.map((checked, i) => i === index ? event.target.checked : checked)); clearError(`confirmation.${index}`) }} required aria-invalid={Boolean(errors[`confirmation.${index}`])} aria-describedby={errors[`confirmation.${index}`] ? `confirmation-${index}-error` : undefined} /><span>{t(label)} <span className="required" aria-hidden="true">*</span></span></label>{errors[`confirmation.${index}`] && <p className="field-error" id={`confirmation-${index}-error`}>{t(errors[`confirmation.${index}`])}</p>}</div>)}</div>
              <div className="submit-area"><button className="register-button" type="submit" disabled={submitting || !config?.registration_open || secondsLeft > 0}>
                {submitting || (!config && !configError) ? <LoaderCircle className="spin" size={23} /> : <Rocket size={23} strokeWidth={1.6} />}
                <span>{t(submitting ? 'Registering your team…' : secondsLeft > 0 ? `Try again in ${secondsLeft}s` : closed ? 'Registration closed' : !config && !configError ? 'Connecting to registration…' : teamSize === 1 ? 'Register individually' : 'Register Your Team')}</span><ArrowRight className="submit-arrow" size={23} />
              </button><p className="submit-note"><LockKeyhole size={12} />{t("Your next challenge starts with one click.")}</p></div>
                </Section></div>
              </div>

            </fieldset>
          </form>
          <footer className="panel-footer"><span>{t("Made for curious minds. By Najah AI Society.")}</span><button className="text-button" type="button" onClick={() => setShowPrivacy(true)}><ShieldCheck size={13} />{t("Privacy notice")}</button></footer>
        </>}
      </main>
    </div>
    <footer className="page-footer">NAI MINDCLASH <span>·</span> {t("Think.")} {t("Compete.")} {t("Conquer.")}</footer>
    {showPrivacy && <PrivacyDialog onClose={() => setShowPrivacy(false)} />}
  </LanguageContext.Provider>
}
