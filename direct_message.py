from datetime import datetime
import time
import uuid
from bs4 import BeautifulSoup
import openai
from selenium.webdriver.common.by import By
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from selenium.common.exceptions import NoSuchElementException
import time
from dotenv import load_dotenv
import os
from driver import create_driver

load_dotenv()

OPENAI_SECRET_KEY = os.getenv("OPENAI_SECRET_KEY")
client = openai.Client(api_key=OPENAI_SECRET_KEY)


def get_profile_for_direct_message(profiles):
    positions = [p["position"] for p in profiles]

    positions = [(i, p) for i, p in enumerate(positions)]
    str_positions = ",".join([f"{i}: {p}" for i, p in positions])
    completion = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": f"""
        You’re a skilled analyst specializing in organizational structures and communication strategies. Your expertise lies in crafting effective direct messages tailored for management and HR professionals, ensuring clarity and relevance in each interaction.
        Your task is to analyze a provided list of profiles and determine the best match for a direct message related to my organization chart tool.
        Please consider the following input, which will include various management and HR roles:
        - Input: {str_positions}
        Your response should be a single index that identifies the best match from the provided profiles.
        """},
        ],
        temperature=0.0
    )

    chosen_profile_index = completion.choices[0].message.content
    print(chosen_profile_index)
    chosen_profile = profiles[int(chosen_profile_index.strip())]
    # get the profile index
    return chosen_profile


def generate_direct_message(company_data, target_profile):
    completion = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": f"""
            I'm a skilled business communicator with a strong background in crafting concise and impactful direct messages for professional outreach. I excel at creating messages that clearly convey the value of a product while inviting further engagement.

            My task is to generate a direct message promoting a tool designed to build an organizational chart for a company. The message should be direct, serious, and written in the first person. It must consist of two lines and conclude with an invitation to see a demo of the target company.

            Here are the details I need to include:

            Company Name: {company_data['name']}
            Company Description: {company_data['description']}
            Target Name: {target_profile['name']}
            Target Position: {target_profile['position']}
            My Name: Renato
            My Tool: Teambox
            My Tool url: https://teambox.space
            I'll ensure the message effectively communicates the purpose while maintaining professionalism.       
        """},
        ]
    )

    return completion.choices[0].message.content


def add_message_to_sheet(companyid, employeeId, message, sheet):
    sheet.append_row([companyid, employeeId, message, datetime.now().strftime("%Y-%m-%d %H:%M:%S")])

def send_linkedin_message(driver, profile_url, message_text):
    driver.get(profile_url)
    time.sleep(3)
    try:
        profile_div = driver.find_element(By.XPATH, "//div[@class='ph5 pb5']")

        buttons = profile_div.find_elements(
            By.XPATH, "//div[@class='entry-point profile-action-compose-option']")

        message_button = None
        for btn in buttons:
            if btn.text == "Message":
                message_button = btn
                break
        message_button.click()
        time.sleep(2)

        # Locate the message input box and send the message
        message_box = driver.find_element(
            By.CSS_SELECTOR, 'div.msg-form__contenteditable')
        message_box.click()
        message_box.send_keys(message_text)
        time.sleep(1)
        close_message_button  = driver.find_element(
            By.XPATH, "//button[@class='msg-overlay-bubble-header__control artdeco-button artdeco-button--circle artdeco-button--muted artdeco-button--1 artdeco-button--tertiary ember-view']")

        send_message_button = driver.find_element(
            By.XPATH, "//button[@class='msg-form__send-btn artdeco-button artdeco-button--circle artdeco-button--1 artdeco-button--primary ember-view']")
        send_message_button.click()
        time.sleep(2)
        close_message_button.click()
        time.sleep(2)
    except Exception as e:
        print(f"An error occurred: {e}")

def scroll_to_bottom_with_load_more(driver):
    last_height = driver.execute_script("return document.body.scrollHeight")

    while True:
        # Scroll to the bottom of the page
        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)  # Wait for new content to load

        # Try to click the "Load More" button if it exists
        try:
            load_more_button = driver.find_element(
                By.CSS_SELECTOR, "button.scaffold-finite-scroll__load-button")
            load_more_button.click()
            time.sleep(2)  # Wait for content to load after clicking
        except NoSuchElementException:
            # If the button is not found, continue scrolling
            pass

        # Check if we've reached the end of the page
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break  # Break if no new content is loaded
        last_height = new_height



def extract_linkedin_company_header(driver):
    time.sleep(5)  # Wait for page elements to load
    try:
        company_name = driver.find_element(
            By.CSS_SELECTOR, 'h1.org-top-card-summary__title').text
        company_description = driver.find_element(
            By.CSS_SELECTOR, 'p.org-top-card-summary__tagline').text
        logo_element = driver.find_element(
            By.CSS_SELECTOR, 'div.org-top-card-primary-content__logo-container img')
        logo_url = logo_element.get_attribute('src')
        type_element = driver.find_element(
            By.CSS_SELECTOR, 'div.org-top-card-summary-info-list__info-item')
        company_type = type_element.text

        company_details = {
            'name': company_name,
            'description': company_description,
            'logo_url': logo_url,
            'type': company_type
        }
        return company_details
    except Exception as e:
        print(f"Error extracting details: {e}")
        return None


def read_last_company_row(sheet):
    all_rows = sheet.get_all_values()  # Get all rows with data
    return len(all_rows)  # Count the


def extract_profiles_from_list(driver):
    profiles = []
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    profile_cards = soup.select(
        'ul.display-flex.list-style-none.flex-wrap > li')

    for card in profile_cards:
        profile = {}

        # Extract profile name
        name = card.select_one('div.org-people-profile-card__profile-title')
        profile['name'] = name.get_text(strip=True) if name else None

        # Extract position (located in a specific div structure)
        position = card.select_one(
            'div.artdeco-entity-lockup__subtitle > div.t-14')
        profile['position'] = position.get_text(
            strip=True) if position else None

        # Extract profile URL
        profile_link = card.select_one('a.app-aware-link')
        profile['profile_url'] = profile_link['href'] if profile_link else None

        # Extract profile image URL
        profile_image = profile_link.select_one(
            'img') if profile_link else None
        profile['image_url'] = profile_image['src'] if profile_image else None

        profiles.append(profile)

    return profiles


def save_company_data(id, company_sheet, data) -> int:
    row = [id] + list(data.values()) + \
        [datetime.now().strftime("%Y-%m-%d %H:%M:%S")] + \
        [str(uuid.uuid4())[:5].upper()]
    company_sheet.append_row(row)


def save_employee_data(id, employee_sheet, data):
    rows = []
    for employee in data:
        employee["id"] = str(uuid.uuid4())[:8]
        rows.append([str(uuid.uuid4())[:8]] + [id] + list(employee.values()))
    employee_sheet.append_rows(rows)
    return data

def filter_employee_data(company_name, profiles):
    filtered_profiles = []
    for p in profiles:
        if p["name"] == "LinkedIn Member" and company_name in p["position"]:
            filtered_profiles.append(p)
        elif p["name"] != "LinkedIn Member":
            filtered_profiles.append(p)
    return filtered_profiles


def filter_employees_for_message(profiles):
    filtered_profiles = []
    for p in profiles:
        if p["name"] != "LinkedIn Member":
            filtered_profiles.append(p)
    return filtered_profiles
def main(companies):
    scope = ["https://spreadsheets.google.com/feeds", 'https://www.googleapis.com/auth/spreadsheets',
                "https://www.googleapis.com/auth/drive.file", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(
        'credentials.json', scope)
    client = gspread.authorize(creds)
    sh = client.open('teambox.demo')

    companies_sheet = sh.worksheet("companies")
    employees_sheet = sh.worksheet("employees")
    messages_sheet = sh.worksheet("messages")

    last_id = read_last_company_row(companies_sheet)
    print(f"Last ID: {last_id}")
    id = int(last_id) + 1

    for comp in companies:
        try:
            driver = create_driver()

            linkedin_url = comp + "people/"
            id += 1
            driver.get(linkedin_url)  # Open LinkedIn URL
            # Scroll to load additional content
            company_data = extract_linkedin_company_header(driver)
            if company_data is None:
                continue
            scroll_to_bottom_with_load_more(driver)
            profiles = extract_profiles_from_list(driver)
            print(f"unfiltered profiles: {len(profiles)}")
            profiles = filter_employee_data(company_data["name"], profiles)
            print(f"filtered profiles: {len(profiles)}")
            save_company_data(id, companies_sheet, company_data)
            profiles = save_employee_data(id, employees_sheet, profiles)
            filtered_for_message_profiles = filter_employees_for_message(profiles) 
            profile = get_profile_for_direct_message(filtered_for_message_profiles)
            print(profile["name"] , profile["position"])

            message = generate_direct_message(company_data, profile)
            print("\n" + message + "\n")
            send_linkedin_message(driver, profile["profile_url"], message)
            add_message_to_sheet(id, profile["id"], message, messages_sheet)
            driver.quit()  # Ensure driver quits even if an error occurs
        except Exception as e:
            print(f"Error: {e}")
        finally:
            driver.quit()

if __name__ == "__main__":
    companies = [
       
    ]
    main(companies)
