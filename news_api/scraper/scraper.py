from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def get_driver():
    options = Options()
    # options.add_argument('--headless')
    return webdriver.Firefox(options=options)

def scrape_zoomit_archive():
    url = "https://www.zoomit.ir/archive/"
    driver = get_driver()
    wait = WebDriverWait(driver, 15)
    driver.get(url)


if __name__ == "__main__":
    scrape_zoomit_archive()