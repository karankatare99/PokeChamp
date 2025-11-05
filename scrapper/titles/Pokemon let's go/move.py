import requests
from bs4 import BeautifulSoup


def scrape_moves_letsgo(pokemon_name):
    url = f"https://pokemondb.net/pokedex/{pokemon_name.lower()}/moves/7#tab-moves-17"
    resp = requests.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    moves_section = soup.find("div", id="tab-moves-17")
    if not moves_section:
        raise ValueError(f"No Let's Go moves section found for {pokemon_name}")

    def parse_num(val):
        val = val.strip().replace("—", "")
        return int(val) if val.isdigit() else None

    # --- Level-Up Moves ---
    levelup_moves = []
    levelup_table = moves_section.find("table", class_="data-table")
    if levelup_table:
        for tr in levelup_table.select("tbody tr"):
            tds = tr.find_all("td")
            if len(tds) < 6:
                continue
            level_text = tds[0].get_text(strip=True)
            level = int(level_text) if level_text.isdigit() else None
            move_name = tds[1].get_text(strip=True)
            move_type = tds[2].get_text(strip=True)
            cat_img = tds[3].find("img")
            category = cat_img["alt"].strip() if cat_img else None
            power = parse_num(tds[4].get_text())
            accuracy = parse_num(tds[5].get_text())
            levelup_moves.append({
                "level": level,
                "move": move_name,
                "type": move_type,
                "category": category,
                "power": power,
                "accuracy": accuracy
            })

    # --- Moves Learnt on Evolution ---
    evo_moves = []
    evo_header = moves_section.find("h3", string="Moves learnt on evolution")
    if evo_header:
        evo_table = evo_header.find_next("table", class_="data-table")
        if evo_table:
            for tr in evo_table.select("tbody tr"):
                tds = tr.find_all("td")
                if len(tds) < 5:
                    continue
                move_name = tds[0].get_text(strip=True)
                move_type = tds[1].get_text(strip=True)
                cat_img = tds[2].find("img")
                category = cat_img["alt"].strip() if cat_img else None
                power = parse_num(tds[3].get_text())
                accuracy = parse_num(tds[4].get_text())
                evo_moves.append({
                    "move": move_name,
                    "type": move_type,
                    "category": category,
                    "power": power,
                    "accuracy": accuracy
                })

    # --- TM Moves ---
    tm_moves = []
    tm_header = moves_section.find("h3", string="Moves learnt by TM")
    if tm_header:
        tm_table = tm_header.find_next("table", class_="data-table")
        if tm_table:
            for tr in tm_table.select("tbody tr"):
                tds = tr.find_all("td")
                if len(tds) < 6:
                    continue
                tm_no = tds[0].get_text(strip=True)
                move_name = tds[1].get_text(strip=True)
                move_type = tds[2].get_text(strip=True)
                cat_img = tds[3].find("img")
                category = cat_img["alt"].strip() if cat_img else None
                power = parse_num(tds[4].get_text())
                accuracy = parse_num(tds[5].get_text())
                tm_moves.append({
                    "tm": tm_no,
                    "move": move_name,
                    "type": move_type,
                    "category": category,
                    "power": power,
                    "accuracy": accuracy
                })

    return {
        "levelup_moves": levelup_moves,
        "evo_moves": evo_moves,
        "tm_moves": tm_moves
    }


# ----------------- MAIN -----------------
if __name__ == "__main__":
    name = "lucario"
    try:
        data = scrape_moves_letsgo(name)
        print(f"=== Moves for {name.title()} (Let's Go) ===")

        print("\n--- Level-Up Moves ---")
        for move in data["levelup_moves"]:
            print(move)

        print("\n--- Evolution Moves ---")
        for move in data["evo_moves"]:
            print(move)

        print("\n--- TM Moves ---")
        for move in data["tm_moves"]:
            print(move)

    except Exception as e:
        print("Error:", e)