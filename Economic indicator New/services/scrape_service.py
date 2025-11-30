"""Service for web scraping data."""
from scrape.fertility_rate import FertilityRateScraper
from scrape.misery_index import MiseryIndexScraper
from utils.cleaners import normalize_date
import pandas as pd
from typing import Dict, List

def get_fertility_rate_data(last_date) -> pd.DataFrame:
    try:
        """Get fertility rate data from scraper."""
        fertility_rate = FertilityRateScraper().scrape()
        fertility_rate['indicator'] = 'Fertility Rate' 
        if 'date' in fertility_rate.columns:
            fertility_rate['date']=fertility_rate['date'].apply(normalize_date)
            fertility_rate = fertility_rate[fertility_rate['date'] > last_date]

        return fertility_rate
    except Exception as e:
        print(f"Error scraping Fertility Rate data: {e}")
        return pd.DataFrame()  # Return empty DataFrame on error

def get_misery_index_data(last_date) -> pd.DataFrame:
    try:
        """Get misery index data from scraper."""
        misery_index = MiseryIndexScraper().scrape()
        misery_index['indicator'] = 'Misery Index'
        if 'date' in misery_index.columns:
            # misery_index['date'] = pd.to_datetime(misery_index['date'].astype('object'), errors='coerce')
            misery_index['date']=misery_index['date'].apply(normalize_date)
            misery_index = misery_index[misery_index['date'] > last_date]
        # misery_index['series_id'] = 'Misery Index'
        return misery_index
    except Exception as e:
        print(f"Error scraping Misery Index data: {e}")
        return pd.DataFrame()  # Return empty DataFrame on error

def get_all_scraped_data(last_fertility_date, last_misery_date) -> List[pd.DataFrame]:
    """Get all scraped data."""
    data_frames = []
    print("fertility last date:", last_fertility_date, "misery last date:", last_misery_date)
    
    try:
        data_frames.append(get_fertility_rate_data(last_fertility_date))
    except Exception as e:
        print(f"Error scraping fertility rate data: {e}")
    
    try:
        data_frames.append(get_misery_index_data(last_misery_date))
    except Exception as e:
        print(f"Error scraping misery index data: {e}")
    
    return data_frames
