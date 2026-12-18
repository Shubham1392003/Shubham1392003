"""Fetch public GitHub data without third-party dependencies. Keep generated JSON local."""
import json
import os
import time
from collections import Counter
from datetime import date
from urllib.request import Request, urlopen
from urllib.error import URLError
from common import save
from config import USERNAME

QUERY = """
query($login: String!, $cursor: String, $first: Boolean!) {
  user(login: $login) {
    login
    createdAt
    followers { totalCount }
    contributionsCollection @include(if: $first) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
    repositories(first: 50, after: $cursor, ownerAffiliations: [OWNER], privacy: PUBLIC) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        isFork stargazerCount
        languages(first: 30, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""
def fetch(cursor):
    body = dict(query=QUERY, variables=dict(login=USERNAME, cursor=cursor, first=cursor is None))
    req = Request("https://api.github.com/graphql", json.dumps(body).encode(), headers={
        "Content-Type":"application/json", "User-Agent":"profile-art",
        "Authorization":"Bearer " + os.environ["GITHUB_TOKEN"]})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=35) as response:
                payload = json.load(response)
            if payload.get("errors"):
                raise RuntimeError(payload["errors"][0]["message"])
            user = payload["data"]["user"]
            if not user or user["login"].lower() != USERNAME.lower():
                raise ValueError("GitHub login mismatch")
            return user
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt+1))

def calendar(weeks):
    levels = ["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"]
    days = [dict(date=d["date"],count=d["contributionCount"],level=levels.index(d["contributionLevel"]))
            for w in weeks for d in w["contributionDays"]]
    if not days:
        raise ValueError("Empty calendar")
    days.sort(key=lambda d: d['date'])
    longest = run = 0
    weekdays = Counter()
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
        weekdays[date.fromisoformat(d['date']).strftime('%A')] += d['count']
    current = 0
    for d in reversed(days if days[-1]['count'] else days[:-1]):
        if not d["count"]:
            break
        current += 1
    total = sum(d["count"] for d in days)
    stats = dict(total=total, current_streak=current, longest_streak=longest,
                 best_day=max(days,key=lambda d:d['count']),
                 active_days=sum(bool(d['count']) for d in days),
                 busiest_weekday=weekdays.most_common(1)[0][0] if total else "—",
                 range=[days[0]['date'],days[-1]['date']])
    return dict(username=USERNAME, days=days, stats=stats)

def main():
    user = fetch(None)
    activity = calendar(user['contributionsCollection']['contributionCalendar']['weeks'])
    repo_page = user['repositories']
    stars, langs = 0, Counter()
    while True:
        for repo in repo_page['nodes']:
            if repo['isFork']:
                continue
            stars += repo['stargazerCount']
            for edge in repo['languages']['edges']:
                langs[edge['node']['name']] += edge['size']
        if not repo_page['pageInfo']['hasNextPage']:
            break
        repo_page = fetch(repo_page['pageInfo']['endCursor'])['repositories']
    save("profile.json", dict(created_at=user['createdAt'],public_repos=repo_page['totalCount'],
         followers=user['followers']['totalCount'], stars=stars, languages=dict(langs.most_common())))
    save("contributions.json",activity)

if __name__ == "__main__":
    main()
