# EDIT THIS
# =============
shows = {
    "Hero Without a Class: Who Even Needs Skills?!": 169969, 
    "The Banished Court Magician Aims to Become the Strongest": 188487,
    "Let This Grieving Soul Retire Cour 2": 185801
}
# =============

import json

data = {"animes":[]}

for title, id in shows.items():
    data["animes"].append({
        "title": title,
        "id": id,
        "watched_ep": 0,
        "favourite": False
        })

with open("current_animes.json", "w") as file:
    file.write(json.dumps(data, indent=4))
