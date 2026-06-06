# LinkedIn Data Analyst Job Scraper

## Overview

This project automates the process of collecting Data Analyst job postings from LinkedIn and extracting valuable information such as:

* Job Title
* Company Name
* Location
* Required Skills
* Application Type (Easy Apply / External / LinkedIn)
* Apply Link
* Experience Requirements

The extracted data is stored in a CSV file for further analysis and job application tracking.

---

## Features

### Job Collection

* Searches LinkedIn Jobs for Data Analyst positions.
* Supports location-based job searches.
* Automatically navigates through job listings.

### Skill Extraction

Detects skills mentioned in job descriptions, including:

* SQL
* Python
* Snowflake
* Power BI
* Excel
* ETL
* Tableau
* Oracle
* MySQL
* Machine Learning
* SSIS
* Statistics
* Data Visualization
* Power Automate
* Data Engineering
* Data Warehousing
* Data Modeling
* Pandas
* NumPy

### Experience Filtering

Filters jobs based on required experience ranges.

Example:

* 2–5 years
* 3–6 years
* Custom experience ranges

### Application Detection

Identifies whether a job is:

* Easy Apply
* External Application
* Standard LinkedIn Application

### Export Results

Stores extracted information in a CSV file:

```text
linkedin_jobs_all_pages.csv
```

---

## Technology Stack

* Python
* Selenium
* Undetected ChromeDriver
* Pandas
* Regular Expressions (Regex)

---

## Project Structure

```text
project/
│
├── linkedin_job_scraper.py
├── linkedin_jobs_all_pages.csv
├── README.md
└── requirements.txt
```

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/linkedin-job-scraper.git

cd linkedin-job-scraper
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate:

Windows

```bash
venv\Scripts\activate
```

Linux / Mac

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Required Packages

Create a `requirements.txt` file with:

```text
selenium
undetected-chromedriver
pandas
```

Install:

```bash
pip install -r requirements.txt
```

---

## Configuration

### Search URL

Modify the search URL to target a different role or location:

```python
SEARCH_URL = (
    "https://www.linkedin.com/jobs/search/"
    "?keywords=Data%20Analyst"
    "&location=Bengaluru%2C%20Karnataka%2C%20India"
)
```

### Experience Filters

Configure experience ranges:

```python
EXPERIENCE_FILTERS = [
    (2, 5),
]
```

Examples:

```python
(0, 2)
(2, 5)
(5, 8)
```

### Pagination

Control the number of pages processed:

```python
MAX_PAGES = 5
```

---

## Output

Example CSV structure:

| Job Title    | Company Name | Location  | Skills Asked          | Application Type | Apply Link |
| ------------ | ------------ | --------- | --------------------- | ---------------- | ---------- |
| Data Analyst | ABC Company  | Bengaluru | SQL, Python, Power BI | Easy Apply       | URL        |

---

## How It Works

1. Launches Chrome using Undetected ChromeDriver.
2. Opens LinkedIn Jobs search page.
3. Scrolls through job listings.
4. Opens each job card.
5. Extracts:

   * Job Title
   * Company
   * Location
   * Description
6. Identifies skills from predefined skill list.
7. Detects application method.
8. Applies experience filtering.
9. Stores results.
10. Exports results to CSV.

---

## Example Use Cases

### Job Search Automation

Quickly collect relevant Data Analyst job postings.

### Skill Gap Analysis

Analyze which skills are most frequently requested by employers.

### Interview Preparation

Track trending technologies and requirements.

### Job Application Tracking

Build a personal database of relevant opportunities.

---

## Limitations

* LinkedIn page structure may change over time.
* Excessive scraping may trigger LinkedIn rate limits.
* Some jobs may hide application URLs.
* Requires an active LinkedIn session for best results.

---

## Future Enhancements

* Multiple role support
* Automatic job applications
* Email notifications
* Dashboard reporting
* PostgreSQL/MySQL integration
* AI-powered job matching
* Resume-job description comparison

---

## Disclaimer

This project is intended for educational and personal use only. Users are responsible for complying with LinkedIn's Terms of Service and usage policies.

---

## Author

Sneha Manjunatha

Data Analyst | SQL | Python | Snowflake | Power BI | Data Engineering
