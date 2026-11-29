import { useEffect, useState } from 'react'
import { ArrowRight, CalendarDays, Check, Crown, Rocket, GraduationCap, IdCard, Info, Layers3, LoaderCircle, LockKeyhole, Mail, MessageCircle, RotateCcw, ShieldCheck, UserRound, UsersRound, CircleAlert, Languages } from 'lucide-react'
import { LanguageContext, translate } from './i18n'
import type { Language } from './i18n'
import { Field } from './features/registration/components/Field'
import { Section } from './features/registration/components/Section'
import { BrandSidebar } from './features/registration/components/BrandSidebar'
import { PrivacyDialog } from './features/registration/components/PrivacyDialog'
import { PersonField } from './features/registration/components/PersonField'
import { RegistrationReceipt } from './features/registration/components/RegistrationReceipt'
import { useRegistration } from './features/registration/useRegistration'

export default function App() {
  const [lang, setLang] = useState<Language>(() => { try { return localStorage.getItem("mindclash-language") === "ar" ? "ar" : "en" } catch { return "en" } })
  const t = (value: string) => translate(lang, value)
  useEffect(() => { document.documentElement.lang = lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr"; try { localStorage.setItem("mindclash-language", lang) } catch { /* storage unavailable */ } }, [lang])
  const { teamName, setTeamName, leader, teamSize, activeMembers, confirmations, setConfirmations, config, configError, reconnect, errors, notice, setNotice, submitting, secondsLeft, receipt, setReceipt, formRef, clearError, updateLeader, updateMember, selectTeamSize, completion, submit } = useRegistration()
  const [showPrivacy, setShowPrivacy] = useState(false)
  const [activeSection, setActiveSection] = useState(1)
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
        {receipt ? <RegistrationReceipt receipt={receipt} notice={notice} setNotice={setNotice} onReset={() => { setReceipt(null); setNotice(''); setActiveSection(1) }} /> : <>
          <header className="registration-header">
            <div className="header-copy"><h1>{t("Team Registration")}</h1><p>{t("Register your team for NAI MINDCLASH. Your next challenge starts here.")}</p></div>
            <div className="event-badge"><CalendarDays size={22} strokeWidth={1.5} aria-hidden="true" /><div><strong>NAI MINDCLASH</strong><span>{t("University Tech Competition")}</span></div></div>
          </header>
          <nav className={`progress${teamSize === 1 ? " progress--individual" : ""}`} aria-label={t("Registration sections")}>
            {['Team Information', 'Team Leader', 'Team Members', 'Final Confirmation'].map((label, index) => teamSize === 1 && index === 2 ? null : <button type="button" key={label} className={`progress-step ${index + 1 === activeSection ? 'is-current' : ''} ${completion[index] ? 'is-filled' : ''}`} aria-label={`${t(label)}${completion[index] ? ` — ${t("Filled")}` : ""}`} aria-current={index + 1 === activeSection ? 'step' : undefined} onClick={() => navigateToSection(index + 1)}><span className="progress-node">{completion[index] ? <Check size={16} /> : teamSize === 1 && index === 3 ? 3 : index + 1}</span><span className="progress-name">{t(teamSize === 1 && index === 0 ? "Registration type" : teamSize === 1 && index === 1 ? "Your Information" : label)}</span></button>)}
          </nav>

          {(configError || closed || notice) && <div className="notice" role="alert"><CircleAlert size={19} /><div>{configError ? <><p>{t("We couldn’t connect to registration. Check your connection and try again.")}</p><button type="button" className="text-button" onClick={reconnect}><RotateCcw size={14} />{t("Reconnect")}</button></> : <p>{t(closed ? 'Registration is currently closed. Please follow Najah AI Society for updates.' : notice)}</p>}</div></div>}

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
                    <PersonField prefix={'leader'} person={leader} field="full_name" label="Full Name" icon={UserRound} placeholder="Enter your full name" onChange={value => updateLeader('full_name', value)} errors={errors} />
                    <PersonField prefix={'leader'} person={leader} field="student_id" label="Student ID" icon={IdCard} placeholder="e.g. 12428015" onChange={value => updateLeader('student_id', value)} errors={errors} />
                    <PersonField prefix={'leader'} person={leader} field="major" label="Major (Specialization)" icon={GraduationCap} placeholder="Select your major" onChange={value => updateLeader('major', value)} errors={errors} />
                    <PersonField prefix={'leader'} person={leader} field="academic_year" label="Academic Year" icon={CalendarDays} placeholder="Select your academic year" onChange={value => updateLeader('academic_year', value)} errors={errors} />
                    <PersonField prefix={'leader'} person={leader} field="whatsapp" label="WhatsApp Number" icon={MessageCircle} placeholder="e.g. +970 59 123 4567" onChange={value => updateLeader('whatsapp', value)} errors={errors} />
                    <PersonField prefix={'leader'} person={leader} field="email" label="Email Address" icon={Mail} placeholder="e.g. name@najah.edu" onChange={value => updateLeader('email', value)} errors={errors} />
                  </div>
                </Section></div>

                {teamSize !== 1 && <div onFocusCapture={() => setActiveSection(3)}><Section number={3} title="Team Members" description={`${teamSize - 1} teammates + 1 team leader = ${teamSize} registered members.`} icon={UsersRound} active={activeSection === 3} complete={completion[2]} className="members-section">
                  <div className="members-list" id="team-members-list">{activeMembers.map((member, index) => <div className="member-row" key={index} role="group" aria-label={t(`Member ${index + 2}`)}>
                    <div className="member-badge"><UserRound size={21} strokeWidth={1.5} /><span>{t(`Member ${index + 2}`)}</span></div>
                    <div className="member-fields">
                      <PersonField prefix={`members.${index}`} person={member} field="full_name" label="Full Name" icon={UserRound} placeholder="Full name" onChange={value => updateMember(index, 'full_name', value)} errors={errors} />
                      <PersonField prefix={`members.${index}`} person={member} field="student_id" label="Student ID" icon={IdCard} placeholder="e.g. 12428015" onChange={value => updateMember(index, 'student_id', value)} errors={errors} />
                      <PersonField prefix={`members.${index}`} person={member} field="major" label="Major" icon={GraduationCap} placeholder="Select major" onChange={value => updateMember(index, 'major', value)} errors={errors} />
                      <PersonField prefix={`members.${index}`} person={member} field="whatsapp" label="WhatsApp" icon={MessageCircle} placeholder="+970 59 123 4567" onChange={value => updateMember(index, 'whatsapp', value)} errors={errors} />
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
