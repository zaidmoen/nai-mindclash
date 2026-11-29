export type Person = { full_name: string; student_id: string; major: string; whatsapp: string }
export type Leader = Person & { academic_year: string; email: string }
export type RegistrationConfig = { registration_open: boolean; min_team_size: number; max_team_size: number; individual_registration?: boolean }
export type Receipt = { registration_code: string; team_name: string; team_size: number; status: string; missing_members?: number }
export type Errors = Record<string, string>

export const emptyPerson = (): Person => ({ full_name: '', student_id: '', major: '', whatsapp: '' })
export const emptyLeader = (): Leader => ({ ...emptyPerson(), academic_year: '', email: '' })
export const majors = ['Artificial Intelligence', 'Computer Science', 'Computer Engineering', 'Data Science', 'Information Technology', 'Management Information Systems', 'Cybersecurity', 'Electrical Engineering', 'Mathematics', 'Other']
export type TeamSize = 1 | 3 | 4
export type RegistrationDraft = { teamName: string; teamSize: TeamSize; leader: Leader; members: Person[]; confirmations: boolean[] }
