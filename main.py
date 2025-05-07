import pandas as pd
import requests
from bs4 import BeautifulSoup
import os
import time
import random
from tqdm import tqdm

def load_dataframe(tsv_path, limit=100):
    df = pd.read_csv(tsv_path, sep='\t')
    df = df.dropna(subset=['url'])
    return df.head(limit) if limit else df

def clean_text(text):
    return " ".join(text.split()) if text else ""

def extract_all_fields(url):
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; MyScraper/1.0; +http://example.com/bot)"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'lxml')

        result = {
            'titre_notice': '',
            'Urheber': '',
            'Medium': '',
            'Titel': '',
            'Beteiligt': '',
            'Enthalten in': '',
            'Inhalt': ''
        }

        div_main = soup.find('div', class_='ctg-dvh-main')
        if div_main:
            result['titre_notice'] = clean_text(div_main.get_text(separator=' ', strip=True))

        medium = soup.find('span', class_='field-facet_medium')
        if medium:
            result['Medium'] = clean_text(medium.get_text(separator=' ', strip=True))

        labels = soup.find_all('div', class_='ctg-dtvt-label')
        for label in labels:
            label_text = label.get_text(strip=True)
            if label_text in result:
                content_div = label.find_next_sibling('div', class_='ctg-dtvt-content')
                if content_div:
                    result[label_text] = clean_text(content_div.get_text(separator=' ', strip=True))

        return result

    except Exception as e:
        print(f"[Erreur] {e} — {url}")
        return {
            'titre_notice': f"[Erreur] {e}",
            'Urheber': '',
            'Medium': '',
            'Titel': '',
            'Beteiligt': '',
            'Enthalten in': '',
            'Inhalt': ''
        }

def main(input_path='input/toc.tsv', output_path='output/output.tsv', limit=100, sleep_range=(1.0, 1.5)):
    df = load_dataframe(input_path, limit)
    results = []

    print("📥 Démarrage du scraping...\n")

    for url in tqdm(df['url'], desc="Scraping des notices", unit="url"):
        results.append(extract_all_fields(url))
        time.sleep(random.uniform(*sleep_range))  # pause aléatoire pour éviter de se faire bannir

    result_df = pd.DataFrame(results)
    final_df = pd.concat([df.reset_index(drop=True), result_df], axis=1)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    final_df.to_csv(output_path, sep='\t', index=False)
    print(f"\n✅ Résultats sauvegardés dans : {output_path}")

if __name__ == '__main__':
    main(limit=100)
