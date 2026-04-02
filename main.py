import os
import time
import random
import pandas as pd
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- CONFIGURATION ---
INPUT_FILE = 'input/input.tsv'
OUTPUT_FILE = 'output/final_results.tsv'
MAX_WORKERS = 1  # Pour Marbach, 1 est plus sûr pour éviter le ban IP


# ---------------------

def get_session():
    session = requests.Session()
    retry = Retry(
        total=5,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504]
    )
    session.mount('https://', HTTPAdapter(max_retries=retry))
    return session


def scrape_marbach(session, url):
    """Extrait les champs et gère les erreurs proprement."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    }

    # On définit les colonnes cibles
    new_fields = {k: '' for k in
                  ['titre_notice', 'Urheber', 'Medium', 'Titel', 'Beteiligt', 'Enthalten in', 'Inhalt', 'Erschienen']}

    try:
        # Délai aléatoire pour simuler un humain
        time.sleep(random.uniform(2.0, 4.5))

        response = session.get(url, headers=headers, timeout=25)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'lxml')

        # Titre principal
        title_box = soup.select_one('.ctg-dvh-main')
        if title_box:
            new_fields['titre_notice'] = title_box.get_text(strip=True)

        # Extraction des labels (Urheber, Medium, etc.)
        labels = soup.find_all('div', class_='ctg-dtvt-label')
        for label in labels:
            label_text = label.get_text(strip=True).replace(':', '')
            content_div = label.find_next_sibling('div', class_='ctg-dtvt-content')
            if content_div and label_text in new_fields:
                new_fields[label_text] = " ".join(content_div.get_text(separator=' ', strip=True).split())

        return new_fields
    except Exception as e:
        print(f" ! Erreur sur {url}: {e}")
        return {k: f"[Error]" for k in new_fields}


def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Erreur : {INPUT_FILE} introuvable.")
        return

    # 1. Chargement du fichier source complet
    df_input = pd.read_csv(INPUT_FILE, sep='\t')

    # 2. Gestion de la reprise (Checkpoint)
    processed_ids = set()
    if os.path.exists(OUTPUT_FILE):
        # On utilise 'id' comme clé unique pour savoir où on en est
        df_existing = pd.read_csv(OUTPUT_FILE, sep='\t', usecols=['id'])
        processed_ids = set(df_existing['id'].astype(str).tolist())
        print(f"--> Reprise : {len(processed_ids)} lignes déjà traitées.")

    # 3. Filtrage des lignes restantes
    df_todo = df_input[~df_input['id'].astype(str).isin(processed_ids)]
    print(f"--> Reste à traiter : {len(df_todo)} / {len(df_input)}")

    session = get_session()

    # 4. Boucle de scraping ligne par ligne
    # On itère sur les lignes pour garder TOUTES les colonnes d'origine
    for index, row in df_todo.iterrows():
        url = row['url']
        current_id = row['id']

        print(f"[{current_id}] Scraping : {url}...", end=" ", flush=True)

        # On récupère les nouvelles infos
        scraped_data = scrape_marbach(session, url)

        # On fusionne la ligne d'origine avec les nouvelles infos
        # .to_dict() transforme la ligne Pandas en dictionnaire, ** fusionne les deux
        final_row_dict = {**row.to_dict(), **scraped_data}
        df_final_row = pd.DataFrame([final_row_dict])

        # 5. Écriture immédiate (Append)
        file_exists = os.path.isfile(OUTPUT_FILE)
        df_final_row.to_csv(
            OUTPUT_FILE,
            mode='a',
            sep='\t',
            index=False,
            header=not file_exists,
            encoding='utf-8'
        )
        print("✅")

        # Petite pause toutes les 100 lignes pour laisser le serveur souffler
        if (index + 1) % 100 == 0:
            print("\n--- PAUSE DE SÉCURITÉ (60s) ---")
            time.sleep(60)


if __name__ == "__main__":
    main()