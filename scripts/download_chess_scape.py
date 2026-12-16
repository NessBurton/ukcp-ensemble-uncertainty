# PURPOSE: Download CHESS-SCAPE data from the internet and save it to a local file.

# ---------------------------------------------------
# set up imports needed to download and save the data
# ---------------------------------------------------

import time # adds delay between requests to avoid overwhelming the server
from pathlib import Path # provides an object-oriented interface for working with file paths
from urllib.parse import urljoin, urlparse # provides functions for manipulating URLs
import requests # allows sending HTTP requests to download data
from bs4 import BeautifulSoup # allows parsing HTML content to extract links
from tqdm import tqdm # provides a progress bar for long-running operations

# --------------------------------------------------------------
# configure the URL and local file path for downloading the data
# --------------------------------------------------------------

# start from this subfolder of the CHESS-SCAPE data repository
crawl_root = "https://data.ceda.ac.uk/badc/deposited2021/chess-scape/data"
# local directory to save the downloaded data
dir_data = Path("data-raw/chess-scape") 
# create the local directory if it doesn't exist
dir_data.mkdir(parents=True, exist_ok=True) 
# keep a file only if it contains all of these strings
include = ["pr", ".nc", "annual"]

# only go through this many levels of subfolders when crawling the website
max_depth = 5
# list files and sizes only, no download, if True
dry_run = True
# don't be mean to the server, define seconds to wait between requests
pause = 0.5
# number of times to retry a failed request 
retries = 3 
timeout = 60 

session = requests.Session() # create a session to persist certain parameters across requests
session.headers.update({"User-Agent": "chess-scape-download-script/0.1"}) # set a custom User-Agent header to identify the script to the server

# ------------------------
# crawl directory listings
# ------------------------

# find all files in the directory listing, recursively, up to max_depth levels deep
def list_links(url):
    """Return absolute URLs of the entries on one directory-listing page."""
    r = session.get(url, timeout=timeout)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")


    links = [] 
    for a in soup.find_all("a", href=True):
        href = a["href"]
        # skip sort links, anchors, and absolute links to other places
        if href.startswith(("?", "#", "mailto:")):
            continue
        full = urljoin(url, href)
        # only keep links that sit below the current folder (skips "parent directory")
        if full.startswith(url) and full != url:
            links.append(full)
    return links

def crawl(url, depth=0):
    """Recursively yield file URLs below `url`."""
    if depth > max_depth:
        return
    time.sleep(pause)
    for link in list_links(url):
        if link.endswith("/"):
            yield from crawl(link, depth + 1)
        else:
            yield link


def keep(url):
    """Filter on the file name using INCLUDE / EXCLUDE."""
    name = Path(urlparse(url).path).name
    return all(s in name for s in include)

# ------------------------------
# check sizes before downloading
# ------------------------------

def remote_size(url):
    """File size in bytes from a HEAD request (None if the server doesn't say)."""
    r = session.head(url, timeout=timeout, allow_redirects=True)
    r.raise_for_status()
    size = r.headers.get("Content-Length")
    return int(size) if size else None
