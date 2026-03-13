from jira_service import JiraService

jira = JiraService()

print("🧪 Testing Parent Field Linking")
print("=" * 60)

# Step 1: Create Epic
print("\n1️⃣ Creating Epic...")
epic = jira.create_epic(
    summary="[TEST] Epic with Parent Linking",
    description="Testing parent field for epic linking",
    epic_name="Parent Link Test"
)

if not epic['success']:
    print(f"❌ Failed: {epic['error']}")
    exit(1)

epic_key = epic['key']
print(f"✅ Epic: {epic_key}")

# Step 2: Create Story with Epic as Parent
print("\n2️⃣ Creating Story with Epic as parent...")
story = jira.create_issue(
    summary="[TEST] Story with Epic Parent",
    description="This story should have Epic as parent",
    issue_type='Task',
    epic_link=epic_key  # This sets Epic as parent
)

if not story['success']:
    print(f"❌ Failed: {story['error']}")
    exit(1)

story_key = story['key']
print(f"✅ Story: {story_key}")
if 'warning' in story:
    print(f"⚠️  {story['warning']}")

# Step 3: Create Subtask with Story as Parent
print("\n3️⃣ Creating Subtask with Story as parent...")
subtask = jira.create_issue(
    summary="[TEST] Subtask with Story Parent",
    description="This subtask should have Story as parent",
    issue_type='Subtask',
    parent=story_key  # This sets Story as parent
)

if not subtask['success']:
    print(f"❌ Failed: {subtask['error']}")
    exit(1)

print(f"✅ Subtask: {subtask['key']}")

# Summary
print("\n" + "=" * 60)
print("✅ TEST COMPLETE - Check JIRA")
print("=" * 60)
print(f"\nHierarchy should be:")
print(f"📘 Epic: {epic_key}")
print(f"   └─ 📋 Story: {story_key}")
print(f"       └─ 🔧 Subtask: {subtask['key']}")
print(f"\nURLs:")
print(f"Epic:    {jira.jira_url}/browse/{epic_key}")
print(f"Story:   {jira.jira_url}/browse/{story_key}")
print(f"Subtask: {jira.jira_url}/browse/{subtask['key']}")
print("\nIn JIRA, the Story should show Epic in 'Parent' field")
print("and Subtask should show Story in 'Parent' field")