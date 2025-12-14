# Election Scraper

Tento projekt slouží k extrakci výsledků voleb do Poslanecké sněmovny ČR 2017 z webu volby.cz.

## Instalace knihoven
```bash
pip install -r requirements.txt
```

## Spuštění projektu

Program se spouští s 2 argumenty:
1. URL územního celku
2. Název výstupního CSV souboru
```bash
python main.py "" "vysledky.csv"
```

## Ukázka použití
```bash
python main.py "https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=11&xnumnuts=6204" "vysledky_breclav.csv"
```

## Výstup

Program vytvoří CSV soubor s těmito sloupci:
- kód obce
- název obce
- voliči v seznamu
- vydané obálky
- platné hlasy
- hlasy pro jednotlivé strany (26 sloupců)
```

---

### ✅ **2. Zkontroluj `requirements.txt`**

Měl by obsahovat:
```
beautifulsoup4
requests