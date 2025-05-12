import os
import time
import random
import pandas as pd
import requests
from bs4 import BeautifulSoup
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def load_dataframe(tsv_path: str, limit: int = None) -> pd.DataFrame:
    """
    Load a TSV file into a DataFrame and filter rows by year between 1976 and 1990.

    :param tsv_path: Path to the input TSV file.
    :param limit: Optional limit on the number of rows returned.
    :return: Filtered pandas DataFrame.
    """
    df = pd.read_csv(tsv_path, sep='\t', encoding='utf-8')
    df = df.dropna(subset=['url'])

    # Extract and filter the year column
    years = df['year'].astype(str).str.extract(r'(\d{4})')[0]
    df = df[years.dropna().astype(int).between(1976, 1990)]

    return df.head(limit) if limit else df


def clean_text(text: str) -> str:
    """
    Remove extra whitespace from a string.

    :param text: Input text.
    :return: Cleaned string with normalized whitespace.
    """
    return " ".join(text.split()) if text else ""


def extract_all_fields(url: str) -> dict:
    """
    Scrape structured data from a given URL.

    :param url: The URL to scrape.
    :return: Dictionary of extracted fields.
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; MyScraper/1.0; +http://example.com/bot)"
        }

        # Configure retry logic to handle transient issues
        session = requests.Session()
        retries = Retry(total=3, backoff_factor=0.5)
        session.mount('https://', HTTPAdapter(max_retries=retries))

        response = session.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'

        soup = BeautifulSoup(response.text, 'lxml')

        result = {
            'titre_notice': '',
            'Urheber': '',
            'Medium': '',
            'Titel': '',
            'Beteiligt': '',
            'Enthalten in': '',
            'Inhalt': ''
        }

        # Extract the main title block
        div_main = soup.find('div', class_='ctg-dvh-main')
        if div_main:
            result['titre_notice'] = clean_text(div_main.get_text(separator=' ', strip=True))

        # Extract Medium field
        medium = soup.find('span', class_='field-facet_medium')
        if medium:
            result['Medium'] = clean_text(medium.get_text(separator=' ', strip=True))

        # Extract remaining labeled fields
        labels = soup.find_all('div', class_='ctg-dtvt-label')
        for label in labels:
            label_text = label.get_text(strip=True)
            if label_text in result:
                content_div = label.find_next_sibling('div', class_='ctg-dtvt-content')
                if content_div:
                    result[label_text] = clean_text(content_div.get_text(separator=' ', strip=True))

        return result

    except Exception as e:
        print(f"[Error] {e} — {url}")
        return {
            'titre_notice': f"[Error] {e}",
            'Urheber': '',
            'Medium': '',
            'Titel': '',
            'Beteiligt': '',
            'Enthalten in': '',
            'Inhalt': ''
        }


def main(input_path: str = 'input/toc.tsv',
         output_path: str = 'output/output.tsv',
         limit: int = None,
         sleep_range: tuple = (0.5, 0.9),
         max_workers: int = 8):
    """
    Main function to orchestrate scraping and saving of results.

    :param input_path: Path to the input TSV file.
    :param output_path: Path to the output TSV file.
    :param limit: Maximum number of entries to process (None = all).
    :param sleep_range: Range of delays between requests, in seconds.
    :param max_workers: Number of threads for concurrent requests.
    """
    df = load_dataframe(input_path, limit)
    results = []

    print(f" Starting scraping ({len(df)} entries)...\n")

    # Use ThreadPoolExecutor for concurrent scraping
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_url = {
            executor.submit(extract_all_fields, url): url
            for url in df['url']
        }

        for future in tqdm(as_completed(future_to_url), total=len(df), desc="Scraping notices", unit="url"):
            result = future.result()
            results.append(result)
            time.sleep(random.uniform(*sleep_range))  # Random delay to reduce server load

    result_df = pd.DataFrame(results)
    final_df = pd.concat([df.reset_index(drop=True), result_df], axis=1)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    final_df.to_csv(output_path, sep='\t', index=False, encoding='utf-8')
    print(f" Results saved to: {output_path}")


if __name__ == '__main__':
    main(limit=None)
