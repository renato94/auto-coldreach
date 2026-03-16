import re
import streamlit as st
from db import get_db_cursor
from email_providers import MailGun,  MailSend
from generate_message import generate_message
import json
from products.teambox.config import coupons
import os
import time


def save_sent_email(company_id, provider, product, to_email, email_text, sent_at, subject, sender_email):
    # Get the database cursor and connection
    cursor, conn = get_db_cursor()

    try:
        # Execute the SQL query
        cursor.execute(
            """
            INSERT INTO emails 
                (company_id, provider, product, to_email, email_text, sent_at, subject, sender_email)
            VALUES 
                (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (company_id, provider, product, to_email,
             email_text, sent_at, subject, sender_email)
        )

        # Commit the transaction
        conn.commit()

    except Exception as e:
        # Rollback in case of an error
        conn.rollback()
        print(f"Error saving sent email: {e}")

    finally:
        # Close the connection
        conn.close()


def row_to_dict(row):
    return {
        "id": row[0],
        "name": row[1].replace("The", "").strip(),
        "contact_email": row[5].replace("{", "").replace("}", "").split(",")[0],
        "website": row[6],
        "description": row[2],
        "categories": row[4],
        "employee_range": row[3]
    }


@st.cache_data
def get_companies(sent_emails: int):
    cursor, conn = get_db_cursor()
    cursor.execute(f"""
    SELECT c.id, c.name, c.description, c.employee_range, c.categories, c.contact_email, c.website
    FROM companies  AS c
    LEFT JOIN emails AS e ON c.id = e.company_id 
    WHERE c.contact_email IS NOT NULL
    AND c.employee_range in ( '11-50' )
    AND c.email_verified is True
    AND c.categories IS NOT NULL
    AND e.sent_at IS NULL
    ORDER BY RANDOM()
    LIMIT {200-sent_emails}
    """)
    companies = cursor.fetchall()
    conn.close()
    return [row_to_dict(row) for row in companies]


def get_all_sent_email_today(product):
    cursor, conn = get_db_cursor()
    cursor.execute(
        f"""
        SELECT COUNT(*)
        FROM emails 
        WHERE product = '{product}'
        AND sent_at > now() - interval '1 day'
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows[0][0]


def get_all_sent_email_today_by_prodiver(product, provider):
    cursor, conn = get_db_cursor()
    cursor.execute(
        f"""
        SELECT COUNT(*)
        FROM emails 
        WHERE product = '{product}'
        AND provider = '{provider}'
        AND sent_at > now() - interval '1 day'
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows[0][0]

# Load the HTML template


def load_html_template(filename, message, coupon, target_company_name):

    with open(filename, 'r', encoding='utf-8') as file:
        html_content = file.read()

    result = re.split(r'([.!?])',  message["message"])

    sentences = [
        result[i] + result[i + 1]
        for i in range(0, len(result) - 1, 2)
    ]
    # Remove empty strings from the result
    # if the sentence starts with Teambbox, add a <br/> before it
    result = [f"<br/>{sentence}" if sentence.startswith(
        "Teambox") else sentence for sentence in sentences]
    result = '<br/>'.join(sentences)

    html_content = html_content.replace("[message]", result)
    html_content = html_content.replace("[greeting]", message["greeting"])
    html_content = html_content.replace("Teambox", "<strong>Teambox</strong>")
    html_content = html_content.replace("[coupon]", coupon)
    html_content = html_content.replace(
        target_company_name, "<strong>" + target_company_name + "</strong>")
    return html_content


def send_test_email():
    email_test = "rmendesp94@gmail.com"
    result = email_provider.send_email(
        from_name="Renato",
        from_email=SENDER_EMAIL,
        to_name=selected_company['name'],
        to_email=email_test,
        subject="Renato from Teambox",
        body_text=message["message"],
        body_html=load_html_template(
            "products/teambox/templates/coldreach.html", message, coupon, selected_company['name'])
    )
    save_sent_email(
        selected_company['id'],
        email_provider_name,
        product,
        email_test,
        message["message"],
        sent_at="now()",
        subject="Renato from Teambox",
        sender_email=SENDER_EMAIL)

# # Load company data
# companies = get_companies()


def send_bulk_emails(email_provider, companies, product):
    progress_bar = st.progress(0)
    total_companies = len(companies)
    for i, company in enumerate(companies):
        try:
            message = generate_message(company)
            message = json.loads(message)

        except Exception as e:
            st.error(f"Error generating message for {company['name']}: {e}")
            continue
        coupon = coupons[company['employee_range']]

        # Generate and send the email
        email_text = message["message"]
        subject = f"Message from Teambox to {company['name']}"
        to_email = company['contact_email']
        result = email_provider.send_email(
            from_name="Renato",
            from_email=SENDER_EMAIL,
            to_name=company['name'],
            to_email=to_email,
            subject=subject,
            body_text=email_text,
            body_html=load_html_template(
                "products/teambox/templates/coldreach.html", message, coupon, company['name'])
        )

        if not result:
            st.error(f"Error sending email to {company['name']}")
            st.error("Stopping the process")
            break
        save_sent_email(
            company['id'], email_provider_name, product, to_email, email_text, sent_at="now()", subject=subject, sender_email=SENDER_EMAIL
        )

        # Update progress bar
        progress_bar.progress((i + 1) / total_companies)

    st.success("Emails have been sent successfully!")


# Title
st.title("Email Previewer")

product = st.selectbox(
    "Select a Product",
    options=os.listdir("products")

)
st.write(f"Sent emails today: {get_all_sent_email_today(product)}")
if product:
    # progress_text = "Operation in progress. Please wait."
    # my_bar = st.progress(0, text=progress_text)

    # for percent_complete in range(100):
    #     time.sleep(0.01)
    #     my_bar.progress(percent_complete + 1, text=progress_text)
    # time.sleep(1)
    # my_bar.empty()

    # get sent emails today and display

    email_provider_name = st.selectbox(
        "Select an Email Provider",
        options=["Mailgun", "MailerSend"]
    )
    if email_provider_name == "Mailgun":
        from products.teambox.config import MAIL_GUN_API_KEY, SENDER_EMAIL
        email_provider = MailGun(
            api_key=MAIL_GUN_API_KEY
        )
    elif email_provider_name == "MailerSend":
        from products.teambox.config import MAILERSEND_API_KEY, SENDER_EMAIL
        email_provider = MailSend(
            api_key=MAILERSEND_API_KEY
        )

    if email_provider_name:
        sent_email_by_prodiver = get_all_sent_email_today_by_prodiver(
            product, email_provider_name)
        st.write(
            f"Sent emails today with {email_provider_name}: {sent_email_by_prodiver}")
        companies = get_companies(sent_email_by_prodiver)
        # Select company by name, but keep track of ID
        comps_w_index = [ {'index':index , **company}
                         for index, company in enumerate(companies)]
        st.dataframe(comps_w_index)

        send_bulk_button = st.button("Send Emails to All Companies")
        if send_bulk_button:
            send_bulk_emails(email_provider, companies, product)
        selected_company_id = st.selectbox(
            "Select a Company",
            options=companies,
            format_func=lambda company: company['name'],
            key="company_select"  # Ensure Streamlit state is managed correctly
        )

        preview_button = st.button("Preview Email")
        if preview_button:
            # Find the full company data
            selected_company = next(
                (company for company in companies if company['id']
                 == selected_company_id['id']), None
            )
            subject = ""
            if selected_company:
                coupon = coupons[selected_company['employee_range']]
                st.write(f"Previewing email for {selected_company['name']}")
                st.write(
                    f"Employee Range: {selected_company['employee_range']}")
                st.write(f"Description: {selected_company['description']}")
                st.write(
                    f"Categories: {', '.join(selected_company['categories'])}")
                # Generate and load message
                message = generate_message(selected_company)
                message = json.loads(message)
                st.html(load_html_template(
                    "products/teambox/templates/coldreach.html",
                    message,
                    coupon,
                    selected_company['name'])
                )

                test_send = st.button(
                    "send test email", on_click=send_test_email)
