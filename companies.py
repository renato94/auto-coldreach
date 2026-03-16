from datetime import datetime
from pprint import pprint
from bs4 import BeautifulSoup
import gspread
import openai
from selenium.webdriver.common.by import By
from oauth2client.service_account import ServiceAccountCredentials
import uuid
from driver import create_driver, scroll_to_bottom

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def save_company_data(id, company_sheet, data) -> int:
    row = [id] + list(data.values()) + \
        [datetime.now().strftime("%Y-%m-%d %H:%M:%S")] + \
        [str(uuid.uuid4())[:5].upper()]

    return row


def read_last_company_row(sheet):
    all_rows = sheet.get_all_values()  # Get all rows with data
    return len(all_rows)  # Count the


def click_next_page(driver):
    try:
        WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.CLASS_NAME, "artdeco-pagination__button--next")))
        next_button = driver.find_element(
            By.CLASS_NAME, "artdeco-pagination__button--next")
        if next_button.is_enabled():
            next_button.click()
            return True
        else:
            return False
    except:
        print("No next page found")
        return False


def extract_companies(driver):
    companies = []
    WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CLASS_NAME, "reusable-search__entity-result-list.list-style-none")))
   
    companies_list = driver.find_element(
        By.CLASS_NAME, "reusable-search__entity-result-list.list-style-none")
    
    company_elements = companies_list.find_elements(
        By.CLASS_NAME, "reusable-search__result-container")
    for company in company_elements:
        company_element = BeautifulSoup(
            company.get_attribute("outerHTML"), "html.parser")

        name = company_element.find(
            "span", class_="entity-result__title-text").text
        type = company_element.find(
            "div", class_="entity-result__primary-subtitle")
        if type:
            type = type.text
        else:
            type = ""
        description = company_element.find(
            "p", class_="entity-result__summary")
        if description:
            description = description.text
        else:
            description = ""
        url = company_element.find("a", class_="app-aware-link").get("href")
        followers = company_element.find(
            "div", class_="entity-result__secondary-subtitle")
        if followers:
            followers = followers.text
        else:
            followers = ""

        logo = company_element.find(
            "img", class_="ivm-view-attr__img--centered")
        if logo:
            logo = logo.get("src")
        else:
            continue
        # Create the company object and add to list
        company_info = {
            "name": name.strip(),
            "description": description.strip(),
            "logo": logo.strip(),
            "type": type.strip(),
            "url": url.strip(),
            "followers": followers.strip()
        }
        companies.append(company_info)

    return companies


def get_search_companies(su, last_id, companies_sheet,  driver):
    driver.get(su)
    next_page = True
    while next_page:
        scroll_to_bottom(driver)
        companies = extract_companies(driver)
        rows = []
        for c in companies:
            row = save_company_data(last_id, companies_sheet, c)
            rows.append(row)
            last_id += 1
        companies_sheet.append_rows(rows)
        next_page = click_next_page(driver)
        print(f"Next page: {next_page}")
        if not next_page:
            break
    return

def get_companies(search_urls):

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
    for su in search_urls:
        driver = create_driver()
        get_search_companies(su, last_id, companies_sheet, driver)
        driver.quit()


