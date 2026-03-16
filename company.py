from multiprocessing import Pool
import re
from bs4 import BeautifulSoup
import gspread
from tqdm import tqdm
from driver import scroll_to_bottom, create_driver, create_chrome_driver
from selenium.webdriver.common.by import By
from oauth2client.service_account import ServiceAccountCredentials
from pprint import pprint

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import numpy as np
import signal
from contextlib import contextmanager
import time
from supabase import create_client, Client
from dotenv import load_dotenv
import os
import numpy as np
import pandas as pd
from pprint import pprint
from tqdm import tqdm
load_dotenv()


def extract_number(text):
    # Use regex to find the number with or without commas
    match = re.search(r'\b\d{1,3}(?:,\d{3})*|\b\d+\b', text)
    if match:
        # Remove any commas and convert to integer
        return int(match.group().replace(',', ''))
    else:
        return None  # Return None if no number is found


def get_company(driver, linkedin_company_url):
    try:
        driver.get(linkedin_company_url)
        # time.sleep(2)  # wait for the page to load

        WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CLASS_NAME, "org-about-module__margin-bottom")))
    except Exception as e:
        print(f"Error getting company details: {e}")
        raise Exception("Error getting company details")
    finally:
        company_details = {
            "overview": "",
            "website": "",
            "employees_range": "",
            "members": "",
            "headquarters": "",
            "industry": "",
            "specialties": "",
        }

        page_source = BeautifulSoup(driver.page_source, "html.parser")
        org_details = page_source.find(
            "section", class_="org-about-module__margin-bottom")

        # Extract Overview
        overview = org_details.find("p", class_="break-words")
        if overview:
            overview = overview.text.strip()
            overview = overview.split("\n")
            overview = " ".join([line.strip() for line in overview])
            company_details["overview"] = overview

        # Extract Website
        website = org_details.find("a", class_="link-without-visited-state")
        if website:
            company_details["website"] = website.get("href").strip()

        dt_elements = org_details.find_all("dt")
        dd_elements = org_details.find_all("dd")
        dd_i = 0
        for i, dt in enumerate(dt_elements):
            text = dd_elements[dd_i].text.strip()
            dt_text = dt.text.strip()
            if "Headquarters" in dt_text:
                text = text.replace("Headquarters", "").strip()
                company_details["headquarters"] = text
            if "Specialties" in dt_text:
                text = text.replace("Specialties", "").strip()
                company_details["specialties"] = text
            if "Website" in dt_text:
                text = text.replace("Website", "").strip()
                company_details["website"] = text
            if "Industry" in dt_text:
                text = text.replace("Industry", "").strip()
                company_details["industry"] = text
            if "Company size" in dt_text:
                text = text.replace("Company size", "").strip()
                text = text.replace("employees", "").strip()
                company_details["employees_range"] = str(text)
                if len(dd_elements) > dd_i+1:
                    if "members" in dd_elements[dd_i+1].text:
                        dd_i += 1
                        members = dd_elements[dd_i].text.strip()
                        company_details["members"] = extract_number(members)

            if "Specialties" in dt_text:
                text = text.replace("Specialties", "").strip()
                company_details["specialties"] = text
            dd_i += 1
        return company_details


def update_company_data(sheet, row_index, company_details):
    # Prepare data in the order of the Google Sheet columns
    values = [
        company_details["overview"],
        company_details["website"],
        company_details["employees_range"],
        company_details["members"],
        company_details["headquarters"],
        company_details["industry"],
        company_details["specialties"]
    ]

    # Update the row starting from the column after 'Code' (assuming it’s column J or 10)
    sheet.update(f'J{row_index}:P{row_index}', [values])


def process_profiles(profiles, firefox_profile):
    # read profiles from google sheet
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
             "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        'credentials.json', scope)
    client = gspread.authorize(creds)
    sh = client.open('teambox.demo')

    companies_sheet = sh.worksheet("companies")
    driver = create_driver(firefox_profile)
    for p in tqdm(profiles):
        try:
            company = get_company(driver, p[1] + "about/")
        except Exception as e:
            print(f"Error getting company details for {p[1]}: {e}")
            driver.quit()
            driver = create_driver(firefox_profile)
            continue
        update_company_data(companies_sheet, p[0], company)
    driver.quit()


class TimeoutException(Exception):
    pass


@contextmanager
def time_limit(seconds):
    def signal_handler(signum, frame):
        raise TimeoutException("Timed out!")
    signal.signal(signal.SIGALRM, signal_handler)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)


url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)


def get_companies_without_website():
    companies = supabase.table("companies")\
        .select("linkedin")\
        .eq("website", None)\
        .limit(100)\
        .execute()
    return companies.get("data", [])




def main():

    firefox_profiles = [
        "/Users/renato/Library/Application Support/Firefox/Profiles/8my5ca21.scrapper1",
        # "/Users/renato/Library/Application Support/Firefox/Profiles/d2pf5b27.scrapper2",
        # "/Users/renato/Library/Application Support/Firefox/Profiles/ga1b0r3y.scrapper3",
        "/Users/renato/Library/Application Support/Firefox/Profiles/dmez403s.scrapper4",
        # "/Users/renato/Library/Application Support/Firefox/Profiles/5q1c9gvy.scrapper5",
        # "/Users/renato/Library/Application Support/Firefox/Profiles/u7medo6m.scrapper6"
    ]
    # Divide profiles into chunks and pair each with a Firefox profile
    companies = get_companies_without_website()

    chunked_profiles = np.array_split(companies, len(firefox_profiles))
    profile_chunks_with_profiles = list(
        zip(chunked_profiles, firefox_profiles))

    # #Process each chunk with the corresponding Firefox profile
    # with Pool(processes=len(firefox_profiles)) as pool:
    #     pool.starmap(process_profiles, profile_chunks_with_profiles)
    print(len(companies))
    # driver = create_driver()
    # for p in tqdm(profiles):
    #     try:
    #         with time_limit(5):
    #             company = get_company(driver, p[1] + "about/")
    #     except Exception as e:
    #         print(f"Error getting company details for {p[1]}: {e}")
    #         driver.quit()
    #         driver = create_driver()
    #         continue
    #     update_company_data(companies_sheet, p[0], company)
    # driver.quit()


if __name__ == "__main__":
    main()
