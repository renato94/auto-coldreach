import requests
from mailersend import emails
from mailjet_rest import Client as MailjetClient

from dotenv import load_dotenv
import os
load_dotenv()



class MailGun:
    def __init__(self, api_key):
        self.api_key = api_key

    def send_email(self, from_name, from_email, to_name, to_email, subject, body_text, body_html):
        result = requests.post(
            "https://api.mailgun.net/v3/teambox.space/messages",
            auth=("api", self.api_key),
            data={"from": f"{from_name} <{from_email}>",
                  "to": [f"{to_name} <{to_email}>"],
                  "subject": subject,
                  "text": body_text,
                  "html": body_html,
                  "o:tracking-opens": "yes"
                  })
        print(result.json())
        if result.status_code == 200 and result.json()['message'] == 'Queued. Thank you.':
            return True
        return False


class MailSend:
    def __init__(self, api_key):
        self.api_key = api_key
        self.mailer = emails.NewEmail(self.api_key)

    def send_email(self, from_name, from_email, to_name, to_email, subject, body_text, body_html):
        mail_body = {}
        mail_from = {
            "name": from_name,
            "email": from_email,
        }
        recipients = [
            {
                "name": to_name,
                "email": to_email,
            }
        ]
        reply_to = {
            "name": "Renato",
            "email": "teambox.contact@gmail.com",
        }

        self.mailer.set_mail_from(mail_from, mail_body)
        self.mailer.set_mail_to(recipients, mail_body)
        self.mailer.set_subject(subject, mail_body)
        self.mailer.set_html_content(body_html, mail_body)
        self.mailer.set_plaintext_content(body_text, mail_body)
        self.mailer.set_reply_to(reply_to, mail_body)

        print(self.mailer.send(mail_body), to_email)
        # print(mail_body)
        # response = requests.post(
        #     "https://api.mailersend.com/v1/email",
        #     headers={
        #         "Content-Type": "application/json",
        #         "Authorization": f"Bearer {self.api_key}"
        #     },
        #     json=mail_body

        # )
        # print(response.headers)
        return True
