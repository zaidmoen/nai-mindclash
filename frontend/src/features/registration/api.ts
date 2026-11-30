import type { RegistrationConfig, RegistrationDraft, Receipt } from './types'
import { normalizePhone } from './validation'
const apiBase = (import.meta.env.VITE_API_BASE_URL || '/api/v1').replace(/\/$/, '')

export interface RegistrationGateway {
  getConfig(signal: AbortSignal): Promise<RegistrationConfig>
  register(draft: RegistrationDraft, signal: AbortSignal): Promise<{ response: Response; data: unknown }>
}

export function registrationPayload({ teamName, teamSize, leader, members, confirmations }: RegistrationDraft) {
  return {
    team_name: teamSize === 1 ? '' : teamName.trim(),
    team_size: teamSize,
    leader: { ...leader, full_name: leader.full_name.trim(), student_id: leader.student_id.trim(), email: leader.email.trim(), academic_year: Number(leader.academic_year), whatsapp: normalizePhone(leader.whatsapp) },
    members: members.map(member => ({ ...member, full_name: member.full_name.trim(), student_id: member.student_id.trim(), whatsapp: normalizePhone(member.whatsapp) })),
    consent: confirmations[0] && confirmations[2], information_accurate: confirmations[1],
  }
}

export function isReceipt(value: unknown, teamSize: number): value is Receipt {
  if (!value || typeof value !== 'object') return false
  const data = value as Partial<Receipt>
  return typeof data.registration_code === 'string' && typeof data.team_name === 'string' && data.team_size === teamSize
}

export const httpRegistrationGateway: RegistrationGateway = {
  async getConfig(signal) {
    const response = await fetch(`${apiBase}/registration/config/`, { signal, cache: 'no-store' })
    if (!response.ok) throw new Error('config')
    const result: RegistrationConfig = await response.json()
    if (typeof result.registration_open !== 'boolean' || result.min_team_size !== 3 || result.max_team_size !== 4) throw new Error('config')
    return result
  },
  async register(draft, signal) {
    const response = await fetch(`${apiBase}/registrations/`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, signal,
      body: JSON.stringify(registrationPayload(draft)),
    })
    return { response, data: await response.json().catch(() => null) }
  },
}
