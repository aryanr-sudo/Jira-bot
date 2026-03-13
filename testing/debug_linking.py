from jira import JIRA
import os
from dotenv import load_dotenv

load_dotenv()

jira = JIRA(
    server=os.getenv('JIRA_URL'),
    basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
)

print("🔍 Checking Issue Link Types\n")
print("=" * 60)

try:
    link_types = jira.issue_link_types()
    
    print(f"Found {len(link_types)} link types:\n")
    
    for lt in link_types:
        print(f"✓ {lt.name}")
        print(f"  ID: {lt.id}")
        print(f"  Inward: {lt.inward}")
        print(f"  Outward: {lt.outward}")
        print()
    
    print("=" * 60)
    print("\n💡 You can use any of these names in link_type parameter")
    
except Exception as e:
    print(f"❌ Error: {e}")

# Test actual linking
print("\n🧪 Testing Link Creation\n")
print("=" * 60)

# Create two test issues
print("Creating test Epic...")
epic = jira.create_issue(
    project=os.getenv('JIRA_PROJECT_KEY'),
    summary="TEST EPIC - Delete Me",
    description="Test epic for linking",
    issuetype={'name': 'Epic'}
)
print(f"✅ Epic created: {epic.key}")

print("Creating test Task...")
task = jira.create_issue(
    project=os.getenv('JIRA_PROJECT_KEY'),
    summary="TEST TASK - Delete Me",
    description=f"Test task to link to {epic.key}",
    issuetype={'name': 'Task'}
)
print(f"✅ Task created: {task.key}")

# Try to link
print(f"\nAttempting to link {task.key} → {epic.key}...")

try:
    jira.create_issue_link(
        type="Relates",
        inwardIssue=task.key,
        outwardIssue=epic.key
    )
    print(f"✅ SUCCESS! Link created")
    print(f"\nCheck in JIRA:")
    print(f"  Epic: {os.getenv('JIRA_URL')}/browse/{epic.key}")
    print(f"  Task: {os.getenv('JIRA_URL')}/browse/{task.key}")
    
except Exception as e:
    print(f"❌ FAILED: {e}")
    
    # Try alternative link types
    print("\nTrying alternative link types...")
    for link_type in ["Blocks", "Cloners", "Duplicate"]:
        try:
            jira.create_issue_link(
                type=link_type,
                inwardIssue=task.key,
                outwardIssue=epic.key
            )
            print(f"✅ SUCCESS with {link_type}!")
            break
        except:
            print(f"  ✗ {link_type} failed")