import requests
from bs4 import BeautifulSoup

url = "https://data.ceda.ac.uk/badc/deposited2021/chess-scape/data/rcp26_bias-corrected/01/annual/"
r = requests.get(url, timeout=(10, 120))
print(r.status_code, r.url)           # did it redirect somewhere else?
print(len(r.text))
soup = BeautifulSoup(r.text, "html.parser")
hrefs = [a["href"] for a in soup.find_all("a", href=True)]
print(len(hrefs))
print(hrefs[:15])
print(r.text[:500])

for h in hrefs[15:]:
    print(h)