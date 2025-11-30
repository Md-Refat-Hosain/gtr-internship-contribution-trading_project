from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time


class MiseryIndexScraper:
    """
    Scrapes the US Misery Index data from https://www.miseryindex.us/indexbymonth.aspx
    and parses it into a Pandas DataFrame.
    """

    def __init__(self, headless: bool = True):
        self.url = "https://www.miseryindex.us/indexbymonth.aspx"
        self.driver = None
        self.headless = headless

    def _init_driver(self):
        """Initializes the Selenium Chrome WebDriver."""
        options = Options()
        if self.headless:
            options.add_argument("--headless")
        self.driver = webdriver.Chrome(options=options)

    def _load_page(self):
        """Loads the target page using Selenium and waits for JS content to load."""
        self.driver.get(self.url)
        print("Page loading...")
        time.sleep(5)  # Adjust delay if page load changes

    def _get_table_html(self):
        """Returns the HTML of the table after the page has loaded."""
        soup = BeautifulSoup(self.driver.page_source, "html.parser")
        self.driver.quit()
        table = soup.find("table", id="ContentPlaceHolder1_tIndex")
        if not table:
            raise ValueError("Misery Index table not found on page.")
        return table

    def _parse_table(self, table):
        """Parses HTML table into a DataFrame."""
        rows = table.find_all("tr")
        data = []
        for row in rows[1:]:
            cols = row.find_all("td")
            if len(cols) >= 2:
                year = cols[0].get_text(strip=True)
                rate = cols[1].get_text(strip=True)
                try:
                    data.append((year, float(rate)))
                except ValueError:
                    print(f"Skipping row with invalid data: {year}, {rate}")
        return pd.DataFrame(data, columns=["date", "value"])

    def scrape(self):
        """Main method to run the scraper and return data as a DataFrame."""
        self._init_driver()
        try:
            self._load_page()
            table = self._get_table_html()
            df = self._parse_table(table)
            return df
        except Exception as e:
            print("Error during scraping:", e)
            return pd.DataFrame()  # Return empty DataFrame on error
        finally:
            if self.driver:
                self.driver.quit()