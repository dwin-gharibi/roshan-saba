from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
import re
import json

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

    articles_list = []

    for article in article_links[:50]:
        try:
            link = article.get_attribute("href")
            title = article.text.strip()
            if not link or not title:
                continue

            driver.execute_script("window.open(arguments[0]);", link)
            driver.switch_to.window(driver.window_handles[-1])

            wait.until(EC.presence_of_all_elements_located((By.XPATH, '//div[@gap="1"]//span[contains(@class, "inKOvi")]')))

            meta_spans = driver.find_elements(By.XPATH, '//div[@gap="1"]//span[contains(@class, "inKOvi")]')

            publish_date_str = None
            read_time_str = None
            for span in meta_spans:
                text = span.text.strip()
                if re.search(r'\d{1,2}:\d{2}', text):
                    publish_date_str = text
                elif "مطالعه" in text:
                    read_time_str = text

            paragraphs = driver.find_elements(By.XPATH, '//p[@textdir="rtl" and @textalign="justify"]')
            if not paragraphs:
                paragraphs = driver.find_elements(By.TAG_NAME, 'p')

            content = "\n".join([p.text for p in paragraphs if p.text.strip()])
            if not content.strip():
                print(f"No content found for article: {title}")
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                continue

            slug = link.rstrip('/').split('/')[-1]


            print({
                "title": title,
                "published": publish_date_str,
                "read_time": read_time_str,
                "slug": slug,
            })

            articles_list.append({
                "title": title,
                "url": link,
                "slug": slug,
                "content": content,
                "read_time": read_time_str or "unknown",
                "source": {
                    "name": "Zoomit",
                    "website": "https://www.zoomit.ir"
                }
            })

            driver.close()
            driver.switch_to.window(driver.window_handles[0])

        except Exception as e:
            print(f"Error scraping article '{title if 'title' in locals() else 'unknown'}': {e}")
            if len(driver.window_handles) > 1:
                driver.close()
                driver.switch_to.window(driver.window_handles[0])
            continue
    

    try:
        with open("zoomit_articles.json", "w", encoding="utf-8") as f:
            json.dump(articles_list, f, ensure_ascii=False, indent=4)
        print("JSON saved successfully.")
    except Exception as e:
        print(f"Failed to write JSON: {e}")

    return articles_list

if __name__ == "__main__":
    scrape_zoomit_archive()