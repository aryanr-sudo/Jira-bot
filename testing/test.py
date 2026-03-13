from jira import JIRA
import os
from dotenv import load_dotenv

load_dotenv()

jira = JIRA(
    server=os.getenv('JIRA_URL'),
    basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
)

# Who is the bot?
user = jira.myself()
print(f"✅ Bot is: {user['displayName']} ({user['emailAddress']})")

# Can access IA-103?
try:
    issue = jira.issue('IA-38')
    print(f"✅ Can access IA-38: {issue.fields.summary}")
except Exception as e:
    print(f"❌ Cannot access IA-38: {e}")