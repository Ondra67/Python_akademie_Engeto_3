"""
main.py: Election scrapper
author: Ondrej Divacky
email: ondrej.divacky@gmail.com
"""

import sys
import requests
from bs4 import BeautifulSoup
import csv
from typing import Optional, List, Tuple, Dict

def zpracuj_argumenty() -> Optional[Tuple[str, str]]:
    """
    Zpracuje argumenty z prikazove radky.
    
    Returns:
        Optional[Tuple[str, str]]: (url, output_file) nebo None
    """
    if len(sys.argv) != 3:
        print("Chyba: Program vyzaduje 2 argumenty!")
        return None
    
    url, output_file = sys.argv[1], sys.argv[2]
    
    if "volby.cz" not in url:
        print("Chyba: Neplatna URL!")
        return None
    
    return url, output_file

def stahni_stranku(url: str) -> Optional[BeautifulSoup]:
    """
    Stahne a parsuje HTML stranku.
    
    Args:
        url: URL adresa stranky
    
    Returns:
        BeautifulSoup objekt nebo None
    """
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        response.raise_for_status()
        return BeautifulSoup(response.text, 'html.parser')
    except:
        return None

def ziskej_seznam_obci(soup: BeautifulSoup) -> List[Tuple[str, str, str]]:
    """
    Ziska seznam obci z hlavni stranky.
    
    Args:
        soup: Parsovany HTML objekt
    
    Returns:
        Seznam (kod_obce, nazev_obce, url_detailu)
    """
    obce = []
    tabulky = soup.find_all('table', {'class': 'table'})
    
    if not tabulky:
        return []
    
    for radek in tabulky[0].find_all('tr'):
        bunky = radek.find_all('td')
        
        if len(bunky) < 3:
            continue
        
        kod = bunky[0].get_text(strip=True)
        nazev = bunky[1].get_text(strip=True)
        
        if not kod or not nazev:
            continue
        
        odkaz = bunky[0].find('a')
        if odkaz and odkaz.get('href'):
            url = "https://www.volby.cz/pls/ps2017nss/" + odkaz['href']
            obce.append((kod, nazev, url))
    
    return obce

def ziskej_detail_obce(url: str) -> Optional[Dict]:
    """
    Ziska volebni data pro obec.
    Args:
        url: URL detailu obce
    Returns:
        Slovnik s volebnimi daty nebo None
    """
    soup = stahni_stranku(url)
    if not soup:
        return None
    
    tabulky = soup.find_all('table', {'class': 'table'})
    if len(tabulky) < 2:
        return None
    
    data = {}
    
    for radek in tabulky[0].find_all('tr'):
        bunky = radek.find_all('td')
        if len(bunky) == 9:
            data['volici_v_seznamu'] = bunky[3].get_text(strip=True).replace('\xa0', '')
            data['vydane_obalky'] = bunky[4].get_text(strip=True).replace('\xa0', '')
            data['platne_hlasy'] = bunky[7].get_text(strip=True).replace('\xa0', '')
            break
    
    strany = {}
    for tabulka in tabulky[1:]:
        for radek in tabulka.find_all('tr'):
            bunky = radek.find_all('td')
            if len(bunky) >= 3:
                nazev = bunky[1].get_text(strip=True)
                hlasy = bunky[2].get_text(strip=True).replace('\xa0', '').replace(' ', '')
                if nazev and hlasy.isdigit():
                    strany[nazev] = hlasy
    
    data['strany'] = strany
    return data

def uloz_do_csv(data: List[Dict], output_file: str) -> None:
    """
    Ulozi data do CSV souboru.
    Args:
        data: Seznam dat obci
        output_file: Nazev vystupniho souboru
    """
    if not data:
        print("Zadna data k ulozeni")
        return
    
    vsechny_strany = set()
    for obec_data in data:
        vsechny_strany.update(obec_data['strany'].keys())
    
    vsechny_strany = sorted(vsechny_strany)
    hlavicka = ['kod', 'nazev', 'volici_v_seznamu', 'vydane_obalky', 
                'platne_hlasy'] + vsechny_strany
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(hlavicka)
        
        for obec_data in data:
            radek = [obec_data['kod'], obec_data['nazev'], 
                    obec_data['volici_v_seznamu'], obec_data['vydane_obalky'],
                    obec_data['platne_hlasy']]
            
            for strana in vsechny_strany:
                radek.append(obec_data['strany'].get(strana, '0'))
            
            writer.writerow(radek)
    
    print(f"Data ulozena do: {output_file}")

def main() -> None:
    """Hlavni funkce programu."""
    argumenty = zpracuj_argumenty()
    if not argumenty:
        sys.exit(1)
    
    url, output_file = argumenty
    
    print("Stahuji data z URL...")
    soup = stahni_stranku(url)
    
    if not soup:
        print("Chyba pri stahovani")
        sys.exit(1)
    
    obce = ziskej_seznam_obci(soup)
    print(f"Nalezeno {len(obce)} obci")
    
    vysledky = []
    
    for i, (kod, nazev, url_detail) in enumerate(obce, 1):
        print(f"Zpracovavam {i}/{len(obce)}: {nazev}...")
        
        detail = ziskej_detail_obce(url_detail)
        
        if detail:
            vysledky.append({
                'kod': kod,
                'nazev': nazev,
                'volici_v_seznamu': detail.get('volici_v_seznamu', '0'),
                'vydane_obalky': detail.get('vydane_obalky', '0'),
                'platne_hlasy': detail.get('platne_hlasy', '0'),
                'strany': detail.get('strany', {})
            })
        else:
            print(f"  Chyba pri ziskavani dat pro {nazev}")
    
    uloz_do_csv(vysledky, output_file)
    print(f"\nHotovo! Zpracovano {len(vysledky)} obci")

if __name__ == "__main__":
    main()