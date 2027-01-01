"""Fetch public profile data through the authenticated GitHub CLI."""
import json
import subprocess
import time
from collections import Counter
from datetime import date, timedelta

USER = "wujianyu-type"


def query(body, **variables):
    args = ["gh", "api", "graphql", "-f", "query=" + body]
    for name, value in variables.items():
        if value is not None:
            args.extend(["-f", f"{name}={value}"])
    for attempt in range(3):
        try:
            payload = json.loads(subprocess.check_output(args, timeout=60))
            if payload.get("errors"):
                raise ValueError(payload["errors"])
            return payload["data"]
        except (subprocess.SubprocessError, ValueError):
            if attempt == 2:
                raise
            time.sleep(4 * (attempt + 1))


def pull_requests():
    # Split by creation date before the GitHub search pagination limit.
    def collect(start, end):
        term = f"author:{USER} is:pr is:public created:{start}..{end}"
        cursor = None
        result = {}
        while True:
            page = query("""
                query($term:String!, $cursor:String) {
                  search(type:ISSUE,query:$term,first:100,after:$cursor) {
                    issueCount pageInfo{hasNextPage endCursor}
                    nodes{ ... on PullRequest{id merged repository{nameWithOwner}} }
                  }
                }""", term=term, cursor=cursor)["search"]
            if page["issueCount"] > 1000:
                if start == end:
                    raise ValueError("Search limit reached in a single day")
                mid = start + (end - start) // 2
                return collect(start, mid) | collect(mid + timedelta(days=1), end)
            result.update((row["id"], row) for row in page["nodes"])
            if not page["pageInfo"]["hasNextPage"]:
                break
            cursor = page["pageInfo"]["endCursor"]
        if len(result) != page["issueCount"]:
            raise ValueError("Incomplete PR results")
        return result

    return collect(date(2008, 1, 1), date.today() + timedelta(days=1)).values()


def fetch():
    calendar = query("""
        query($user:String!) {
          user(login:$user){contributionsCollection{
            contributionCalendar{totalContributions weeks{
              contributionDays{date weekday contributionCount contributionLevel}
            }}
          }}
        }""", user=USER)["user"]["contributionsCollection"]["contributionCalendar"]
    languages = Counter()
    stars = repos = 0
    cursor = None
    while True:
        page = query("""
            query($user:String!, $cursor:String) {
              user(login:$user) {
                repositories(first:50,after:$cursor,ownerAffiliations:OWNER,
                             privacy:PUBLIC,isFork:false) {
                  totalCount pageInfo{hasNextPage endCursor}
                  nodes{stargazerCount languages(first:100){
                    totalSize edges{size node{name}}
                  }}
                }
              }
            }""", user=USER, cursor=cursor)["user"]["repositories"]
        for repo in page["nodes"]:
            repos += 1
            stars += repo["stargazerCount"]
            data = repo["languages"]
            if sum(item["size"] for item in data["edges"]) != data["totalSize"]:
                raise ValueError("Incomplete language breakdown")
            for item in data["edges"]:
                languages[item["node"]["name"]] += item["size"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    prs = list(pull_requests())
    if not languages or not prs or repos != page["totalCount"]:
        raise ValueError("Incomplete profile")
    external = {p["repository"]["nameWithOwner"].lower() for p in prs}
    external = {repo for repo in external if not repo.startswith(USER.lower() + "/")}
    return dict(prs=len(prs), merged=sum(p["merged"] for p in prs),
                external=len(external), repos=repos, stars=stars,
                languages=dict(languages), calendar=calendar)
