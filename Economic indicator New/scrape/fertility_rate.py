from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
import pandas as pd
import time


class FertilityRateScraper:
    """
    Scrapes fertility rate data from Macrotrends (USA) and returns it as a Pandas DataFrame.
    """

    def __init__(self, headless: bool = True):
        self.url = "https://www.macrotrends.net/global-metrics/countries/usa/united-states/fertility-rate"
        self.headless = headless
        self.driver = None

    def _init_driver(self):
        """Initializes the Selenium WebDriver with optional headless mode."""
        options = Options()
        if self.headless:
            options.add_argument("--headless")
        self.driver = webdriver.Chrome(options=options)

    def _load_page_and_click_table_tab(self):
        """Loads the page and clicks on the 'Table' tab to view data."""
        try:
            self.driver.get(self.url)
            print("Loading page...")
            time.sleep(5)

            print("Attempting to click the table icon...")
            table_button = self.driver.find_element(By.CSS_SELECTOR, "div.tab.tab2[data-target1='tableContainer1']")
            self.driver.execute_script("arguments[0].scrollIntoView(true);", table_button)
            time.sleep(1)  # Wait for scroll
            table_button.click()
            print("Clicked the table icon successfully.")
            time.sleep(3)  # Wait for table to load
        except Exception as e:
            raise RuntimeError(f"Failed to load page or click table icon: {e}")

    def _get_table_html(self):
        """Parses the page and returns the BeautifulSoup table element."""
        soup = BeautifulSoup(self.driver.page_source, "html.parser")
        table = soup.find("table", class_="table")
        if not table:
            raise ValueError("Data table not found in page HTML.")
        return table

    def _parse_table(self, table):
        """Parses the HTML table into a DataFrame."""
        rows = table.find_all("tr")
        data = []
        for row in rows[1:]:
            cols = row.find_all("td")
            if len(cols) >= 2:
                year = cols[0].get_text(strip=True)
                rate = cols[1].get_text(strip=True).replace(",", "")
                try:
                    data.append((int(year), float(rate)))
                except ValueError:
                    print(f"Skipping row with invalid data: {year}, {rate}")
                    continue
        return pd.DataFrame(data, columns=["date", "value"])

    def scrape(self):
        """Main entry point to perform scraping and return results."""
        try:
            self._init_driver()
            self._load_page_and_click_table_tab()
            table = self._get_table_html()
            df = self._parse_table(table)
            return df
        except Exception as e:
            print("An error occurred during scraping:", e)
            return pd.DataFrame()  # Return empty DataFrame on failure
        finally:
            if self.driver:
                self.driver.quit()