import type { Errors, Person, RegistrationDraft } from './types'

export const normalizePhone = (value: string) => {
  let phone = value.replace(/[\s().-]/g, '')
  if (phone.startsWith('00')) phone = `+${phone.slice(2)}`
  if (/^05[69]\d{7}$/.test(phone)) phone = `+970${phone.slice(1)}`
  return phone
}

export function validateRegistration({ teamName, teamSize, leader, members: activeMembers, confirmations }: RegistrationDraft) {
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

export function flattenRegistrationErrors(data: unknown): Errors {
  const errors: Errors = {}
  const flatten = (value: unknown, path = '') => {
    if (Array.isArray(value) && value.every(item => typeof item === 'string')) errors[path] = value.join(' ')
    else if (value && typeof value === 'object') Object.entries(value).forEach(([key, child]) => flatten(child, path ? `${path}.${key}` : key))
    else if (typeof value === 'string') errors[path] = value
  }
  flatten(data)
  if (errors.consent) errors['confirmation.0'] = errors.consent
  if (errors.information_accurate) errors['confirmation.1'] = errors.information_accurate
  return errors
}
