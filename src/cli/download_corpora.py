import argparse
import os
import time
import zipfile
import io

import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from src.data_io.unavailable_corpora import UNSELECTABLE_CORPORA

BASE_URL = "https://talkbank.org"
INDEX_URL       = f"{BASE_URL}/childes/access/Eng-NA/"
PHON_INDEX_URL  = f"{BASE_URL}/phon/access/Eng-NA/"
DEFAULT_OUTPUT_DIR = "Corpora"
TALKBANK_USER_ENV = "CHILDCONICITY_TALKBANK_USER"
TALKBANK_PASSWORD_ENV = "CHILDCONICITY_TALKBANK_PASSWORD"
# Left out of every download until a normal TalkBank account can fetch them.
EXCLUDED_FROM_DOWNLOAD = UNSELECTABLE_CORPORA


def resolve_talkbank_credentials(user=None, password=None):
    """Resolve TalkBank credentials from CLI args or environment variables."""
    resolved_user = user or os.environ.get(TALKBANK_USER_ENV)
    resolved_password = password or os.environ.get(TALKBANK_PASSWORD_ENV)

    missing = []
    if not resolved_user:
        missing.append(f"--user or {TALKBANK_USER_ENV}")
    if not resolved_password:
        missing.append(f"--password or {TALKBANK_PASSWORD_ENV}")

    if missing:
        raise ValueError(
            "TalkBank credentials are required: " + ", ".join(missing)
        )

    return resolved_user, resolved_password


def _build_chrome(headless=True):
    opts = Options()
    if headless:
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    return webdriver.Chrome(options=opts)


def login_and_get_cookies(email, password, headless=True):
    """Opens a real Chrome session, logs in via TalkBank's JS auth modal, returns cookies."""
    from selenium.common.exceptions import StaleElementReferenceException

    print("Opening browser to authenticate with TalkBank...")
    driver = _build_chrome(headless=headless)
    try:
        driver.get(f"{INDEX_URL}Brent.html")

        short = WebDriverWait(driver, 10)
        long  = WebDriverWait(driver, 30)

        # Open the login modal
        short.until(EC.element_to_be_clickable((By.ID, "authModals_loginLogoutBtn"))).click()

        # Fill credentials
        email_field = short.until(EC.visibility_of_element_located((By.ID, "authModals_userName")))
        email_field.clear()
        email_field.send_keys(email)
        driver.find_element(By.ID, "authModals_pswd").send_keys(password)

        # Grab a sentinel to detect the page reload that happens on success
        sentinel = driver.find_element(By.TAG_NAME, "html")

        driver.find_element(By.ID, "authModals_loginBtn").click()

        # Wait for either an error message or the page to reload (sentinel goes stale)
        def _outcome(d):
            # Error message present → raise immediately
            for el in d.find_elements(By.CSS_SELECTOR, ".authModals_messageFail"):
                text = el.text.strip()
                if text:
                    raise ValueError(text)
            # Page reloaded → sentinel is stale
            try:
                sentinel.tag_name   # access any property; raises if stale
                return False        # still on same page, keep waiting
            except StaleElementReferenceException:
                return True         # page reloaded = login succeeded

        try:
            long.until(_outcome)
        except ValueError as exc:
            raise PermissionError(f"Authentication error: {exc}") from None

        # Wait for the new page to finish loading
        WebDriverWait(driver, 15).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

        selenium_cookies = driver.get_cookies()
    finally:
        driver.quit()

    cookies = {c["name"]: c["value"] for c in selenium_cookies}
    print(f"Authentication successful ({len(cookies)} cookies obtained).\n")
    return cookies


def _corpus_names_from_index(session, index_url):
    response = session.get(index_url)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    return [
        a["href"][:-5]
        for a in soup.find_all("a", href=True)
        if a["href"].endswith(".html") and "/" not in a["href"]
    ]


def fetch_corpus_names(session):
    childes = _corpus_names_from_index(session, INDEX_URL)
    phon    = _corpus_names_from_index(session, PHON_INDEX_URL)

    # Merge: CHILDES first, then PhonBank corpora not already present
    seen = {c.casefold() for c in childes}
    extra = [c for c in phon if c.casefold() not in seen]
    return childes + extra


