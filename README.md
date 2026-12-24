# My python selenium programs:
## quotes.py:
The program enters https://quotes.toscrape.com/ site. Then a reccurency starts. Selenium gets divs respresenting one qoute and fetching data from theme to a dict, then clics scrols down untill a next page button and and clicks it. When web part is done, the dictionary is saved in a json file.
## bbc_data_py
The program scraps multiple pages of BBC website handling cooskies using cookie() and find_element/s()(functions which are customly modified selenium methods). There is also a decorator put on scrapping functions to exclude code's length. AFter data is successfully fetched, it is transported to pandas DataFrame for future saving and analysis. It immediately saves all articled to scrapped_bbc_data.json in previously created directory(bbc_data). The asks a user for a single key to filter articles' title by. Later ta filtered dataset is saved underneath the directory in a filtered_bbc_data.json.
And finally groups the data by categories counting the amount of articles for each, dops article with unkown category by sorting ascending and deleting the last row(N/A is always the biggest group) and creates a well documentated bar plot.
