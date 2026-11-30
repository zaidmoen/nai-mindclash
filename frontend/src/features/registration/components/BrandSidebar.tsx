import { Trophy, Lightbulb, Rocket } from 'lucide-react'
import { useTranslation } from '../../../i18n'

export function BrandSidebar() {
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

