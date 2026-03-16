import time
from bs4 import BeautifulSoup
import openai
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


def scroll_to_bottom(driver):
    last_height = driver.execute_script("return document.body.scrollHeight")

    while True:
        # Scroll to the bottom of the page
        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)  # Wait for new content to load

        # Check if we've reached the end of the page
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break  # Break if no new content is loaded
        last_height = new_height


def create_driver(profile_path='/Users/renato/Library/Application Support/Firefox/Profiles/1xcn0dqm.default-release'):
    options = Options()
    options.add_argument("-profile")
    options.add_argument(profile_path)
    # Path to your geckodriver
    service = FirefoxService('/Users/renato/Desktop/geckodriver')
    driver = webdriver.Firefox(service=service, options=options)
    return driver


def create_chrome_driver():
    # Path to your chromedriver
    options = webdriver.ChromeOptions(

    )
    options.add_argument(
        "user-data-dir=/Users/renato/Library/Application Support/Google/Chrome/Default"
    )
    service = ChromeService(ChromeDriverManager().install())
    driver = webdriver.Chrome(options=options)
    driver = login_to_linkedin(driver, "rmendesp94@gmail.com", "FxWbN3cu8a")
    time.sleep(1)
    return driver


def login_to_linkedin(driver, email, password):
    driver.get("https://www.linkedin.com/login")
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "username"))
    )
    username_element = driver.find_element(By.ID, "username")

    username_element.send_keys(email)

    password_element = driver.find_element(By.ID, "password")
    password_element.send_keys(password)

    password_element.send_keys(Keys.RETURN)
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "nav-settings__dropdown-trigger")))
    return driver
