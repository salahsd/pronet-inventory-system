# -*- coding: utf-8 -*-
"""
PRONET - Email Service
خدمة إرسال التقارير عبر البريد الإلكتروني
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

from database.db_manager import db
from services.settings_service import SettingsService
from config import CURRENCY_SYMBOL
from utils.validators import format_currency

class EmailService:
    """Handles generating and sending end-of-session reports to admins."""

    @staticmethod
    def send_session_report(user_data: dict):
        """
        Gathers session data and sends an HTML report to all admins.
        This is typically called in a background thread upon logout.
        """
        try:
            session_start = user_data.get('session_start')
            user_id = user_data.get('id')
            username = user_data.get('username')
            fullname = user_data.get('full_name')
            
            if not session_start or not user_id:
                print("[EmailService] Missing session tracking data.")
                return

            session_end = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # 1. Gather Data
            invoices = db.execute_query(
                "SELECT invoice_number, invoice_type, net_amount, created_at FROM invoices WHERE user_id = ? AND created_at >= ?",
                (user_id, session_start)
            )

            treasury = db.execute_query(
                "SELECT transaction_type, amount, description, created_at FROM treasury WHERE user_id = ? AND created_at >= ?",
                (user_id, session_start)
            )

            # Check if there is anything to report
            if not invoices and not treasury:
                print(f"[EmailService] No activity for user {username} during this session. Skipping report.")
                return

            # 2. Get Admin Emails
            admins = db.execute_query("SELECT email FROM users WHERE role = 'admin' AND is_active = 1 AND email != ''")
            if not admins:
                print("[EmailService] No admin emails configured. Skipping report.")
                return
            admin_emails = [a['email'] for a in admins]

            # 3. Get SMTP Settings
            settings = SettingsService.get_all()
            sender_email = settings.get('smtp_email', '')
            sender_pwd = settings.get('smtp_password', '')
            company_name = settings.get('company_name', 'PRONET Store')

            if not sender_email or not sender_pwd:
                print("[EmailService] SMTP credentials not configured in Settings. Skipping email.")
                return

            # 4. Build HTML Report
            html = EmailService._build_html_report(fullname, username, session_start, session_end, invoices, treasury, company_name)

            # 5. Send Email
            EmailService._send_email(
                sender_email=sender_email,
                sender_password=sender_pwd,
                receivers=admin_emails,
                subject=f"[{company_name}] End of Session Report: {fullname}",
                html_body=html
            )
            print(f"[EmailService] Session report sent successfully to {len(admin_emails)} admins.")

        except Exception as e:
            print(f"[ERROR] EmailService failed to send report: {e}")

    @staticmethod
    def _build_html_report(fullname, username, start_time, end_time, invoices, treasury, company_name) -> str:
        """Construct the HTML body for the email."""
        
        # Calculate Summaries
        total_sales = sum(i['net_amount'] for i in invoices if i['invoice_type'] == 'sale')
        total_purchases = sum(i['net_amount'] for i in invoices if i['invoice_type'] == 'purchase')
        
        total_income = sum(t['amount'] for t in treasury if t['transaction_type'] == 'income')
        total_expense = sum(t['amount'] for t in treasury if t['transaction_type'] == 'expense')

        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; background-color: #f4f7f6; color: #333; }}
                .container {{ width: 80%; margin: 0 auto; background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }}
                .header {{ background-color: #1a3a5c; color: #fff; padding: 15px; border-radius: 8px 8px 0 0; text-align: center; }}
                h2, h3 {{ margin: 0 0 10px 0; }}
                table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
                th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
                th {{ background-color: #f8f9fa; }}
                .summary-box {{ background-color: #e9ecef; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
                .success {{ color: #28a745; font-weight: bold; }}
                .danger {{ color: #dc3545; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>{company_name} - Session Report</h2>
                </div>
                
                <div style="padding: 20px;">
                    <p><strong>User:</strong> {fullname} ({username})</p>
                    <p><strong>Session Start:</strong> {start_time}</p>
                    <p><strong>Session End:</strong> {end_time}</p>
                    
                    <div class="summary-box">
                        <h3>Session Summary</h3>
                        <p>Total Sales (Invoices): <span class="success">{format_currency(total_sales, CURRENCY_SYMBOL)}</span></p>
                        <p>Total Purchases (Invoices): <span class="danger">{format_currency(total_purchases, CURRENCY_SYMBOL)}</span></p>
                        <hr>
                        <p>Total Treasury Income: <span class="success">{format_currency(total_income, CURRENCY_SYMBOL)}</span></p>
                        <p>Total Treasury Expenses: <span class="danger">{format_currency(total_expense, CURRENCY_SYMBOL)}</span></p>
                    </div>

                    <h3>Invoices Created ({len(invoices)})</h3>
        """

        if invoices:
            html += """
                    <table>
                        <tr><th>Invoice #</th><th>Type</th><th>Net Amount</th><th>Time</th></tr>
            """
            for inv in invoices:
                color = "success" if inv['invoice_type'] == 'sale' else "danger"
                html += f"<tr><td>{inv['invoice_number']}</td><td class='{color}'>{inv['invoice_type'].upper()}</td><td>{format_currency(inv['net_amount'], CURRENCY_SYMBOL)}</td><td>{inv['created_at'][11:16]}</td></tr>"
            html += "</table>"
        else:
            html += "<p>No invoices created during this session.</p>"

        html += f"<h3>Treasury Transactions ({len(treasury)})</h3>"
        
        if treasury:
            html += """
                    <table>
                        <tr><th>Description</th><th>Type</th><th>Amount</th><th>Time</th></tr>
            """
            for tr in treasury:
                color = "success" if tr['transaction_type'] == 'income' else "danger"
                html += f"<tr><td>{tr['description']}</td><td class='{color}'>{tr['transaction_type'].upper()}</td><td>{format_currency(tr['amount'], CURRENCY_SYMBOL)}</td><td>{tr['created_at'][11:16]}</td></tr>"
            html += "</table>"
        else:
            html += "<p>No treasury transactions during this session.</p>"

        html += """
                </div>
            </div>
        </body>
        </html>
        """
        return html

    @staticmethod
    def _send_email(sender_email: str, sender_password: str, receivers: list, subject: str, html_body: str):
        """Send the email via SMTP (Defaults to Gmail SMTP for typical app passwords)."""
        
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = ", ".join(receivers)

        part = MIMEText(html_body, 'html')
        msg.attach(part)

        # Assuming Gmail / Google Workspace for simplicity, as it's the most common
        # Users can use an App Password generated from their Google Account
        smtp_server = "smtp.gmail.com"
        smtp_port = 587

        try:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.ehlo()
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receivers, msg.as_string())
            server.close()
        except Exception as e:
            raise Exception(f"SMTP Error: {str(e)}. Please check your App Password and Email Settings.")
