"""
Germany-specific region config.
All other settings (profile, API keys, email) are inherited from config.py.
"""

import os

OUTPUT_DIR = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs/JobResults/Germany")
DB_PATH = os.path.expanduser("~/job_agent/job_agent/jobs_germany.db")

# SerpAPI country code for Germany
SERPAPI_GL = "de"
SERPAPI_LOCATION_SUFFIX = "Germany"

# LinkedIn
LINKEDIN_LOCATION = "Germany"
LINKEDIN_GEO_ID = "101282230"

# Target location label used in query generation and logging
LOCATION_NAME = "Germany"

# SerpAPI free tier = 100 searches/month shared across all regions.
# UAE uses 3/run, Germany uses 2/run → 5/day × 20 working days = 100/month.
SERPAPI_QUERIES_PER_RUN = 2
