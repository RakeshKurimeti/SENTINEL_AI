
import smtplib
import ssl

from monitoring.config import SMTP_SERVER, SMTP_PORT

print("Testing Gmail SMTP connection...")

try:
    with smtplib.SMTP(
        SMTP_SERVER,
        SMTP_PORT,
        timeout=30
    ) as server:

        print("\n1. TCP connection established")

        response = server.ehlo()
        print("2. EHLO response:", response[0])

        context = ssl.create_default_context()

        response = server.starttls(context=context)
        print("3. TLS handshake successful:", response[0])

        response = server.ehlo()
        print("4. Secure EHLO response:", response[0])

        print("\nSUCCESS: SMTP and TLS connection are working.")

except Exception as error:
    print("\nSMTP CONNECTION FAILED")
    print("Error type:", type(error).__name__)
    print("Error details:", error)
