import json
from selenium.webdriver import Chrome
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec

browser = Chrome()
wait = WebDriverWait(browser, 10)
browser.get('https://quotes.toscrape.com/')


def get_quote(driver):
    quotes = driver.find_elements(by=By.CSS_SELECTOR, value='div.quote')
    lst = []
    print(quotes)
    for el in quotes:
        quote = {}
        quote['text'] = el.find_element(by=By.CSS_SELECTOR, value='span.text').text
        quote['author'] = el.find_element(by=By.CSS_SELECTOR, value='small.author').text
        quote['tags'] = [j.text for j in el.find_elements(by=By.CSS_SELECTOR, value='a.tag')]
        print(quote)
        lst.append(quote)
    return lst

def func():
    wait.until(ec.presence_of_element_located((By.TAG_NAME, 'body'))) #wait 'till page loads
    quotes = get_quote(browser)
    if not '<li class="next">' in browser.page_source:
        return quotes
    browser.execute_script("""window.scrollTo(100, 900)""")
    wait.until(ec.element_to_be_clickable((By.XPATH, '/html/body/div/div[2]/div[1]/nav/ul/li/a')))
    a = browser.find_element(by=By.CSS_SELECTOR, value='li.next')
    a.find_element(by=By.TAG_NAME, value='a').click()
    return quotes + func()

with open('quotes.json', 'w') as f:
    f.write(json.dumps(func(), indent=2))
