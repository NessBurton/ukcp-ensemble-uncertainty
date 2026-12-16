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
crawl_root = "https://data.ceda.ac.uk/badc/deposited2021/chess-scape/data/"
# local directory to save the downloaded data

# define subfolders
rcps = ["rcp26_bias-corrected", "rcp45_bias-corrected", "rcp60_bias-corrected", "rcp85_bias-corrected"]
members = ["01", "04", "06", "15"]

subfolder = "annual" # choose this level inside every rcp/member combo

dir_data = Path("data-raw/chess-scape") 
# create the local directory if it doesn't exist
dir_data.mkdir(parents=True, exist_ok=True) 
# keep a file only if it contains all of these strings
include = ["pr", ".nc"]
exclude = []

# list files and sizes only, no download, if True
dry_run = False
# don't be mean to the server, define seconds to wait between requests
pause = 0.5
# number of times to retry a failed request 
retries = 3 
timeout = (60, 180) # connect, read 

session = requests.Session() # create a session to persist certain parameters across requests
session.headers.update({"User-Agent": "chess-scape-download-script/0.1"}) # set a custom User-Agent header to identify the script to the server

# ------------------------
# crawl directory listings
# ------------------------

# function to list all links 
def list_links(url):
    """Return absolute URLs of the entries on one directory-listing page."""
    base = urlparse(url)
    base_path = base.path.rstrip("/") + "/"
    allowed_hosts = {base.hostname}
    if base.hostname == "data.ceda.ac.uk":
        allowed_hosts.add("dap.ceda.ac.uk")
    r = None
    for attempt in range(1, retries + 1):
        time.sleep(pause)
        try:
            r = session.get(url, timeout=timeout)
        except requests.RequestException as err:
            print(f"  request failed for {url} (attempt {attempt}/{retries}): {err}")
            r = None
        else:
            if r.status_code < 500:
                break
            print(f"  server error {r.status_code} for {url} (attempt {attempt}/{retries})")
        time.sleep(2 ** attempt)

    if r is None:
        raise requests.ConnectionError(f"Could not reach {url}")
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith(("?", "#", "mailto:")):
            continue
        full = urljoin(url, href)
        # keep only links below the current folder (skips "parent directory")
        candidate = urlparse(full)
        if (
            candidate.scheme == base.scheme
            and candidate.hostname in allowed_hosts
            and candidate.path.startswith(base_path)
            and candidate.path != base.path
        ):
            links.append(full)
    return links


def subfolder_names(url, predicate):
    """Names of the immediate sub-folders of `url` that satisfy `predicate(name)`."""
    names = []
    for link in list_links(url):
        if link.endswith("/"):
            name = link.rstrip("/").split("/")[-1]
            if predicate(name):
                names.append(name)
    return sorted(names)


def target_folders():
    """Yield (rcp, member, folder_url) for every rcp/member/SUBFOLDER to visit."""
    rcp_list = rcps or subfolder_names(crawl_root, lambda n: n.startswith("rcp"))
    print(f"RCP folders: {rcp_list}")
    for rcp in rcp_list:
        rcp_url = f"{crawl_root}{rcp}/"
        member_list = members or subfolder_names(rcp_url, lambda n: n.isdigit())
        print(f"  {rcp}: members {member_list}")
        for member in member_list:
            yield rcp, member, f"{rcp_url}{member}/{subfolder}/"


def list_files(folder_url):
    """File URLs directly inside one folder (no descending). Empty if folder is missing."""
    try:
        links = list_links(folder_url)
    except requests.RequestException as err:
        print(f"  WARNING: could not list {folder_url}: {err}")
        return []
    return [l for l in links if not l.endswith("/")]


def keep(url):
    """Filter on the file name using INCLUDE / EXCLUDE."""
    name = Path(urlparse(url).path).name
    return all(s in name for s in include) and not any(s in name for s in exclude)

# ------------------------------
# check sizes before downloading
# ------------------------------

def remote_size(url):
    """File size in bytes from a HEAD request (None if the server doesn't say)."""
    r = session.head(url, timeout=timeout, allow_redirects=True)
    r.raise_for_status()
    size = r.headers.get("Content-Length")
    return int(size) if size else None

# -----------------
# download one file
# -----------------

def local_path(url):
    """Mirror the remote folder structure under OUT_DIR."""
    rel = urlparse(url).path.replace(urlparse(crawl_root).path, "", 1)
    return dir_data / rel


def download_file(url):
    dest = local_path(url)
    if dest.exists():
        return dest  # already downloaded
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")

    for attempt in range(1, retries + 1):
        try:
            with session.get(url, stream=True, timeout=timeout) as r:
                r.raise_for_status()
                total = int(r.headers.get("Content-Length", 0)) or None
                with open(tmp, "wb") as f, tqdm(
                    total=total, unit="B", unit_scale=True,
                    desc=dest.name, leave=False,
                ) as bar:
                    for chunk in r.iter_content(chunk_size=1024 * 1024):
                        f.write(chunk)
                        bar.update(len(chunk))
            tmp.rename(dest)  # only rename once the download completed
            return dest
        except (requests.RequestException, OSError) as err:
            print(f"  attempt {attempt}/{retries} failed for {dest.name}: {err}")
            time.sleep(2 ** attempt)  # back off: 2s, 4s, 8s
    print(f"  GIVING UP on {url}")
    return None


# ---------------------------------------------
# check a downloaded file opens and looks right
# ---------------------------------------------

def check_file(path):
    import xarray as xr
    with xr.open_dataset(path, use_cftime=True) as ds:  # 360-day calendar
        print(ds)
        if "pr" in ds:
            print("pr units:", ds["pr"].attrs.get("units"))


# ----
# main program
# ----

def main():
    urls = []
    print("Finding folders and files ...")
    for rcp, member, folder in target_folders():
        files = [u for u in list_files(folder) if keep(u)]
        print(f"    {rcp}/{member}/{subfolder}: {len(files)} matching files")
        urls.extend(files)
        
    print(f"\n{len(urls)} files match the filters in total")
    if not urls:
        print("Nothing to do - check the folder names and the include/exclude strings.")
        return

    sizes = []
    for u in urls:
        time.sleep(pause)
        sizes.append(remote_size(u) or 0)
    print(f"Total size: {sum(sizes) / 1e9:.2f} GB")

    if dry_run:
        for u, s in zip(urls, sizes):
            print(f"{s / 1e6:9.1f} MB  {u}")
        print("\n dry_run is True - nothing downloaded. Set it to False to download.")
        return

    downloaded = []
    for u in tqdm(urls, desc="files"):
        p = download_file(u)
        if p:
            downloaded.append(p)

    if downloaded:
        print("\nChecking the first downloaded file:")
        check_file(downloaded[0])


if __name__ == "__main__":
    main()

