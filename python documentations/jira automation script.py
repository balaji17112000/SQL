import pandas as pd
import requests
import logging
from requests.auth import HTTPBasicAuth

# -----------------------------
# LOGGING SETUP
# -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# -----------------------------
# CONFIGURATION
# -----------------------------
EXCEL_INPUT_PATH = "input_data.xlsx"
EXCEL_SHEET_NAME = "Sheet1"

JIRA_BASE_URL = "https://your-domain.atlassian.net"
JIRA_EMAIL = "your_email@example.com"
JIRA_API_TOKEN = "your_api_token"
JIRA_JQL = "project = TEST ORDER BY created DESC"

OUTPUT_EXCEL_PATH = "final_output.xlsx"

# -----------------------------
# READ & CLEAN EXCEL DATA
# -----------------------------
try:
    excel_df = pd.read_excel(EXCEL_INPUT_PATH, sheet_name=EXCEL_SHEET_NAME)
    logging.info("Excel file loaded successfully")
except Exception as e:
    logging.error("Failed to read Excel file")
    raise e

# Standardize columns
excel_df.columns = excel_df.columns.str.strip().str.lower().str.replace(" ", "_")

# Remove empty rows
excel_df.dropna(how="all", inplace=True)

# Remove duplicates
excel_df.drop_duplicates(inplace=True)

# Handle missing values
excel_df.fillna({
    col: "Unknown" for col in excel_df.select_dtypes(include="object").columns
}, inplace=True)

# Convert date columns if present
for col in excel_df.columns:
    if "date" in col:
        excel_df[col] = pd.to_datetime(excel_df[col], errors="coerce")

# -----------------------------
# FETCH & CLEAN JIRA DATA
# -----------------------------
jira_url = f"{JIRA_BASE_URL}/rest/api/3/search"

auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_API_TOKEN)

params = {
    "jql": JIRA_JQL,
    "maxResults": 100,
    "fields": "key,summary,status,assignee,created,updated"
}

response = requests.get(jira_url, auth=auth, params=params)
response.raise_for_status()

issues = response.json()["issues"]
logging.info(f"Fetched {len(issues)} Jira issues")

jira_records = []
for issue in issues:
    f = issue["fields"]
    jira_records.append({
        "issue_key": issue["key"],
        "summary": f["summary"],
        "status": f["status"]["name"],
        "assignee": f["assignee"]["displayName"] if f["assignee"] else "Unassigned",
        "created_date": f["created"],
        "updated_date": f["updated"]
    })

jira_df = pd.DataFrame(jira_records)

# Date conversion
jira_df["created_date"] = pd.to_datetime(jira_df["created_date"])
jira_df["updated_date"] = pd.to_datetime(jira_df["updated_date"])

# Status normalization
status_map = {
    "To Do": "Open",
    "In Progress": "In Progress",
    "Done": "Closed"
}
jira_df["status_group"] = jira_df["status"].map(status_map).fillna("Other")

# -----------------------------
# DATA MERGING (OPTIONAL)
# -----------------------------
# Example: merge if Excel has issue_key column
if "issue_key" in excel_df.columns:
    merged_df = pd.merge(
        excel_df,
        jira_df,
        on="issue_key",
        how="left"
    )
else:
    merged_df = excel_df.copy()

# -----------------------------
# AGGREGATIONS & METRICS
# -----------------------------
jira_summary = (
    jira_df.groupby("status_group")
    .size()
    .reset_index(name="issue_count")
)

assignee_summary = (
    jira_df.groupby("assignee")
    .size()
    .reset_index(name="assigned_issues")
    .sort_values(by="assigned_issues", ascending=False)
)

# -----------------------------
# EXPORT TO EXCEL (MULTI-SHEET)
# -----------------------------
with pd.ExcelWriter(OUTPUT_EXCEL_PATH, engine="openpyxl") as writer:
    excel_df.to_excel(writer, sheet_name="Excel_Cleaned", index=False)
    jira_df.to_excel(writer, sheet_name="Jira_Cleaned", index=False)
    merged_df.to_excel(writer, sheet_name="Merged_Data", index=False)
    jira_summary.to_excel(writer, sheet_name="Jira_Status_Summary", index=False)
    assignee_summary.to_excel(writer, sheet_name="Assignee_Summary", index=False)

logging.info("✅ Data processing completed successfully")
