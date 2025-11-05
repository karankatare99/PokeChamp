import requests
from bs4 import BeautifulSoup
import re


def scrape_pokemon(pokemon_name):
    url = f"https://pokemondb.net/pokedex/{pokemon_name.lower()}"
    resp = requests.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    # --- Pokédex data section ---
    section = soup.find("h2", string="Pokédex data")
    if not section:
        raise ValueError(f"Could not find Pokédex data section for {pokemon_name}")
    table = section.find_next("table")
    if not table:
        raise ValueError(f"Could not find data table for {pokemon_name}")

    def get_value(header):
        row = table.find("th", string=header)
        return row.find_next("td") if row else None

    name = soup.find("h1").text.strip()
    national_no_text = get_value("National №").text.strip() if get_value("National №") else ""
    national_no = national_no_text.replace("#", "").zfill(4)

    types = []
    type_row = table.find("th", string="Type")
    if type_row:
        types = [a.text.strip() for a in type_row.find_next("td").find_all("a")]
    type1 = types[0] if len(types) >= 1 else None
    type2 = types[1] if len(types) >= 2 else None

    species = get_value("Species").text.strip() if get_value("Species") else None

    height_text = get_value("Height").text.strip() if get_value("Height") else ""
    m = re.match(r"([\d\.]+.*?m)\s*\((.*?)\)", height_text)
    height = {
        "metric": m.group(1) if m else height_text,
        "imperial": m.group(2) if m else None
    }

    weight_text = get_value("Weight").text.strip() if get_value("Weight") else ""
    m2 = re.match(r"([\d\.]+.*?kg)\s*\((.*?)\)", weight_text)
    weight = {
        "metric": m2.group(1) if m2 else weight_text,
        "imperial": m2.group(2) if m2 else None
    }

    # --- Abilities ---
    abilities_cell = get_value("Abilities")
    normal_abilities = []
    hidden_ability = None
    if abilities_cell:
        links = abilities_cell.find_all("a")
        for a in links:
            following = "".join(
                sib.get_text() if hasattr(sib, "get_text") else str(sib)
                for sib in a.next_siblings
            ).strip()
            if "hidden ability" in following.lower():
                hidden_ability = a.text.strip()
            else:
                normal_abilities.append(a.text.strip())
        if len(links) == 2 and len(normal_abilities) == 1 and hidden_ability is None:
            hidden_ability = links[1].text.strip()

    ability1 = normal_abilities[0] if len(normal_abilities) > 0 else None
    ability2 = normal_abilities[1] if len(normal_abilities) > 1 else None
    abilities = {
        "ability1": ability1,
        "ability2": ability2,
        "hidden_ability": hidden_ability
    }

    # --- Training section ---
    ev_yield = {}
    catch_rate = None
    base_friendship = None
    base_exp = None
    growth_rate = None

    training_header = soup.find("h2", string="Training")
    if training_header:
        training_table = training_header.find_next("table", class_="vitals-table")
        if training_table:
            row_ev = training_table.find("th", string="EV yield")
            if row_ev:
                td_ev = row_ev.find_next("td", class_="text") or row_ev.find_next("td")
                ev_text = td_ev.get_text(strip=True)
                parts = [p.strip() for p in ev_text.split(",")]
                for part in parts:
                    m3 = re.match(r"(\d+)\s+(.+)", part)
                    if m3:
                        val = int(m3.group(1))
                        stat = m3.group(2).lower().replace(".", "").replace(" ", "_")
                        ev_yield[stat] = val

            row_cr = training_table.find("th", string="Catch rate")
            if row_cr:
                td_cr = row_cr.find_next("td")
                raw_cr = td_cr.get_text(strip=True)
                m_cr = re.match(r"(\d+)", raw_cr)
                if m_cr:
                    catch_rate = int(m_cr.group(1))

            row_bf = None
            for th in training_table.find_all("th"):
                if "Base Friendship" in th.get_text() or "Base Happiness" in th.get_text():
                    row_bf = th
                    break
            if row_bf:
                td_bf = row_bf.find_next("td")
                if td_bf:
                    raw_bf = td_bf.get_text(strip=True)
                    m_bf = re.match(r"(\d+)", raw_bf)
                    if m_bf:
                        base_friendship = int(m_bf.group(1))

            row_be = training_table.find("th", string=lambda s: s and "Base Exp" in s)
            if row_be:
                td_be = row_be.find_next("td")
                raw_be = td_be.get_text(strip=True)
                m_be = re.match(r"(\d+)", raw_be)
                if m_be:
                    base_exp = int(m_be.group(1))

            row_gr = training_table.find("th", string=lambda s: s and "Growth Rate" in s)
            if row_gr:
                td_gr = row_gr.find_next("td")
                growth_rate = td_gr.get_text(strip=True)

    # --- Breeding section ---
    egg_groups = []
    gender_ratio = None
    egg_cycles = None

    breeding_header = soup.find("h2", string="Breeding")
    if breeding_header:
        breeding_table = breeding_header.find_next("table", class_="vitals-table")
        if breeding_table:
            for th in breeding_table.find_all("th"):
                text = th.get_text()
                td = th.find_next("td")
                if "Egg Groups" in text:
                    if td:
                        egg_groups = [a.text.strip() for a in td.find_all("a")]
                elif "Gender" in text:
                    if td:
                        gender_ratio = td.get_text(strip=True)
                elif "Egg cycles" in text:
                    if td:
                        raw_ec = td.get_text(strip=True)
                        m_ec = re.match(r"(\d+)", raw_ec)
                        if m_ec:
                            egg_cycles = int(m_ec.group(1))

    # --- Base stats section ---
    base_stats = {}
    base_total = None
    stats_header = soup.find("h2", string="Base stats")
    if stats_header:
        stats_table = stats_header.find_next("table", class_="vitals-table")
        if stats_table:
            for tr in stats_table.find_all("tr"):
                th = tr.find("th")
                if not th:
                    continue
                stat_name = th.get_text(strip=True)
                if stat_name in ["HP", "Attack", "Defense", "Sp. Atk", "Sp. Def", "Speed"]:
                    td = tr.find("td", class_="cell-num")
                    if td:
                        base_stats[stat_name.lower().replace('.', '').replace(' ', '_')] = int(td.get_text(strip=True))
                elif stat_name == "Total":
                    td = tr.find("td", class_="cell-num cell-total")
                    if td:
                        base_total = int(td.get_text(strip=True))

    # --- Evolution section ---
    evolution_chain = []
    evo_section = soup.find("div", class_="infocard-list-evo")
    if evo_section:
        def parse_evo_list(evo_div):
            evo_list = []
            children = evo_div.find_all(recursive=False)
            i = 0
            while i < len(children):
                child = children[i]
                if child.name == "div" and "infocard" in child.get("class", []):
                    name_tag = child.select_one(".ent-name")
                    name = name_tag.text.strip() if name_tag else None
                    no_tag = child.select_one(".infocard-lg-data small")
                    national_no = no_tag.text.strip().replace("#", "") if no_tag else None
                    img_tag = child.select_one("img")
                    image = img_tag["src"] if img_tag else None
                    types = [a.text.strip() for a in child.select(".itype")]

                    evo_list.append({
                        "name": name,
                        "national_no": national_no,
                        "types": types,
                        "image": image,
                        "evo_condition": None,
                        "next_evo": []
                    })

                elif child.name == "span" and "infocard-arrow" in child.get("class", []):
                    condition_text = child.get_text(" ", strip=True)
                    if evo_list:
                        evo_list[-1]["evo_condition"] = condition_text
                elif child.name == "span" and "infocard-evo-split" in child.get("class", []):
                    sublists = child.find_all("div", class_="infocard-list-evo", recursive=False)
                    branches = []
                    for sub in sublists:
                        branches.extend(parse_evo_list(sub))
                    if evo_list:
                        evo_list[-1]["next_evo"].extend(branches)
                i += 1
            return evo_list

        evolution_chain = parse_evo_list(evo_section)

    # --- Pokédex entries section (Let's Go only) ---
    pokedex_entries = {}
    entry_header = soup.find("h2", string="Pokédex entries")
    if entry_header:
        entry_table = entry_header.find_next("table", class_="vitals-table")
        if entry_table:
            for tr in entry_table.find_all("tr"):
                game_tag = tr.find("th")
                desc_tag = tr.find("td", class_="cell-med-text")
                if game_tag and desc_tag:
                    game = game_tag.get_text(strip=True)
                    if "Let's Go" in game:
                        desc = desc_tag.get_text(strip=True)
                        pokedex_entries[game] = desc

    # --- Final output dictionary ---
    pokemon_data = {
        "name": name,
        "national_no": national_no,
        "type1": type1,
        "type2": type2,
        "species": species,
        "height": height,
        "weight": weight,
        "abilities": abilities,
        "ev_yield": ev_yield,
        "catch_rate": catch_rate,
        "base_friendship": base_friendship,
        "base_exp": base_exp,
        "growth_rate": growth_rate,
        "egg_groups": egg_groups,
        "gender_ratio": gender_ratio,
        "egg_cycles": egg_cycles,
        "base_stats": base_stats,
        "base_total": base_total,
        "evolution_chain": evolution_chain,
        "pokedex_entries": pokedex_entries
    }

    return pokemon_data


if __name__ == "__main__":
    names = ["pikachu", "lucario", "gengar"]
    for nm in names:
        try:
            data = scrape_pokemon(nm)
            print(f"\n=== {nm.upper()} ===")
            print(data)
        except Exception as e:
            print("Error for", nm, ":", e)