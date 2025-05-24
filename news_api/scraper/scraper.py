from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver import Remote
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
import re
import json
import time
from khayyam import JalaliDatetime
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def parse_persian_date(date_str):
    months = {
        "فروردین": 1, "اردیبهشت": 2, "خرداد": 3,
        "تیر": 4, "مرداد": 5, "شهریور": 6,
        "مهر": 7, "آبان": 8, "آذر": 9,
        "دی": 10, "بهمن": 11, "اسفند": 12
    }

    def persian_to_english_digits(text):
        persian_digits = "۰۱۲۳۴۵۶۷۸۹"
        english_digits = "0123456789"
        table = str.maketrans(persian_digits, english_digits)
        return text.translate(table)

    try:
        date_str = date_str.replace("–", "-").replace("—", "-").replace("−", "-")

        parts = [s.strip() for s in date_str.split("-")]
        if len(parts) != 2:
            raise ValueError("Date string does not contain a valid dash separator")

        date_part = persian_to_english_digits(parts[0])
        time_part = persian_to_english_digits(parts[1])

        match = re.search(r'(\d{1,2})\s+(\S+)\s+(\d{4})', date_part)
        if not match:
            raise ValueError("Date part not in expected format")

        day = int(match.group(1))
        month_name = match.group(2)
        year = int(match.group(3))

        month = months.get(month_name)
        if not month:
            raise ValueError(f"Unknown Persian month: {month_name}")

        hour, minute = map(int, time_part.split(":"))

        jdt = JalaliDatetime(year, month, day, hour, minute)
        greg_dt = jdt.todatetime()

        return greg_dt.replace(tzinfo=ZoneInfo("Asia/Tehran"))

    except Exception as e:
        print(f"Error parsing date '{date_str}': {e}")
        return None


def get_driver():
    options = Options()
    options.add_argument('--headless')

    options.set_capability("browserName", "firefox")

    return Remote(
        command_executor='http://a375a719-43f4-4907-8596-a35c7e492262.hsvc.ir:30368/wd/hub',
        options=options
    )


def scrape_zoomit_archive(start_page=1, end_page=10):
    flag = True
    base_url = "https://www.zoomit.ir/archive/?sort=Newest&publishDate=All&readingTime=All&pageNumber={}"
    driver = get_driver()
    wait = WebDriverWait(driver, 20)
    driver.get(base_url)

    articles_list = []
    

    for page in range(start_page, end_page + 1):
        url = base_url.format(page)
        driver.get(url)

        time.sleep(2)
        wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.scroll-m-16 > a")))
        article_links = driver.find_elements(By.CSS_SELECTOR, "div.scroll-m-16 > a")


        if not flag:
            break

        for article in article_links:
            try:
                print(f"# {flag} #")
                
                if not flag:
                    break

                link = article.get_attribute("href")
                title = article.text.strip()
                if not link or not title:
                    continue

                driver.execute_script("window.open(arguments[0]);", link)
                driver.switch_to.window(driver.window_handles[-1])

                time.sleep(2)
                wait.until(EC.presence_of_all_elements_located(
                    (By.XPATH, '//div[@gap="1" and @alignitems="center"]/span')
                ))

                meta_spans = driver.find_elements(
                    By.XPATH, '//div[@gap="1" and @alignitems="center"]/span'
                )

                publish_date_str = None
                read_time_str = None
                for span in meta_spans:
                    text = span.text.strip()

                    if re.search(r'\d{1,2}:\d{2}', text):
                        publish_date_str = text
                    elif "مطالعه" in text:
                        read_time_str = text

                if not publish_date_str:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    continue
                
                published_datetime = parse_persian_date(publish_date_str)
                if not published_datetime:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    continue

                diff = datetime.now() - published_datetime.replace(tzinfo=None) - timedelta(days=1)
                

                if diff > timedelta(days=1):
                    flag = False
                    print(f"Skipping old article: {title} published {diff} ago")
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    continue

                paragraphs = driver.find_elements(By.XPATH, '//p[@textdir="rtl" and @textalign="justify"]')
                if not paragraphs:
                    paragraphs = driver.find_elements(By.TAG_NAME, 'p')

                content = "\n".join([p.text for p in paragraphs if p.text.strip()])
                if not content.strip():
                    print(f"No content found for article: {title}")
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])
                    continue
                
                time.sleep(2)
                wait.until(EC.presence_of_element_located((By.XPATH, '//h1')))
                title_element = driver.find_element(By.XPATH, '//h1')
                title = title_element.text.strip()

                tag_elements = driver.find_elements(
                    By.XPATH,
                    '//div[@gap="1" and @alignitems="center"]//a[contains(@class, "cursor-pointer")]/span'
                )
                tags = [tag.text.strip() for tag in tag_elements if tag.text.strip()]

                slug = link.rstrip('/').split('/')[-1]


                # print({
                #     "title": title,
                #     "published": publish_date_str,
                #     "tags": tags,
                #     "read_time": read_time_str,
                #     "slug": slug,
                # })

                articles_list.append({
                    "title": title,
                    "url": link,
                    "slug": slug,
                    "content": content,
                    "tags": tags,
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
        
    driver.quit()

    try:
        with open("zoomit_articles.json", "w", encoding="utf-8") as f:
            json.dump(articles_list, f, ensure_ascii=False, indent=4)
        print("JSON saved successfully.")
    except Exception as e:
        print(f"Failed to write JSON: {e}")

    return articles_list

if __name__ == "__main__":
    scrape_zoomit_archive()
    # print(parse_persian_date("جمعه ۲۶ اردیبهشت ۱۴۰۴ - ۱۰:۳۵"))