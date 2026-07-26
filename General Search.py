import requests
import datetime
import pytz

# AniList GraphQL endpoint
url = "https://graphql.anilist.co"

# === CONFIGURATION ===
local_time = pytz.timezone("Australia/Brisbane")
preferred_name = "english"  # fixed spelling
STATUS = "RELEASING"
SORT = ["START_DATE_DESC"]
page = 1
perPage = 100
# =====================

# GraphQL query to get currently airing anime
query = """
query ($page: Int, $perPage: Int, $status: MediaStatus, $sort: [MediaSort]) {
  Page(page: $page, perPage: $perPage) {
    media(status: $status, type: ANIME, sort: $sort, format: TV) {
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
    "status": STATUS,
    "sort": SORT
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
        if next_ep:
            air_time_utc = datetime.datetime.fromtimestamp(next_ep["airingAt"], pytz.UTC)
            self.air_date = air_time_utc.astimezone(local_time)

    def __str__(self):
        output = f"Title: {self.title}\nEpisodes: {self.episodes or 'Unknown'}\nId: {self.id}\n"
        if self.next_ep:
            output += f"Next Episode: {self.next_ep['episode']}\n"
            output += f"Release Date: {self.air_date.strftime('%d / %m / %Y')}\n\n"
        output += f"All Titles: {list(self.titles.values())}"
        return output


animes = []
for anime in data["data"]["Page"]["media"]:
    animes.append(Anime(anime["id"], anime["title"], anime["nextAiringEpisode"], anime["episodes"]))
with open('animes.txt', 'w') as file:
  for anime in animes:
      file.write("================================\n")
      file.write(str(anime)+"\n")
      file.write("================================\n")
