import { useEffect, useRef } from 'react'
import { ShieldCheck, X } from 'lucide-react'
import { useTranslation } from '../../../i18n'

export function PrivacyDialog({ onClose }: { onClose: () => void }) {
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

