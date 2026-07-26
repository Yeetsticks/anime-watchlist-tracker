import requests
import datetime
import pytz
import json

# AniList GraphQL endpoint
url = "https://graphql.anilist.co"

# === CONFIGURATION ===
local_time = pytz.timezone("Australia/Brisbane")
preferred_name = "english"  
SORT = ["START_DATE_DESC"]
page = 1
perPage = 10000

with open("current_animes.json", "r") as file:
  local_data = json.loads(file.read())

ids = []
for anime in local_data["animes"]:
    ids.append(anime["id"])
# =====================

# GraphQL query
query = """
query ($page: Int, $perPage: Int, $sort: [MediaSort], $ids:[Int]) {
  Page(page: $page, perPage: $perPage) {
    media(type: ANIME, sort: $sort, id_in: $ids) {
      id
      title {
        romaji
        english
      }
      episodes
      nextAiringEpisode {
        episode
        airingAt
      }
    }
  }
}
"""

variables = {
    "page": page, 
    "perPage": perPage,
    "sort": SORT,
    "ids": ids
    }
# Send the request
response = requests.post(url, json={'query': query, 'variables': variables})
response.raise_for_status()
data = response.json()

class Anime:
    def __init__(self, id, titles, next_ep, episodes):
        self.id = id
        self.title = titles[preferred_name] or titles["romaji"]
        self.titles = titles
        self.episodes = episodes
        self.next_ep = next_ep
        self.hours_until = 1000
        self.local_data = next(anime for anime in local_data["animes"] if anime["id"] == self.id)
        self.unwatched_episodes = not self.local_data["watched_ep"] == self.next_ep["episode"]-1
        if next_ep:
            air_time_utc = datetime.datetime.fromtimestamp(next_ep["airingAt"], pytz.UTC)
            self.air_date = air_time_utc.astimezone(local_time)

            self.time_until = self.air_date - datetime.datetime.now(local_time)
            self.hours_until = ((self.time_until.days * 24) + (self.time_until.seconds//3600))

    def __str__(self):
        output = ""
        favourite_star = ""
        if self.local_data["favourite"]:
                favourite_star += "☆ "
        output += f"## {self.title} {favourite_star}\n- Episodes: {self.episodes or 'Unknown'}\n- Id: {self.id}\n"
        if self.next_ep:
            output += f"- Next Episode: {self.next_ep['episode']}\n"
            if self.unwatched_episodes:
                output += f"- Last Episode Watched: {self.local_data['watched_ep']}\n"
            output += f"- Episode Release Date: {self.air_date.strftime('%d / %m / %Y')}\n\n"
            output += f"- Time Until Release: {self.time_until.days}d {self.time_until.seconds//3600}h ({self.__call__()})\n\n"
            
        output += f"All Titles: {list(self.titles.values())}"
        return output
    
    def __call__(self):
        days = (self.time_until.days * 24)
        hours = (self.time_until.seconds//3600)

        unwatched_boost = 0

        if self.unwatched_episodes:
            unwatched_boost = (self.next_ep["episode"]- self.local_data["watched_ep"]) * -120

        favourite_boost = - (int(self.local_data["favourite"]) * 250)

        return days + hours + favourite_boost + unwatched_boost

#Store the animes as the Anime class
animes = []
for anime in data["data"]["Page"]["media"]:
    animes.append(Anime(anime["id"], anime["title"], anime["nextAiringEpisode"], anime["episodes"]))

#Sorting the animes by the custom sortning
animes_sorted = sorted(animes, key=lambda p: p())

with open("Animes.md", "w", encoding="utf-8") as file:
  file.write("Last Updated: "+datetime.datetime.now(local_time).strftime("%d/%m/%Y, %H:%M:%S")+"\n")
  for anime in animes_sorted:
      #file.write("================================\n")
      file.write(str(anime)+"\n")
      #file.write("================================\n")
