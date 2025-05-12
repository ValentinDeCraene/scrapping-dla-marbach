# DLA Marbach Notice Scraper

This Python script automates the scraping of structured bibliographic metadata from the **Deutsches Literaturarchiv Marbach** (DLA) online catalog. It is optimized for retrieving records between the years 1976 and 1990 from a TSV list of URLs.

---

## 📌 Features

- Filters input entries by publication year (1976–1990).
- Extracts key metadata fields from each URL:
  - `titre_notice`, `Urheber`, `Medium`, `Titel`, `Beteiligt`, `Enthalten in`, `Inhalt`
- Supports **concurrent requests** via multi-threading for faster execution.
- Includes:
  - User-agent
  - Retry mechanism with backoff
  - UTF-8 encoding support for German special characters (ä, ö, ü, ß)
  - Randomized delay between requests to avoid overloading the server

---

## ⚙️ Requirements

Install the required Python packages with:

```bash
pip install -r requirements.txt
