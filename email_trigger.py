import imapclient
import pyzmail
import os


def check_email():
    host = os.getenv("EMAIL_IMAP", "NO HOST")
    user = os.getenv("EMAIL_USER", "NO USERNAME")
    password = os.getenv("EMAIL_PASS", "NO PASSWORD")

    imap = imapclient.IMAPClient(host, ssl=True)
    imap.login(user, password)
    imap.select_folder("INBOX")

    ids = imap.search(["UNSEEN"])  # type: ignore
    if not ids:
        return None

    msg_id = ids[0]
    raw = imap.fetch([msg_id], ["BODY[]"])[msg_id][b"BODY[]"]
    msg = pyzmail.PyzMessage.factory(raw)

    subject = msg.get_subject()
    body = msg.text_part.get_payload().decode(errors="ignore")  # type: ignore
    sender = msg.get_addresses("from"[0][1])

    imap.logout()

    return {"subject": subject, "body": body, "from": sender}
