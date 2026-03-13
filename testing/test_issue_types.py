from jira_service import JiraService

jira = JiraService()

print("Testing issue creation with valid types...\n")

# Test 1: Create Task (should always work)
print("Test 1: Creating Task")
result = jira.create_issue(
    summary="Test Task from Bot",
    description="This is a test task",
    issue_type="Task"
)
print(f"Result: {result}\n")

# Test 2: Try Story (might be mapped to Task)
print("Test 2: Creating Story (may be mapped)")
result = jira.create_issue(
    summary="Test Story from Bot",
    description="This is a test story",
    issue_type="Story"
)
print(f"Result: {result}\n")

# Test 3: Create Bug
print("Test 3: Creating Bug")
result = jira.create_issue(
    summary="Test Bug from Bot",
    description="This is a test bug",
    issue_type="Bug"
)
print(f"Result: {result}\n")