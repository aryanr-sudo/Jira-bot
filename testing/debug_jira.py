from jira import JIRA
import os
from dotenv import load_dotenv

load_dotenv()

# Connect to JIRA
jira = JIRA(
    server=os.getenv('JIRA_URL'),
    basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
)

project_key = os.getenv('JIRA_PROJECT_KEY')

print(f"🔍 Checking JIRA project: {project_key}\n")

# Get project
try:
    project = jira.project(project_key)
    print(f"✅ Project found: {project.name}")
    print(f"   Key: {project.key}")
    print(f"   ID: {project.id}\n")
except Exception as e:
    print(f"❌ Error getting project: {e}")
    exit(1)

# Get available issue types for this project
print("📋 Available Issue Types:")
print("-" * 60)

try:
    # Method 1: From project metadata
    meta = jira.createmeta(
        projectKeys=project_key,
        expand='projects.issuetypes'
    )
    
    if 'projects' in meta and len(meta['projects']) > 0:
        project_meta = meta['projects'][0]
        issue_types = project_meta.get('issuetypes', [])
        
        for issue_type in issue_types:
            print(f"✓ {issue_type['name']}")
            print(f"  ID: {issue_type['id']}")
            print(f"  Description: {issue_type.get('description', 'N/A')}")
            print(f"  Subtask: {issue_type.get('subtask', False)}")
            print()
    else:
        print("⚠️ No issue types found via createmeta")
        
except Exception as e:
    print(f"❌ Error getting issue types: {e}")
    print("\nTrying alternative method...\n")
    
    # Method 2: Get all issue types
    try:
        all_issue_types = jira.issue_types()
        print("All available issue types in JIRA:")
        for it in all_issue_types:
            print(f"✓ {it.name} (ID: {it.id})")
    except Exception as e2:
        print(f"❌ Also failed: {e2}")

print("\n" + "=" * 60)
print("💡 Use these exact names in your code!")
print("=" * 60)