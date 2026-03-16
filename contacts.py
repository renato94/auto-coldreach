import gspread
# from driver import create_driver, scroll_to_bottom
from oauth2client.service_account import ServiceAccountCredentials
import time
from langchain_community.document_loaders import RecursiveUrlLoader
from pprint import pprint
from bs4 import BeautifulSoup
import requests
import re
from urllib.parse import urlparse
from fake_useragent import UserAgent
from dotenv import load_dotenv
import os
import json
from db import get_db_cursor
from tqdm import tqdm
load_dotenv()

ua = UserAgent()

PAGE_INSIGHTS_APIKEY = os.getenv("PAGE_INSIGHTS_APIKEY")


def extract_emails(text):
    # Regex pattern to match typical emails
    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    potential_emails = re.findall(email_pattern, text)

    # Filter out emails containing unwanted patterns, like image dimensions and file extensions
    valid_emails = [
        email for email in potential_emails
        if not re.search(r"@\d+x-\d+x\d+\.(jpg|jpeg|png|gif|svg)$", email, re.IGNORECASE)
    ]
    valid_emails = [e for e in valid_emails if not e.endswith(".png") and not e.endswith(
        ".jpg") and not e.endswith(".jpeg") and not e.endswith(".gif") and not e.endswith(".svg")
        and not e.endswith(".pdf") and not e.endswith(".doc") and not e.endswith(".docx") and not e.endswith(".xls")
        and not e.endswith(".xlsx") and not e.endswith(".ppt") and not e.endswith(".pptx") and not e.endswith(".zip")
        and not e.endswith(".rar") and not e.endswith(".7z") and not e.endswith(".tar") and not e.endswith(".gz")
        and not e.endswith(".js") and not e.endswith(".css") and not e.endswith(".html") and not e.endswith(".php")
        and not e.endswith(".asp") and not e.endswith(".aspx") and not e.endswith(".jsp") and not e.endswith(".json")
        and not e.endswith(".xml") and not e.endswith(".txt") and not e.endswith(".log") and not e.endswith(".csv")
        # ignore .wixpress.com or example.com
        and not e.endswith(".wixpress.com") and not e.endswith("example.com") and not e.endswith("example.org")
        and not e.endswith("company.com") and not e.endswith("sentry.io") and not e.endswith("monsite.fr")
    ]
    return list(set(valid_emails))


session = requests.Session()



def fetch_links(url):

    headers = {
        "User-Agent": ua.chrome,
    }

    # Make the request with custom headers
    response = session.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    return [a['href'] for a in soup.find_all('a', href=True)]



def identify_contact_page(links):
    keywords = [
        "contact", "support", "about", "help", "company",
        "customer", "service", "team", "connect", "reach", "about-us", "contact-us",
        "find-us", "location", "get-in-touch", "feedback",
        "careers", "faq", "find", "call", "info", "office"
    ]
    return [link for link in links if any(keyword in link.lower() for keyword in keywords)]

def extract_contact_details(contact_url):
    headers = {
        "User-Agent": ua.chrome,
    }
    # Make the request with custom headers
    response = session.get(contact_url, headers=headers)
    if response.status_code != 200:
        return [], []
    page_text = response.text

    emails = extract_emails(page_text)
    social_links = [a['href'] for a in BeautifulSoup(page_text, "html.parser").find_all('a', href=True)
                    if any(platform in a['href'] for platform in ["linkedin", "twitter", "facebook", "instagram"])]

    clean_social_links = []
    for sc in social_links:
        if sc.startswith("https://www.linkedin") or sc.startswith("http://www.twitter") \
                or sc.startswith("http://www.facebook") or sc.startswith("http://www.instagram")\
                or sc.startswith("https://www.x.com"):
            clean_social_links.append(sc)
    return emails, clean_social_links


def get_opengraph_image(url):
    try:
        headers = {
            "User-Agent": ua.chrome,
        }
        response = session.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        og_image = soup.find("meta", property="og:image")
        if og_image:
            print(og_image)
            return og_image["content"]
    except Exception as e:
        print(f"Error getting opengraph image for {url}: {e}")

    return None


def get_page_insights(website):
    page_insights_request = f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={website}&key={PAGE_INSIGHTS_APIKEY}"
    response = session.get(page_insights_request)
    return response.json()

def get_websites():
    cursor, conn = get_db_cursor()
    cursor.execute(
        """
        SELECT id, website FROM companies 
        WHERE website IS NOT NULL 
        AND website != ''
        AND linkedin_logo IS NOT NULL
        AND contact_email IS NULL
        """
    )
    rows = cursor.fetchall()
    conn.close()
    return rows

def main():
   
    
    websites = get_websites()
    for row_index, website in tqdm(websites):
        if website.startswith("/search/results/"):
            continue
        if website.startswith("http://"):
            website = website.replace("http://", "https://")
        if not website.startswith("http"):
            website = "https://" + website
        if website.startswith("www."):
            website = "https://" + website
        websiteurl = urlparse(website)
        website = websiteurl.scheme + "://" + websiteurl.hostname
        # print(f"Getting contacts for {website}")
        # Combine into a LangChain chain (simplified)
        # og_image = get_opengraph_image(website)
        # insights = get_page_insights(website)
        # with open(f"finsights-{websiteurl.hostname}.json", "w") as f:
        #     json.dump(insights, f)
        try:
            links = fetch_links(website)
            contact_links = identify_contact_page(links)
            clean_contact_links = []
            for contact_link in contact_links:
                if contact_link.startswith("mailto:"):
                    continue
                if not website in contact_link and contact_link.startswith("/"):
                    contact_link = website + contact_link
                if contact_link.startswith("#"):
                    contact_link = website + contact_link
                if contact_link.startswith("."):
                    contact_link = website + contact_link[1:]
                if "linkedin" in contact_link or "twitter" in contact_link or "facebook" in contact_link or "instagram" in contact_link:
                    continue
                clean_contact_links.append(contact_link)
            contact_links = list(set(clean_contact_links))
            contact_links.append(website)
            contact_details = {"emails": [], "social_links": []}

            for contact_link in contact_links:
                emails, social_links = extract_contact_details(contact_link)
                contact_details["emails"] = list(
                    set(contact_details["emails"] + emails))
                contact_details["social_links"] = list(
                    set(contact_details["social_links"] + social_links))
            # print(f"Contacts for {website}:")
            # pprint(contact_details)
        except Exception as e:
            continue
       
        if not contact_details["emails"]:
            continue
        emails_str = ', '.join([f"'{email}'" for email in contact_details["emails"]])

        cursor, conn = get_db_cursor()
        query = f"""
            UPDATE companies 
            SET contact_email = ARRAY[{emails_str}] 
            WHERE id = {row_index}
            """
        cursor.execute(
            query
        )
        conn.commit()
        conn.close()


main()
