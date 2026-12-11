
import os
import smtplib
import threading
import html

from datetime import timezone
from zoneinfo import ZoneInfo
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")

LOCAL_TZ = ZoneInfo("Asia/Kolkata")

BRAND_NAME = "HealthSync"
BRAND_TAGLINE = "Digital Healthcare Management Platform"


# ============================================================
# COMMON EMAIL TEMPLATE
# ============================================================

def _email_template(title, message, content=""):
    safe_title = html.escape(title)
    safe_message = html.escape(message)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin:0; padding:0; background:#f3f6fa;
                 font-family:Arial,Helvetica,sans-serif;">

        <table width="100%" cellpadding="0" cellspacing="0"
               style="background:#f3f6fa; padding:30px 10px;">
            <tr>
                <td align="center">

                    <table width="600" cellpadding="0" cellspacing="0"
                           style="max-width:600px; width:100%;
                                  background:#ffffff; border-radius:12px;
                                  overflow:hidden;">

                        <tr>
                            <td style="background:#087f8c; padding:28px;
                                       text-align:center; color:#ffffff;">
                                <h1 style="margin:0; font-size:28px;">
                                    HealthSync
                                </h1>
                                <p style="margin:8px 0 0; font-size:13px;">
                                    {BRAND_TAGLINE}
                                </p>
                            </td>
                        </tr>

                        <tr>
                            <td style="padding:30px; color:#263445;">

                                <h2 style="margin-top:0; color:#087f8c;">
                                    {safe_title}
                                </h2>

                                <p style="font-size:15px; line-height:1.7;">
                                    {safe_message}
                                </p>

                                {content}

                                <p style="margin-top:30px; font-size:14px;">
                                    Thank you for choosing HealthSync.
                                </p>

                                <p style="font-size:14px; color:#526174;">
                                    Regards,<br>
                                    <strong>HealthSync Team</strong>
                                </p>

                            </td>
                        </tr>

                        <tr>
                            <td style="background:#f8fafc; padding:18px;
                                       text-align:center; color:#8492a6;
                                       font-size:12px;">
                                © HealthSync | {BRAND_TAGLINE}
                                <br><br>
                                This is an automated notification.
                                Please do not reply to this email.
                            </td>
                        </tr>

                    </table>

                </td>
            </tr>
        </table>

    </body>
    </html>
    """


# ============================================================
# EMAIL SENDING FUNCTION
# ============================================================

def send_email(recipient, subject, body, html_body=None):
    try:
        if not EMAIL_USER or not EMAIL_PASS:
            raise ValueError("EMAIL_USER or EMAIL_PASS is not configured.")

        msg = MIMEMultipart("alternative")
        msg["From"] = EMAIL_USER
        msg["To"] = recipient
        msg["Subject"] = subject

        msg.attach(MIMEText(body, "plain", "utf-8"))

        if html_body:
            msg.attach(MIMEText(html_body, "html", "utf-8"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)

        print(f"[Email Sent] To: {recipient} | Subject: {subject}")

    except Exception as e:
        print(f"[Email Error] {str(e)}")


# ============================================================
# PASSWORD RESET EMAIL
# ============================================================

def send_password_reset_email(recipient_email, reset_link):

    subject = "HealthSync - Password Reset Request"

    body = f"""
Hello,

We received a request to reset your HealthSync account password.

Use the following link to reset your password:

{reset_link}

If you did not request this, please ignore this email.

