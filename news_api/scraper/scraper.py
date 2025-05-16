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

    wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.scroll-m-16 > a")))
    article_links = driver.find_elements(By.CSS_SELECTOR, "div.scroll-m-16 > a")

    for article in article_links[:50]:
        try:
            link = article.get_attribute("href")
            title = article.text.strip()
            if not link or not title:
                continue

            driver.execute_script("window.open(arguments[0]);", link)
            driver.switch_to.window(driver.window_handles[-1])
        except:
            pass


if __name__ == "__main__":
    scrape_zoomit_archive()