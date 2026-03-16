import os

coupon = "READCLIP20"

MAILGUN_API_KEY = os.getenv("READCLIP_MAILGUN_API_KEY")
SENDER_EMAIL = os.getenv("READCLIP_SENDER_EMAIL", "marketing@readclip.ai")