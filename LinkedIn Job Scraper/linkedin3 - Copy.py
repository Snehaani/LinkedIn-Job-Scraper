import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
import pandas as pd
import time
import re
from urllib.parse import urlparse

# =====================================================
# SKILLS TO EXTRACT
# =====================================================

SKILLS_LIST = [
    "sql",
    "python",
    "snowflake",
    "power bi",
    "excel",
    "etl",
    "data analyst",
    "data cleaning",
    "tableau",
    "oracle",
    "mysql",
    "machine learning",
    "ssis",
    "statistics",
    "data visualization",
    "power automate",
    "data engineering",
    "data warehouse",
    "data modeling",
    "pandas",
    "numpy"
]

# =====================================================
# CHROME OPTIONS
# =====================================================

options = uc.ChromeOptions()

options.add_argument(
    r"--user-data-dir=C:\Users\HP\AppData\Local\Google\Chrome\User Data\Default"
)

options.add_argument("--start-maximized")

# =====================================================
# START DRIVER
# =====================================================

driver = uc.Chrome(
    options=options,
    version_main=147
)

# =====================================================
# OPEN LINKEDIN JOBS
# =====================================================

SEARCH_URL = (
    "https://www.linkedin.com/jobs/search/"
    "?keywords=Data%20Analyst"
    "&location=Bengaluru%2C%20Karnataka%2C%20India"
)

# ========== CONFIG ===========
MAX_PAGES = 1  # safety cap when paginating until no next button

# Experience filters: list of (min_years, max_years). Empty list means no filtering.
# The script will run once and tag results with the active filter.
EXPERIENCE_FILTERS = [
    (2, 5),
]

# Whether to perform only description-based experience filtering (True),
# or try to use LinkedIn UI filters (False -> not implemented).
USE_DESCRIPTION_EXPERIENCE_FILTER = True


driver.get(SEARCH_URL)

print("Loading LinkedIn jobs page...")

time.sleep(10)

# =====================================================
# STORAGE
# =====================================================

all_jobs = []

visited_jobs = set()

# =====================================================
# PROCESS CURRENT PAGE
# =====================================================


def is_valid_external_url(url: str) -> bool:
    if not url or not url.startswith("http"):
        return False

    try:
        netloc = urlparse(url).netloc.lower()
    except:
        return False

    # filter out known tracking or internal domains
    bad_domains = ["linkedin.com", "googletagmanager.com", "doubleclick.net", "gstatic.com"]

    for bad in bad_domains:
        if bad in netloc:
            return False

    return True


def matches_experience(description: str, exp_range: tuple) -> bool:
    if not description:
        return False

    desc = description.lower()
    min_y, max_y = exp_range

    # look for explicit ranges like '2-5 years'
    m = re.search(r"(\d+)\s*[-–to]{1,3}\s*(\d+)\s+years?", desc)
    if m:
        try:
            a = int(m.group(1))
            b = int(m.group(2))
            if a <= max_y and b >= min_y:
                return True
        except:
            pass

    # look for single year mentions like '3 years', '3+ years'
    for num in range(min_y, max_y + 1):
        if re.search(rf"\b{num}\s*\+?\s+years?\b", desc):
            return True

    return False


def extract_apply_link_and_type(driver, description: str):
    """Return (apply_link, application_type).

    Precedence: external anchor href (non-LinkedIn) -> Easy Apply (button) -> first valid URL in description -> current job URL
    """
    apply_link = driver.current_url
    application_type = "LinkedIn"

    # 1) external anchor link
    try:
        anchors = driver.find_elements(By.CSS_SELECTOR, "a.jobs-apply-button, a.apply-button, a.jobs-apply__external-link")
        for a in anchors:
            try:
                href = a.get_attribute("href")
                if is_valid_external_url(href):
                    apply_link = href
                    application_type = "External"
                    return apply_link, application_type
            except:
                continue
    except:
        pass

    # 2) easy apply button present?
    try:
        easy_apply_button = driver.find_elements(By.CSS_SELECTOR, "button.jobs-apply-button, button.jobs-apply__button")
        if easy_apply_button and len(easy_apply_button) > 0:
            application_type = "Easy Apply"
            apply_link = driver.current_url
            return apply_link, application_type
    except:
        pass

    # 3) look for first valid URL in description
    try:
        urls = re.findall(r'(https?://[^\s\)\"]+)', description or "")
        for u in urls:
            if is_valid_external_url(u):
                apply_link = u
                application_type = "External"
                return apply_link, application_type
    except:
        pass

    # fallback
    return apply_link, application_type