Regards,
HealthSync Team
"""

    safe_link = html.escape(reset_link, quote=True)

    content = f"""
        <div style="margin:25px 0; text-align:center;">
            <a href="{safe_link}"
               style="display:inline-block; padding:14px 28px;
                      background:#087f8c; color:#ffffff;
                      text-decoration:none; border-radius:6px;
                      font-weight:bold;">
                Reset Password
            </a>
        </div>

        <p style="font-size:13px; color:#64748b;">
            If the button does not work, copy and paste this link
            into your browser:
        </p>
        <p style="font-size:12px; word-break:break-all;">
            {safe_link}
        </p>
        <p style="font-size:13px; color:#64748b;">
            If you did not request a password reset, please ignore
            this email.
        </p>
    """

    html_body = _email_template(
        "Password Reset Request",
        "We received a request to reset your HealthSync account password.",
        content
    )

    send_email(recipient_email, subject, body, html_body)


# ============================================================
# APPOINTMENT TIME FORMATTING
# ============================================================

def _format_time(dt):

    if dt is None:
        return "N/A"

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    local = dt.astimezone(LOCAL_TZ)

    return local.strftime("%A, %d %B %Y at %I:%M %p IST")


# ============================================================
# APPOINTMENT INFORMATION
# ============================================================

def build_appointment_info(appt):

    from app.models import User

    patient = User.query.get(appt.patient_id)
    doctor = User.query.get(appt.doctor_id)

    return {
        "id": appt.id,
        "patient_name": patient.name if patient else "Patient",
        "patient_email": patient.email if patient else None,
        "doctor_name": doctor.name if doctor else "Doctor",
        "doctor_email": doctor.email if doctor else None,
        "time": _format_time(appt.appointment_time),
        "reason": appt.reason or "-",
        "status": appt.status,
    }


# ============================================================
# APPOINTMENT DETAILS HTML
# ============================================================

def _details(info):

    return (
        f"Appointment ID : {info['id']}\n"
        f"Patient        : {info['patient_name']}\n"
        f"Doctor         : Dr. {info['doctor_name']}\n"
        f"Date & time    : {info['time']}\n"
        f"Reason         : {info['reason']}\n"
        f"Status         : {info['status']}\n"
    )


def _appointment_details_html(info):

    fields = [
        ("Appointment ID", info["id"]),
        ("Patient", info["patient_name"]),
        ("Doctor", f"Dr. {info['doctor_name']}"),
        ("Date & Time", info["time"]),
        ("Reason", info["reason"]),
        ("Status", info["status"]),
    ]

    rows = ""

    for label, value in fields:
        rows += f"""
            <tr>
                <td style="padding:12px; border-bottom:1px solid #e5e7eb;
                           color:#64748b; font-weight:bold;">
                    {html.escape(str(label))}
                </td>
                <td style="padding:12px; border-bottom:1px solid #e5e7eb;
                           color:#263445;">
                    {html.escape(str(value))}
                </td>
            </tr>
        """

    return f"""
        <div style="margin-top:22px; border:1px solid #e5e7eb;
                    border-radius:8px; overflow:hidden;">
            <table width="100%" cellpadding="0" cellspacing="0"
                   style="border-collapse:collapse; font-size:14px;">
                {rows}
            </table>
        </div>
    """


# ============================================================
# ASYNCHRONOUS EMAIL
# ============================================================

def send_email_async(recipient, subject, body, html_body=None):

    if not recipient:
        return

    threading.Thread(
        target=send_email,
        args=(recipient, subject, body, html_body),
        daemon=True
    ).start()


# ============================================================
# APPOINTMENT NOTIFICATIONS
# ============================================================

def notify_appointment(event, info):

    try:
        patient_to = info["patient_email"]
        doctor_to = info["doctor_email"]

        details_text = _details(info)
        details_html = _appointment_details_html(info)

        notifications = []

        if event == "booked":

            notifications = [
                (
                    patient_to,
                    "Appointment Confirmed",
                    f"Hello {info['patient_name']},\n\n"
                    "Your appointment has been successfully booked.",
                    "Appointment Confirmed",
                    "Your appointment has been successfully booked."
                ),
                (
                    doctor_to,
                    "New Appointment Booked",
                    f"Hello Dr. {info['doctor_name']},\n\n"
                    "A patient has booked an appointment with you.",
                    "New Appointment",
                    "A patient has booked an appointment with you."
                )
            ]

        elif event == "status_changed":

            notifications = [
                (
                    patient_to,
                    f"Appointment {info['status'].lower()}",
                    f"Hello {info['patient_name']},\n\n"
                    f"Your appointment status is now: {info['status']}.",
                    "Appointment Status Updated",
                    f"Your appointment status is now: {info['status']}."
                )
            ]

        elif event == "cancelled_by_patient":

            notifications = [
                (
                    patient_to,
                    "Appointment Cancelled",
                    f"Hello {info['patient_name']},\n\n"
                    "Your appointment has been cancelled.",
                    "Appointment Cancelled",
                    "Your appointment has been cancelled."
                ),
                (
                    doctor_to,
                    "Appointment Cancelled",
                    f"Hello Dr. {info['doctor_name']},\n\n"
                    f"{info['patient_name']} has cancelled this appointment.",
                    "Appointment Cancelled",
                    f"{info['patient_name']} has cancelled this appointment."
                )
            ]

        elif event == "updated_by_admin":

            notifications = [
                (
                    patient_to,
                    "Appointment Updated",
                    f"Hello {info['patient_name']},\n\n"
                    "An administrator has updated your appointment.",
                    "Appointment Updated",
                    "An administrator has updated your appointment."
                ),
                (
                    doctor_to,
                    "Appointment Updated",
                    f"Hello Dr. {info['doctor_name']},\n\n"
                    "An administrator has updated this appointment.",
                    "Appointment Updated",
                    "An administrator has updated this appointment."
                )
            ]

        elif event == "deleted_by_admin":

            notifications = [
                (
                    patient_to,
                    "Appointment Removed",
                    f"Hello {info['patient_name']},\n\n"
                    "An administrator has removed your appointment.",
                    "Appointment Removed",
                    "An administrator has removed your appointment."
                ),
                (
                    doctor_to,
                    "Appointment Removed",
                    f"Hello Dr. {info['doctor_name']},\n\n"
                    "An administrator has removed this appointment.",
                    "Appointment Removed",
                    "An administrator has removed this appointment."
                )
            ]

        else:
            print(f"[Notify Warning] Unknown event: {event}")
            return

        for recipient, subject, text_message, title, message in notifications:

            if not recipient:
                continue

            body = (
                f"{text_message}\n\n"
                f"{details_text}\n"
                "Thank you,\n"
                "HealthSync Team\n"
            )

            html_body = _email_template(
                title,
                message,
                details_html
            )

            send_email_async(
                recipient,
                f"HealthSync - {subject}",
                body,
                html_body
            )

    except Exception as e:
        print(f"[Notify Error] {str(e)}")
