import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { emptyPerson, emptyLeader } from './types'
import type { Leader, Person, TeamSize, RegistrationConfig, Receipt, Errors } from './types'
import { httpRegistrationGateway, isReceipt } from './api'
import type { RegistrationGateway } from './api'
import { validateRegistration, flattenRegistrationErrors } from './validation'

export function useRegistration(gateway: RegistrationGateway = httpRegistrationGateway) {
  const [teamName, setTeamName] = useState('')
  const [leader, setLeader] = useState<Leader>(emptyLeader)
  const [teamSize, setTeamSize] = useState<TeamSize>(4)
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
  const submitLock = useRef(false)
  const formRef = useRef<HTMLFormElement>(null)

  useEffect(() => {
    const controller = new AbortController()
    setConfigError(false)
    setConfig(null)
    const timeout = setTimeout(() => controller.abort(), 12000)
    let cancelled = false
    gateway.getConfig(controller.signal)
      .then(result => { if (!cancelled) setConfig(result) })
      .catch(() => { if (!cancelled) setConfigError(true) })
      .finally(() => clearTimeout(timeout))
    return () => { cancelled = true; clearTimeout(timeout); controller.abort() }
  }, [configAttempt, gateway])

  useEffect(() => {
    if (!retryAt) return
    const tick = () => setSecondsLeft(Math.max(0, Math.ceil((retryAt - Date.now()) / 1000)))
    tick()
    const timer = setInterval(tick, 1000)
    return () => clearInterval(timer)
  }, [retryAt])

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
  const selectTeamSize = (size: TeamSize) => {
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
    const draft = { teamName, teamSize, leader, members: activeMembers, confirmations }
    const next = validateRegistration(draft)
    setErrors(next)
    setNotice('')
    if (Object.keys(next).length) { focusFirstError(next); return }
    submitLock.current = true
    setSubmitting(true)
    const controller = new AbortController()
    const timeout = setTimeout(() => controller.abort(), 25000)
    try {
      const { response, data } = await gateway.register(draft, controller.signal)
      if (response.status === 201 && isReceipt(data, teamSize)) {
        setReceipt(data)
        setTeamName(''); setTeamSize(4); setLeader(emptyLeader()); setMembers(Array.from({ length: 3 }, emptyPerson)); setConfirmations([false, false, false]); setErrors({})
      } else if (response.status === 400 && data) {
        const serverErrors = flattenRegistrationErrors(data)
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

  return { teamName, setTeamName, leader, teamSize, activeMembers, confirmations, setConfirmations, config, configError, reconnect: () => setConfigAttempt(previous => previous + 1), errors, notice, setNotice, submitting, secondsLeft, receipt, setReceipt, formRef, clearError, updateLeader, updateMember, selectTeamSize, completion, submit }
}