def process_current_page(page_number, exp_range=None):

    print(f"\nPROCESSING PAGE {page_number}")

    # =================================================
    # AUTO SCROLL
    # =================================================

    for i in range(10):

        driver.execute_script(
            "window.scrollBy(0,1200)"
        )

        time.sleep(2)

    # =================================================
    # GET JOB CARDS
    # =================================================

    job_cards = driver.find_elements(
        By.CSS_SELECTOR,
        "li.scaffold-layout__list-item"
    )

    print(f"FOUND {len(job_cards)} JOBS")

    # =================================================
    # PROCESS JOBS
    # =================================================

    for index in range(len(job_cards)):

        try:

            # REFRESH JOB LIST
            job_cards = driver.find_elements(
                By.CSS_SELECTOR,
                "li.scaffold-layout__list-item"
            )

            if index >= len(job_cards):
                break

            current_job = job_cards[index]

            # =========================================
            # SCROLL TO JOB
            # =========================================

            driver.execute_script(
                "arguments[0].scrollIntoView();",
                current_job
            )

            time.sleep(1)

            # =========================================
            # CLICK JOB CARD
            # =========================================

            current_job.click()

            time.sleep(5)

            # =========================================
            # GET TITLE
            # =========================================

            try:

                title = driver.find_element(
                    By.CSS_SELECTOR,
                    "h1"
                ).text.strip()

            except:

                title = "No Title"

            # =========================================
            # GET COMPANY
            # =========================================

            try:

                company_name = driver.find_element(
                    By.CSS_SELECTOR,
                    "div.job-details-jobs-unified-top-card__company-name"
                ).text.strip()

            except:

                company_name = "Unknown"

            # =========================================
            # GET LOCATION
            # =========================================

            try:

                location = driver.find_element(
                    By.CSS_SELECTOR,
                    "span.tvm__text"
                ).text.strip()

            except:

                location = "Unknown"

            # =========================================
            # UNIQUE CHECK
            # =========================================

            unique_key = title + company_name

            if unique_key in visited_jobs:
                continue

            visited_jobs.add(unique_key)

            # =========================================
            # GET DESCRIPTION
            # =========================================

            try:

                description = driver.find_element(
                    By.CSS_SELECTOR,
                    "div.jobs-description-content__text"
                ).text

            except:

                description = driver.page_source

            desc_lower = (description or "").lower()

            # =========================================
            # EXTRACT SKILLS
            # =========================================

            extracted_skills = []

            for skill in SKILLS_LIST:

                if skill.lower() in desc_lower:
                    extracted_skills.append(skill)

            extracted_skills = list(
                set(extracted_skills)
            )

            # =========================================
            # APPLY LINK & TYPE
            # =========================================

            apply_link, application_type = extract_apply_link_and_type(driver, description)

            # =========================================
            # EXPERIENCE FILTER (description based)
            # =========================================

            if exp_range and USE_DESCRIPTION_EXPERIENCE_FILTER:
                try:
                    if not matches_experience(desc_lower, exp_range):
                        # skip this job as it doesn't match the experience filter
                        continue
                except:
                    pass

            # =========================================
            # HIGHLIGHT JOB
            # =========================================

            driver.execute_script(
                """
                arguments[0].style.border='4px solid green';
                arguments[0].style.backgroundColor='#eaffea';
                """,
                current_job
            )

            # =========================================
            # PRINT OUTPUT
            # =========================================

            print("\n=================================")
            print("PAGE:", page_number)
            print("TITLE:", title)
            print("COMPANY:", company_name)
            print("LOCATION:", location)
            print("SKILLS:", extracted_skills)
            print("APPLICATION TYPE:", application_type)
            print("APPLY LINK:", apply_link)
            print("=================================")

            # =========================================
            # SAVE RESULT
            # =========================================

            all_jobs.append({
                "Page": page_number,
                "Job Title": title,
                "Company Name": company_name,
                "Location": location,
                "Skills Asked": ", ".join(extracted_skills),
                "Application Type": application_type,
                "Apply Link": apply_link,
                "Experience Filter": f"{exp_range[0]}-{exp_range[1]}" if exp_range else "None"
            })

            time.sleep(1)

        except Exception as e:

            print("ERROR:", e)

# =====================================================
# PROCESS MULTIPLE PAGES WITH FILTERS
# =====================================================

filters = EXPERIENCE_FILTERS if EXPERIENCE_FILTERS else [None]

for exp_range in filters:

    print(f"\nSTARTING SWEEP FOR EXPERIENCE FILTER: {exp_range}")

    # clear visited for each filter sweep
    visited_jobs.clear()

    # reload search for each filter run
    driver.get(SEARCH_URL)
    time.sleep(8)

    page = 1

    while page <= MAX_PAGES:

        process_current_page(page, exp_range)

        # attempt to find a robust "next" button
        try:
            print(f"\nATTEMPTING TO MOVE TO PAGE {page + 1}")

            next_button = None

            # Try xpath for aria-label containing 'next' (case-insensitive)
            candidates = driver.find_elements(By.XPATH, "//button[contains(translate(@aria-label,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'next')]")

            for cb in candidates:
                try:
                    if cb.is_enabled():
                        next_button = cb
                        break
                except:
                    continue

            # fallback css selectors
            if not next_button:
                candidates = driver.find_elements(By.CSS_SELECTOR, "button.artdeco-pagination__button--next, button.jobs-search-pagination__next-button")
                for cb in candidates:
                    try:
                        if cb.is_enabled():
                            next_button = cb
                            break
                    except:
                        continue

            if not next_button:
                print("NO NEXT BUTTON FOUND — ending pagination for this filter")
                break

            driver.execute_script("arguments[0].click();", next_button)
            time.sleep(6)
            page += 1

        except Exception as e:

            print("PAGINATION ERROR:", e)
            break

# =====================================================
# SAVE CSV
# =====================================================

df = pd.DataFrame(all_jobs)

print("\n=================================")
print("FINAL RESULTS")
print(df)
print("=================================")

df.to_csv(
    "linkedin_jobs_all_pages.csv",
    index=False
)

print("\nCSV SAVED!")

# =====================================================
# KEEP OPEN
# =====================================================

input("\nPress Enter to close browser...")

driver.quit()