search_urls = [
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22C%22%5D&industryCompanyVertical=%5B%226%22%5D&origin=FACETED_SEARCH&page=95&sid=atN" # North America, 11-50 employees, Technology Information and Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%2291000000%22%5D&companySize=%5B%22C%22%5D&industryCompanyVertical=%5B%226%22%5D&origin=FACETED_SEARCH&page=19&id=%3B!h" # Europe, 11-50 employees, Technology Information and Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22D%22%5D&industryCompanyVertical=%5B%226%22%5D&origin=FACETED_SEARCH&sid=W(n" # North America, 51-200 employees, Technology Information and Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22D%22%5D&industryCompanyVertical=%5B%226%22%5D&origin=FACETED_SEARCH&sid=0dx" # Europe, 51-200 employees, Technology Information and Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22C%22%5D&industryCompanyVertical=%5B%221810%22%5D&origin=FACETED_SEARCH&page=93&sid=fHA" # North America, 11-50 employees, Professional Services
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22C%22%5D&industryCompanyVertical=%5B%221810%22%5D&origin=FACETED_SEARCH&page=67&sid=9Ko" # Europe, 11-50 employees, Professional Services
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22C%22%5D&industryCompanyVertical=%5B%2211%22%5D&origin=FACETED_SEARCH&page=93&sid=Ete", # Europe, 11-50 employees, Bussiness Consulting and Services
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&companySize=%5B%22C%22%5D&industryCompanyVertical=%5B%2211%22%5D&origin=FACETED_SEARCH&page=65&sid=Z3t", # Asia, 11-50 employees, Bussiness Consulting and Services
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&companySize=%5B%22C%22%5D&industryCompanyVertical=%5B%221594%22%5D&origin=FACETED_SEARCH&sid=14x" # Asia, 11-50 employees, Technology Information and Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22E%22%5D&industryCompanyVertical=%5B%221594%22%5D&origin=FACETED_SEARCH&sid=.Hv", # North America, 201-500 employees, Technology Information and Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22E%22%5D&industryCompanyVertical=%5B%221594%22%5D&origin=FACETED_SEARCH&sid=P*E" , # Europe, 201-500 employees, Technology Information and Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22F%22%5D&origin=FACETED_SEARCH&page=48&sid=jUF" , # North America, 501-1000 employees 
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&companySize=%5B%22F%22%5D&origin=FACETED_SEARCH&sid=34m" , # Asia, 501-1000 employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22F%22%5D&origin=FACETED_SEARCH&sid=Cpw", # Europe, 501-1000 employees 
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22G%22%5D&origin=FACETED_SEARCH&sid=uBo", # Europe, 1001-5000 employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22G%22%5D&origin=FACETED_SEARCH&sid=nnr", # North America, 1001-5000 employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&companySize=%5B%22G%22%5D&origin=FACETED_SEARCH&sid=vft", # Asia, 1001-5000 employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&companySize=%5B%22H%22%5D&origin=FACETED_SEARCH&sid=R~n", # Asia, 5001-10000 employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22H%22%5D&origin=FACETED_SEARCH&sid=5Q)", # North America, 5001-10000 employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22H%22%5D&origin=FACETED_SEARCH&sid=VUA", # Europe, 5001-10000 employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22I%22%5D&origin=FACETED_SEARCH&sid=qyG", # Europe, 10001+ employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&companySize=%5B%22I%22%5D&origin=FACETED_SEARCH&sid=XX2", # North America, 10001+ employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&companySize=%5B%22I%22%5D&origin=FACETED_SEARCH&sid=tsM", # Europe, 10001+ employees
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=legal&origin=FACETED_SEARCH&sid=YlF", # Europe, Legal 
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=legal&origin=FACETED_SEARCH&page=86&sid=ZJG", # North America, Legal
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=marketing&origin=GLOBAL_SEARCH_HEADER&sid=Fxg", # North America, Marketing
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=marketing&origin=FACETED_SEARCH&page=86&sid=Fxg", # Europe, Marketing
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Hospitality&origin=FACETED_SEARCH&page=47&sid=wxt", # North America, Hospitality
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Hospitality&origin=FACETED_SEARCH&sid=geq", # Asia, Hospitality
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Hospitality&origin=FACETED_SEARCH&sid=mtG", # Europe, Hospitality
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Logistics&origin=GLOBAL_SEARCH_HEADER&sid=)SW", # Europe, Logistics
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Logistics&origin=FACETED_SEARCH&sid=oiY", # North America, Logistics
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Manufacturing&origin=GLOBAL_SEARCH_HEADER&sid=MXK", # North America, Manufacturing
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Manufacturing&origin=FACETED_SEARCH&sid=MXK", # Asia, Manufacturing
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%2291000007%22%5D&keywords=Manufacturing&origin=FACETED_SEARCH&page=88&sid=~vR", # Europe, Manufacturing
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Education&origin=FACETED_SEARCH&sid=E%2CL", # North America, Education
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Education&origin=FACETED_SEARCH&page=95&sid=yFo", # Asia, Education
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Education&origin=FACETED_SEARCH&sid=59Z", # Europe, Education
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Healthcare&origin=GLOBAL_SEARCH_HEADER&sid=unU", # Europe, Healthcare
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Healthcare&origin=FACETED_SEARCH&sid=unU", # North America, Healthcare
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Healthcare&origin=FACETED_SEARCH&page=17&sid=7Cc", # Asia, Healthcare
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Finance&origin=GLOBAL_SEARCH_HEADER&sid=8vH", # North America, Finance
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Finance&origin=FACETED_SEARCH&page=17&sid=Q)s", # Europe, Finance
    # "# https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Finance&origin=FACETED_SEARCH&sid=Vn%3B", # Asia, Finance
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Energy&origin=GLOBAL_SEARCH_HEADER&page=77&sid=qX7", # Asia, Energy
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Energy&origin=FACETED_SEARCH&sid=qX7", # Europe, Energy
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Energy&origin=FACETED_SEARCH&sid=Z.A", # North America, Energy
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Retail&origin=GLOBAL_SEARCH_HEADER&sid=9al", # North America, Retail
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Retail&origin=FACETED_SEARCH&sid=9al", # Asia, Retail
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Retail&origin=FACETED_SEARCH&sid=3sQ", # Europe, Retail
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Construction&origin=GLOBAL_SEARCH_HEADER&sid=N%2Ch", # Europe, Construction
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Construction&origin=FACETED_SEARCH&sid=lBa", # Asia, Construction
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Construction&origin=FACETED_SEARCH&sid=JFz", # North America, Construction
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Telecommunications&origin=GLOBAL_SEARCH_HEADER&sid=rNf", # North America, Telecommunications
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Telecommunications&origin=FACETED_SEARCH&sid=rNf", # Europe, Telecommunications
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Agriculture&origin=FACETED_SEARCH&sid=T7z"  # Asia, Agriculture
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Agriculture&origin=FACETED_SEARCH&sid=Q1r",  # North America, Agriculture
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Agriculture&origin=FACETED_SEARCH&sid=hxQ", # Europe, Agriculture
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Automotive&origin=GLOBAL_SEARCH_HEADER&sid=nlN", # Europe, Automotive
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Automotive&origin=FACETED_SEARCH&page=83&sid=kVs", # North America, Automotive
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Aerospace&origin=FACETED_SEARCH&sid=Krd", # North America, Aerospace
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Aerospace&origin=FACETED_SEARCH&page=38&sid=GAC", # Europe, Aerospace    
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Biotechnology&origin=FACETED_SEARCH&sid=jCt", # North America, Biotechnology
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Biotechnology&origin=FACETED_SEARCH&sid=pM*", # Europe, Biotechnology
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Real%20Estate&origin=GLOBAL_SEARCH_HEADER&sid=K*8", # Europe, Real Estate
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Real%20Estate&origin=FACETED_SEARCH&sid=-9p", # North America, Real Estate
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Real%20Estate&origin=FACETED_SEARCH&sid=dam", # Asia, Real Estate
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Media&origin=FACETED_SEARCH&page=36&sid=ag3", # North America, Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Media&origin=FACETED_SEARCH&page=32&sid=I~5", # Europe, Media
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Pharmaceuticals&origin=GLOBAL_SEARCH_HEADER&page=58&sid=Y8A", # Europe, Pharmaceuticals
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Pharmaceuticals&origin=FACETED_SEARCH&sid=Y8A", # Asia, Pharmaceuticals
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Pharmaceuticals&origin=FACETED_SEARCH&sid=6ky", # North America, Pharmaceuticals
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Mining&origin=GLOBAL_SEARCH_HEADER&page=25&sid=0R(", # North America, Mining
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%2291000003%22%5D&keywords=Mining&origin=FACETED_SEARCH&sid=GJ!", # APAC, Mining
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Mining&origin=FACETED_SEARCH&sid=KJ6", # Asia, Mining
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%2291000007%22%5D&keywords=Mining&origin=FACETED_SEARCH&sid=gqX", # EMEA, Mining
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102221843%22%5D&keywords=Food&origin=GLOBAL_SEARCH_HEADER&sid=zA(", # North America, Food
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22100506914%22%5D&keywords=Food&origin=FACETED_SEARCH&sid=%3AQ%2C", # Europe, Food    
    # "https://www.linkedin.com/search/results/companies/?companyHqGeo=%5B%22102393603%22%5D&keywords=Food&origin=FACETED_SEARCH&sid=_HE", # Asia, Food
]
get_companies(search_urls)
