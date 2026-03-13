from jira_service import JiraService

def test_jira():
    print("🧪 Testing JIRA Integration...\n")
    
    jira = JiraService()
    
    # Test 1: Connection
    print("Test 1: Connection")
    result = jira.test_connection()
    print(f"Result: {result}\n")
    
    # Test 2: Create a ticket
    print("Test 2: Create Task")
    result = jira.create_issue(
        summary="Test task from bot",
        description="This is a test ticket created by the Teams bot",
        issue_type="Task",
        priority="Medium",
        labels=["test", "bot"]
    )
    print(f"Result: {result}\n")
    
    if result['success']:
        ticket_key = result['key']
        
        # Test 3: Get ticket
        print(f"Test 3: Get Ticket {ticket_key}")
        result = jira.get_issue(ticket_key)
        print(f"Result: {result}\n")
        
        # Test 4: Add comment
        print(f"Test 4: Add Comment to {ticket_key}")
        result = jira.add_comment(ticket_key, "This is a test comment from the bot")
        print(f"Result: {result}\n")
        
        # Test 5: Update ticket
        print(f"Test 5: Update {ticket_key}")
        result = jira.update_issue(ticket_key, summary="Updated test task")
        print(f"Result: {result}\n")
    
    # Test 6: Search
    print("Test 6: Search Tickets")
    result = jira.search_issues(text="test", max_results=5)
    print(f"Result: {result}\n")
    
    print("✅ All tests completed!")

if __name__ == "__main__":
    test_jira()