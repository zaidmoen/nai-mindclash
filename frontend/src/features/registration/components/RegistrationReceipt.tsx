import { useEffect, useRef, useState } from 'react'
import { Check, CheckCheck, Copy, MessageCircle, RotateCcw } from 'lucide-react'
import { useTranslation } from '../../../i18n'
import type { Receipt } from '../types'

export function RegistrationReceipt({ receipt, notice, setNotice, onReset }: { receipt: Receipt; notice: string; setNotice: (value: string) => void; onReset: () => void }) {
  const t = useTranslation()
  const [copied, setCopied] = useState(false)
  const receiptRef = useRef<HTMLDivElement>(null)
  const copyTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  useEffect(() => { receiptRef.current?.focus() }, [])
  useEffect(() => () => { if (copyTimer.current) clearTimeout(copyTimer.current) }, [])
  return <div className="success-state" ref={receiptRef} tabIndex={-1}>
          <div className="success-icon"><CheckCheck size={44} strokeWidth={1.6} /></div>
          <p className="success-status">{t("REGISTRATION RECEIVED")}</p><h1>{t("You’re in the queue,")}<br /><span>{receipt.team_name}.</span></h1>
          <p className="success-description">{t(receipt.team_size === 1 ? 'Your individual registration is received. NAI organizers will contact you to help find your team.' : receipt.team_size === 3 ? 'Your provisional registration is received. The organizers will help find your fourth teammate before the competition.' : 'Four minds. One exciting challenge ahead. Your registration is now pending review by the NAI MINDCLASH organizers.')}</p>
          <div className="receipt"><span>{t("Your registration reference")}</span><code>{receipt.registration_code}</code>
            <button type="button" className="secondary-button" onClick={async () => { try { await navigator.clipboard.writeText(receipt.registration_code); setCopied(true); copyTimer.current = setTimeout(() => setCopied(false), 2500) } catch { setNotice('Copy is unavailable. Please select and copy your reference above.') } }}>{copied ? <Check size={16} /> : <Copy size={16} />}{t(copied ? 'Copied' : 'Copy reference')}</button>
          </div>
          <p className="success-next"><MessageCircle size={20} />{t("Keep an eye on WhatsApp and your email for updates from the organizers.")}</p>
          <p className="receipt-note">{t("Save your reference. This receipt confirms submission; it does not confirm acceptance.")}</p>
          {notice && <p role="status">{t(notice)}</p>}
          <button className="text-button" type="button" onClick={onReset}><RotateCcw size={15} />{t("Register another team")}</button>
        </div>
}