def _zip_links_from_page(session, page_url):
    """Returns list of (link_text, full_url) for every ?f=zip anchor on the page."""
    try:
        response = session.get(page_url)
        if response.status_code != 200:
            return []
        response.raise_for_status()
    except Exception:
        return []

    soup = BeautifulSoup(response.text, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "?f=zip" in href:
            full = href if href.startswith("http") else f"{BASE_URL}{href}"
            links.append((a.get_text(strip=True).lower(), full))
    return links


def without_excluded_downloads(names):
    """Splits out corpora that must not be downloaded, one by one or in a batch."""
    excluded = {name.casefold() for name in EXCLUDED_FROM_DOWNLOAD}
    kept = []
    skipped = []
    for name in names:
        if name.casefold() in excluded:
            skipped.append(name)
        else:
            kept.append(name)
    return kept, skipped


def fetch_download_url(session, corpus_name):
    # 1. Try CHILDES
    links = _zip_links_from_page(session, f"{INDEX_URL}{corpus_name}.html")
    if links:
        return links[0][1]

    # 2. Fall back to PhonBank — prefer the CHAT data link (path contains Eng-NA)
    links = _zip_links_from_page(session, f"{PHON_INDEX_URL}{corpus_name}.html")
    if not links:
        return None
    chat = [url for _, url in links if "/Eng-NA/" in url]
    return chat[0] if chat else links[0][1]


def _download_stream(session, url):
    """Downloads a URL into memory with minimum speed detection. Returns bytes."""
    CONNECT_TIMEOUT = 20
    READ_TIMEOUT    = 30        # seconds without receiving data -> timeout
    MIN_SPEED_BPS   = 50 * 1024 # 50 KB/s minimum
    SPEED_CHECK_S   = 15        # speed check interval
    REPORT_EVERY    = 5 * 1024 * 1024

    response = session.get(url, stream=True, timeout=(CONNECT_TIMEOUT, READ_TIMEOUT))
    response.raise_for_status()

    content_type = response.headers.get("content-type", "")
    if "text/html" in content_type:
        raise PermissionError(
            "The server returned HTML instead of a ZIP. "
            "The session may have expired or your account may not have access to this corpus."
        )

    total = int(response.headers.get("content-length", 0))
    chunks = []
    downloaded = 0
    last_reported = 0
    t_speed_check = time.monotonic()
    bytes_at_last_check = 0

    for chunk in response.iter_content(chunk_size=65536):
        chunks.append(chunk)
        downloaded += len(chunk)

        now = time.monotonic()
        elapsed = now - t_speed_check
        if elapsed >= SPEED_CHECK_S:
            speed = (downloaded - bytes_at_last_check) / elapsed
            if speed < MIN_SPEED_BPS:
                raise TimeoutError(
                    f"Download too slow ({speed / 1024:.1f} KB/s < 50 KB/s)."
                )
            t_speed_check = now
            bytes_at_last_check = downloaded

        if downloaded - last_reported >= REPORT_EVERY:
            last_reported = downloaded
            if total:
                pct = downloaded * 100 // total
                print(f"    {pct}% ({downloaded // 1024 // 1024} MB / {total // 1024 // 1024} MB)", flush=True)
            else:
                print(f"    {downloaded // 1024 // 1024} MB downloaded...", flush=True)

    return b"".join(chunks)


def download_corpus(session, corpus_name, output_dir, force, retries=2):
    corpus_dir = os.path.join(output_dir, corpus_name)

    if os.path.exists(corpus_dir) and not force:
        print(f"  [{corpus_name}] Already exists, skipping (use --force to overwrite).")
        return False

    download_url = fetch_download_url(session, corpus_name)
    if download_url is None:
        print(f"  [{corpus_name}] Download link not found.")
        return False

    print(f"  [{corpus_name}] Downloading from {download_url} ...", flush=True)

    last_error = None
    for attempt in range(1, retries + 2):  # retries + el intento inicial
        try:
            zip_bytes = _download_stream(session, download_url)
            break
        except Exception as e:
            last_error = e
            if attempt <= retries:
                wait = 5 * attempt
                print(f"    Attempt {attempt} failed ({e}). Retrying in {wait} s...", flush=True)
                time.sleep(wait)
            else:
                raise last_error from None

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        top_entries = {n.split("/")[0] for n in zf.namelist() if n}
        if len(top_entries) == 1 and top_entries.pop().casefold() == corpus_name.casefold():
            zf.extractall(output_dir)
        else:
            os.makedirs(corpus_dir, exist_ok=True)
            zf.extractall(corpus_dir)

    print(f"  [{corpus_name}] Extracted to {corpus_dir}")
    return True


def run(email, password, corpora_filter, output_dir, force, headless=True):
    os.makedirs(output_dir, exist_ok=True)

    try:
        cookies = login_and_get_cookies(email, password, headless=headless)
    except PermissionError as exc:
        print(f"ERROR: {exc}")
        return []

    session = requests.Session()
    session.cookies.update(cookies)

    print("Fetching TalkBank corpus list...")
    all_corpora = fetch_corpus_names(session)
    print(f"Corpora found: {', '.join(all_corpora)}\n")

    not_downloaded = []
    if corpora_filter:
        normalized_filter = {c.casefold() for c in corpora_filter}
        selected = [c for c in all_corpora if c.casefold() in normalized_filter]
        missing = [
            name for name in corpora_filter
            if name.casefold() not in {c.casefold() for c in selected}
        ]
        if missing:
            print(f"Warning: these corpora do not exist on TalkBank: {', '.join(missing)}")
            not_downloaded.extend(missing)
    else:
        selected = all_corpora

    selected, excluded = without_excluded_downloads(selected)
    not_downloaded.extend(excluded)

    print(f"Downloading {len(selected)} corpora to '{output_dir}'...\n")
    ok = 0
    skipped = 0
    failed = 0
    for corpus in selected:
        try:
            result = download_corpus(session, corpus, output_dir, force)
            if result:
                ok += 1
            else:
                skipped += 1
                corpus_dir = os.path.join(output_dir, corpus)
                if not os.path.isdir(corpus_dir):
                    not_downloaded.append(corpus)
        except PermissionError as e:
            print(f"  [{corpus}] ACCESS ERROR: {e}")
            failed += 1
            not_downloaded.append(corpus)
        except Exception as e:
            print(f"  [{corpus}] ERROR: {e}")
            failed += 1
            not_downloaded.append(corpus)

    if not_downloaded:
        print("Not downloaded: " + ", ".join(not_downloaded) + ".")

    print(f"\nSummary: {ok} downloaded, {skipped} skipped, {failed} failed.")
    return not_downloaded


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Download TalkBank CHILDES Eng-NA corpora into the Corpora/ folder."
    )
    parser.add_argument(
        "--user",
        default=None,
        metavar="EMAIL",
        help=(
            "TalkBank account email (e.g. user@example.com). "
            f"Defaults to ${TALKBANK_USER_ENV} when omitted."
        ),
    )
    parser.add_argument(
        "--password",
        default=None,
        help=(
            "TalkBank password. "
            f"Defaults to ${TALKBANK_PASSWORD_ENV} when omitted."
        ),
    )
    parser.add_argument(
        "--corpora",
        nargs="+",
        default=None,
        help="Corpora to download (default: all). E.g.: --corpora Brent Bloom",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help=f"Destination folder (default: {DEFAULT_OUTPUT_DIR}).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite corpora that already exist in the destination folder.",
    )
    parser.add_argument(
        "--no-headless",
        action="store_true",
        help="Show the browser during login (useful for debugging).",
    )

    args = parser.parse_args(argv)
    try:
        email, password = resolve_talkbank_credentials(args.user, args.password)
    except ValueError as exc:
        parser.error(str(exc))

    run(
        email=email,
        password=password,
        corpora_filter=args.corpora,
        output_dir=args.output_dir,
        force=args.force,
        headless=not args.no_headless,
    )


if __name__ == "__main__":
    main()
