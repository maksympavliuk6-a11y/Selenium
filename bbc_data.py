from selenium.webdriver import Chrome
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as es
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
import os
import pandas as pd
import matplotlib.pyplot as plt


pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', 20)
pd.set_option('display.max_colwidth', 40)
pd.set_option('display.width', None)

browser = Chrome()
wait = WebDriverWait(browser, timeout=10)

f = lambda x : '/news/article' in x.get_attribute('href')

def cookie():
    wait.until(es.presence_of_element_located((By.CSS_SELECTOR, 'iframe[title="SP Consent Message"]')))
    iframes = browser.find_elements(by=By.TAG_NAME, value='iframe')
    browser.switch_to.frame(iframes[2])
    wait.until(es.presence_of_element_located((By.CSS_SELECTOR, 'div#notice')))
    browser.execute_script("document.querySelectorAll('button')[4].click();")
    browser.switch_to.default_content()

def find_element(parent: Chrome | WebElement, by, value):
    try:
        return parent.find_element(by=by, value=value)
    except NoSuchElementException:
        cookie()
        return parent.find_element(by=by, value=value)

def find_elements(parent: Chrome | WebElement, by, value):
    try:
        return parent.find_elements(by=by, value=value)
    except NoSuchElementException:
        cookie()
        return parent.find_elements(by=by, value=value)

data = {}
total = 0
long = 0
articles = []
longest = []

def find_longest(new):
    global longest
    global long
    num = len(new['title'])
    if num >= long:
        long = num
        longest.append(new)

def enter(func):
    def wrapper(link, data_spot):
        global total
        global articles
        browser.get(link)
        d = func(link)
        total += len(d)
        data[f'{data_spot}'] = d
        articles += d
    return wrapper


@enter
def home_scrap(link):
    article = find_element(parent=browser, by=By.TAG_NAME, value='article')
    elements = list(filter(f, find_elements(parent=article, by=By.CSS_SELECTOR, value='a[href]')))
    home = []
    for el in elements:
        link = el.get_attribute('href')
        try:
            title = el.find_element(by=By.CSS_SELECTOR, value='h2[data-testid="card-headline"]').text
        except NoSuchElementException:
            continue
        try:
            category = el.find_element(by=By.CSS_SELECTOR, value='span[data-testid="card-metadata-tag"]').text
        except NoSuchElementException:
            category = 'N/A'
        new = {
                    'title' : title,
                    'link' : link,
                    'category' : category
                }
        if new in articles:
            continue
        home.append(new)
        find_longest(new=new)
    return home

# home_scrap and tech_scrap ARE SAME!!!!!!
@enter
def tech_scrap(link):
    article = find_element(parent=browser, by=By.TAG_NAME, value='article')
    elements = list(filter(f, find_elements(parent=article, by=By.CSS_SELECTOR, value='a[href]')))
    tech = []
    for el in elements:
        link = el.get_attribute('href')
        try:
            title = el.find_element(by=By.CSS_SELECTOR, value='h2[data-testid="card-headline"]').text
        except NoSuchElementException:
            continue
        try:
            category = el.find_element(by=By.CSS_SELECTOR, value='span[data-testid="card-metadata-tag"]').text
        except NoSuchElementException:
            category = 'N/A'
        new = {
            'title': title,
            'link': link,
            'category': category
        }
        if new in articles:
            continue
        tech.append(new)
        find_longest(new=new)
    return tech

@enter
def sport_scrap(link):
    main = find_element(parent=browser, by=By.TAG_NAME, value='main')
    elements = find_elements(parent=main, by=By.CSS_SELECTOR, value='div[type="article"]')
    sport = []
    for el in elements:
        link = find_element(parent=el, by=By.TAG_NAME, value='a').get_attribute('href')
        title = find_element(parent=el, by=By.CSS_SELECTOR, value='span[role="text"]').text
        try:
            category = el.find_element(by=By.CSS_SELECTOR, value='span[type="attribution"]').text
        except NoSuchElementException:
            category = 'N/A'
        new = {
            'title': title,
            'link': link,
            'category': category
        }
        if new in articles:
            continue
        sport.append(new)
        find_longest(new=new)
    return sport

@enter
def travel_scrap(link):
    # deleting excessive section
    browser.execute_script("""arguments[0].remove();""", find_element(parent=browser, by=By.TAG_NAME, value='article').find_element(by=By.TAG_NAME, value='section'))
    article = find_element(parent=browser, by=By.TAG_NAME, value='article')
    sections = find_elements(parent=article, by=By.TAG_NAME, value='section')[1:]
    travel = []
    for section in sections:
        elements = find_elements(parent=section, by=By.TAG_NAME, value='a')
        try:
            category = section.find_element(by=By.CSS_SELECTOR, value='div[data-testid="section-title-wrapper"]').text.lower()
        except NoSuchElementException:
            continue
        for el in elements:
            link = el.get_attribute('href')
            try:
                title = el.find_element(by=By.TAG_NAME, value='h2').text
            except NoSuchElementException:
                continue
            new = {
                'title': title,
                'link': link,
                'category': category
            }
            if new in articles:
                continue
            travel.append(new)
            find_longest(new=new)
    return travel



home_scrap(link='https://www.bbc.com', data_spot='HOME PAGE')
tech_scrap(link='https://www.bbc.com/technology', data_spot='TECHNOLOGY')
sport_scrap(link='https://www.bbc.com/sport', data_spot='SPORT')
travel_scrap(link='https://www.bbc.com/travel', data_spot='TRAVEL')

print(f'Total article scrapped: {total}')
print()
print(f'ARTICLES WITH LONGEST TITLE({long}):')
for art in longest:
    print(art)

df = pd.DataFrame(articles)

try:
    os.mkdir('bbc_data')
except FileExistsError:
    pass
df.to_json('bbc_data/scrapped_bbc_data.json')

while True:
    key = input('Enter 1 key to search the articles that start with this letter\n>>>')
    if type(key) != str:
        print('It has to be letter')
        continue
    if len(key) != 1:
        print('Enter just one key')
        continue
    break

filtered = df[df['title'].str.lower().str.count(key.lower()) >= 1]
print(filtered)
print()
filtered.to_json('bbc_data/filtered_bbc_data.json')
print('Successfully saved into JSON file')


grouped_categories = df.groupby('category')['title'].count()
na = grouped_categories.loc['N/A']
grouped_categories.sort_values(axis=0, ascending=True, inplace=True)

grouped_categories.iloc[:-1].plot.bar(title=f'Categories` frequency(N/A: {na}):',
                                       x='category', y='Frequency',
                                      edgecolor='black')
plt.show()

print('Successfully saved into JSON file')
print()
