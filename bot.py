from botbuilder.core import ActivityHandler, TurnContext
from botbuilder.schema import ChannelAccount
from typing import Dict, Any
from jira_service import JiraService
from ticket_creator import IntelligentTicketCreator

class JiraPMOBot(ActivityHandler):
    def __init__(self):
        self.jira = JiraService()
        self.ticket_creator = IntelligentTicketCreator()
        self.pending_approvals = {}  # Store pending ticket structures
        self.conversation_context = {}  # Store conversation history per user
        self.user_states = {}  # Track user state in multi-turn conversations
    
    async def on_message_activity(self, turn_context: TurnContext):
        user_message = turn_context.activity.text.strip()
        user_id = turn_context.activity.from_property.id
        user_name = turn_context.activity.from_property.name
        
        print(f"💬 Received from {user_name}: {user_message}")
        
        # Store conversation context
        if user_id not in self.conversation_context:
            self.conversation_context[user_id] = []
        self.conversation_context[user_id].append({
            'role': 'user',
            'content': user_message
        })
        
        # Route to appropriate handler
        response = await self._route_message(user_message, user_id, turn_context)
        
        # Store bot response
        self.conversation_context[user_id].append({
            'role': 'assistant',
            'content': response
        })
        
        await turn_context.send_activity(response)
        print(f"📤 Sent response")
    
    async def _route_message(self, message: str, user_id: str, turn_context: TurnContext) -> str:
        """Route message to appropriate handler based on context and content"""
        
        command = message.lower().strip()
        
        # Check for pending approvals
        if user_id in self.pending_approvals:
            return await self._handle_approval_flow(command, user_id)
        
        # Check for active user state (multi-turn conversations)
        if user_id in self.user_states:
            return await self._handle_stateful_conversation(message, user_id)
        
        # Explicit commands
        if command == "help" or command == "?":
            return self._get_help_message()
        
        elif command.startswith("test jira") or command == "test connection":
            return await self._test_jira_connection()
        
        # Create ticket commands
        elif command.startswith("ai create") or command.startswith("smart create"):
            return await self._handle_ai_create(message, user_id)
        
        elif command.startswith("create ticket") or command.startswith("create"):
            return await self._start_ticket_creation(user_id)
        
        # Read ticket commands
        elif command.startswith("get ticket") or command.startswith("show ticket") or command.startswith("view ticket"):
            return await self._handle_get_ticket(message)
        
        elif command.startswith("search") or command.startswith("find"):
            return await self._handle_search(message)
        
        elif command.startswith("list tickets") or command == "list" or command == "show all":
            return await self._handle_list_tickets()
        
        # # Update ticket commands
        # elif command.startswith("update ticket") or command.startswith("edit ticket"):
        #     return await self._handle_update_ticket(message, user_id)
        
        # elif command.startswith("add comment") or command.startswith("comment on"):
        #     return await self._handle_add_comment(message)
        
        # elif command.startswith("assign") or command.startswith("set assignee"):
        #     return await self._handle_assign(message)
        
        # elif command.startswith("set priority") or "change priority" in command:
        #     return await self._handle_set_priority(message)
        
        # # Transition commands
        # elif command.startswith("move ticket") or command.startswith("transition"):
        #     return await self._handle_transition(message)
        
        # elif "mark as done" in command or "complete" in command:
        #     return await self._handle_mark_done(message)
        
        # elif "start working" in command or "in progress" in command:
        #     return await self._handle_start_work(message)
        
        # # Delete commands
        # elif command.startswith("delete ticket") or command.startswith("remove ticket"):
        #     return await self._handle_delete_ticket(message, user_id)
        
        # Update ticket commands - CHECK DIRECT TICKET KEY FIRST
        elif command.startswith("update ") and ('-' in message.upper() and any(part.count('-') == 1 and len(part) > 3 for part in message.upper().split())):
            # Matches: "update IA-123 set summary..." 
            return await self._handle_update_ticket(message, user_id)
        
        elif command.startswith("update ticket") or command.startswith("edit ticket"):
            # Matches: "update ticket IA-123..."
            return await self._handle_update_ticket(message, user_id)
        
        elif command.startswith("add comment") or command.startswith("comment on"):
            return await self._handle_add_comment(message)
        
        elif command.startswith("assign ") and '-' in message:
            # Matches: "assign IA-123 to user@email.com"
            return await self._handle_assign(message)
        
        elif command.startswith("assign") or command.startswith("set assignee"):
            return await self._handle_assign(message)
        
        elif command.startswith("set priority") or "change priority" in command:
            return await self._handle_set_priority(message)
        
        # Transition commands
        elif command.startswith("move ") and '-' in message:
            # Matches: "move IA-123 to In Progress"
            return await self._handle_transition(message)
        
        elif command.startswith("move ticket") or command.startswith("transition"):
            return await self._handle_transition(message)
        
        elif "mark as done" in command or "complete" in command:
            return await self._handle_mark_done(message)
        
        elif "start working" in command or "in progress" in command:
            return await self._handle_start_work(message)
        
        # Delete commands
        elif command.startswith("delete ") and '-' in message:
            # Matches: "delete IA-123"
            return await self._handle_delete_ticket(message, user_id)
        
        elif command.startswith("delete ticket") or command.startswith("remove ticket"):
            return await self._handle_delete_ticket(message, user_id)
        # Natural language detection
        elif self._is_feature_request(message):
            return await self._handle_natural_feature_request(message, user_id)
        
        elif self._is_ticket_query(message):
            return await self._handle_natural_query(message)
        
        elif self._is_ticket_update(message):
            return await self._handle_natural_update(message, user_id)
        
        # Default response
        else:
            return self._get_default_response(message)
    
    # ========== APPROVAL FLOW ==========
    
    async def _handle_approval_flow(self, command: str, user_id: str) -> str:
        """Handle pending ticket approval"""
        
        if command in ['approve', 'yes', 'create', 'go ahead', 'proceed', 'ok']:
            approval_data = self.pending_approvals[user_id]
            
            if 'structure' in approval_data:
                # Approve ticket creation
                del self.pending_approvals[user_id]
                return await self._approve_tickets(approval_data['structure'], user_id)
            elif 'action' in approval_data:
                # Approve other actions (delete, etc.)
                action = approval_data['action']
                del self.pending_approvals[user_id]
                return await self._execute_pending_action(action, user_id)
        
        elif command in ['cancel', 'no', 'nevermind', 'stop']:
            del self.pending_approvals[user_id]
            return "❌ Action cancelled."
        
        else:
            return (
                "⏳ You have a pending action.\n\n"
                "Reply **'approve'** or **'yes'** to proceed\n"
                "Reply **'cancel'** or **'no'** to discard"
            )
    
    # ========== CREATE OPERATIONS ==========
    
    async def _handle_ai_create(self, message: str, user_id: str) -> str:
        """Handle AI-powered ticket creation"""
        
        # Extract feature description
        if "ai create" in message.lower():
            feature_desc = message[message.lower().find("ai create") + 9:].strip()
        else:
            feature_desc = message[message.lower().find("smart create") + 12:].strip()
        
        if not feature_desc:
            return (
                "Please provide a feature description.\n\n"
                "**Example:**\n"
                "`ai create Add push notifications for flight delays`"
            )
        
        print(f"🤖 Analyzing: {feature_desc[:100]}...")
        
        # Analyze with AI
        result = self.ticket_creator.create_from_conversation(
            conversation=feature_desc,
            create_epic=True,
            auto_create=False
        )
        
        if not result['success']:
            return f"❌ Analysis failed:\n{result['error']}"
        
        # Store for approval
        self.pending_approvals[user_id] = {
            'structure': result['structure'],
            'conversation': feature_desc
        }
        
        # Return preview
        preview = self.ticket_creator.format_preview(result['structure'])
        return preview
    
    async def _start_ticket_creation(self, user_id: str) -> str:
        """Start manual ticket creation flow"""
        
        self.user_states[user_id] = {
            'flow': 'create_ticket',
            'step': 'type',
            'data': {}
        }
        
        return (
            "🎫 **Let's create a JIRA ticket!**\n\n"
            "**What type of ticket do you want to create?**\n"
            "1. Task\n"
            "2. Feature\n"
            "3. Epic\n"
            "4. Subtask\n\n"
            "Reply with the number or name.\n"
            "Or use: `ai create [description]` for smart creation"
        )
    
    async def _approve_tickets(self, structure: Dict, user_id: str) -> str:
        """Create approved tickets"""
        
        print("🚀 Creating approved tickets...")
        
        result = self.ticket_creator._create_tickets_from_structure(structure, create_epic=True)
        
        if result['success']:
            tickets = result['tickets']
            
            # Build response with links
            response_lines = ["✅ **Tickets Created Successfully!**\n"]
            
            if 'epic' in tickets:
                response_lines.append(f"📘 **Epic:** [{tickets['epic']['key']}]({tickets['epic']['url']})")
            
            if 'story' in tickets:
                response_lines.append(f"📋 **Story:** [{tickets['story']['key']}]({tickets['story']['url']})")
                response_lines.append(f"   └─ {tickets['story']['summary'][:60]}...")
            
            if 'dev_subtasks' in tickets and tickets['dev_subtasks']:
                response_lines.append(f"\n🔧 **Dev Sub-tasks:** ({len(tickets['dev_subtasks'])})")
                for subtask in tickets['dev_subtasks']:
                    response_lines.append(f"   └─ [{subtask['key']}]({subtask['url']})")
            
            if 'qa_subtasks' in tickets and tickets['qa_subtasks']:
                response_lines.append(f"\n🧪 **QA Sub-tasks:** ({len(tickets['qa_subtasks'])})")
                for subtask in tickets['qa_subtasks']:
                    response_lines.append(f"   └─ [{subtask['key']}]({subtask['url']})")
            
            if 'devops_subtask' in tickets:
                response_lines.append(f"\n🚀 **DevOps:** [{tickets['devops_subtask']['key']}]({tickets['devops_subtask']['url']})")
            
            return "\n".join(response_lines)
        else:
            return f"❌ Failed to create tickets:\n{result['error']}"
    
    # ========== READ OPERATIONS ==========
    
    async def _handle_get_ticket(self, message: str) -> str:
        """Get and display ticket details"""
        
        # Extract ticket key
        parts = message.upper().split()
        ticket_key = None
        
        for part in parts:
            if '-' in part and len(part) > 2:
                ticket_key = part
                break
        
        if not ticket_key:
            return "❌ Please specify a ticket key.\n\n**Usage:** `get ticket IA-123`"
        
        result = self.jira.get_issue(ticket_key)
        
        if result['success']:
            lines = [
                f"🎫 **{result['key']}**\n",
                f"**Summary:** {result['summary']}",
                f"**Status:** {result['status']}",
                f"**Type:** {result['type']}",
                f"**Priority:** {result['priority']}",
                f"**Assignee:** {result['assignee']}\n",
            ]
            
            if result['description']:
                desc = result['description'][:300]
                lines.append(f"**Description:**\n{desc}{'...' if len(result['description']) > 300 else ''}\n")
            
            lines.append(f"🔗 [View in JIRA]({result['url']})")
            
            return "\n".join(lines)
        else:
            return f"❌ Ticket **{ticket_key}** not found:\n{result['error']}"
    
    async def _handle_search(self, message: str) -> str:
        """Search for tickets"""
        
        query = message.replace("search", "").replace("find", "").strip()
        
        if not query:
            return "❌ Please provide a search term.\n\n**Usage:** `search barcode`"
        
        result = self.jira.search_issues(text=query, max_results=10)
        
        if result['success']:
            if result['count'] == 0:
                return f"🔍 No tickets found for: **\"{query}\"**"
            
            tickets = []
            for issue in result['issues']:
                tickets.append(
                    f"• [{issue['key']}]({issue['url']}): {issue['summary'][:60]}... "
                    f"({issue['status']})"
                )
            
            return (
                f"🔍 **Found {result['count']} ticket(s):**\n\n" +
                "\n".join(tickets)
            )
        else:
            return f"❌ Search failed:\n{result['error']}"
    
    async def _handle_list_tickets(self) -> str:
        """List recent tickets"""
        
        result = self.jira.search_issues(max_results=10)
        
        if result['success']:
            if result['count'] == 0:
                return "📋 No tickets found in the project"
            
            tickets = []
            for issue in result['issues']:
                tickets.append(
                    f"• [{issue['key']}]({self.jira.jira_url}/browse/{issue['key']}): "
                    f"{issue['summary'][:50]}... ({issue['status']})"
                )
            
            return (
                f"📋 **Recent Tickets ({result['count']}):**\n\n" +
                "\n".join(tickets)
            )
        else:
            return f"❌ Failed to list tickets:\n{result['error']}"
    
    # ========== UPDATE OPERATIONS ==========
    
    # async def _handle_update_ticket(self, message: str, user_id: str) -> str:
    #     """Update ticket fields"""
        
    #     # Parse: "update ticket IA-123 set summary New Title"
    #     # or: "update IA-123 description This is new description"
        
    #     parts = message.upper().split()
    #     ticket_key = None
        
    #     # Find ticket key
    #     for part in parts:
    #         if '-' in part and len(part) > 2:
    #             ticket_key = part
    #             break
        
    #     if not ticket_key:
    #         return (
    #             "❌ Please specify a ticket key.\n\n"
    #             "**Usage:**\n"
    #             "`update ticket IA-123 set summary New Title`\n"
    #             "`update IA-123 set priority High`"
    #         )
        
    #     # Find what to update
    #     message_lower = message.lower()
        
    #     if "set summary" in message_lower or "summary" in message_lower:
    #         # Extract new summary
    #         if "set summary" in message_lower:
    #             new_value = message[message_lower.find("set summary") + 11:].strip()
    #         else:
    #             new_value = message[message_lower.find("summary") + 7:].strip()
            
    #         result = self.jira.update_issue(ticket_key, summary=new_value)
            
    #         if result['success']:
    #             return f"✅ Updated **{ticket_key}** summary\n🔗 [View]({result['url']})"
    #         else:
    #             return f"❌ Failed to update:\n{result['error']}"
        
    #     elif "set description" in message_lower or "description" in message_lower:
    #         if "set description" in message_lower:
    #             new_value = message[message_lower.find("set description") + 15:].strip()
    #         else:
    #             new_value = message[message_lower.find("description") + 11:].strip()
            
    #         result = self.jira.update_issue(ticket_key, description=new_value)
            
    #         if result['success']:
    #             return f"✅ Updated **{ticket_key}** description\n🔗 [View]({result['url']})"
    #         else:
    #             return f"❌ Failed to update:\n{result['error']}"
        
    #     elif "set priority" in message_lower or "priority" in message_lower:
    #         # Extract priority
    #         priorities = ['Critical', 'High', 'Medium', 'Low']
    #         new_priority = None
            
    #         for priority in priorities:
    #             if priority.lower() in message_lower:
    #                 new_priority = priority
    #                 break
            
    #         if not new_priority:
    #             return (
    #                 "❌ Please specify a priority.\n\n"
    #                 "**Valid priorities:** Critical, High, Medium, Low\n\n"
    #                 "**Example:** `update IA-123 set priority High`"
    #             )
            
    #         result = self.jira.update_issue(ticket_key, priority=new_priority)
            
    #         if result['success']:
    #             return f"✅ Updated **{ticket_key}** priority to **{new_priority}**\n🔗 [View]({result['url']})"
    #         else:
    #             return f"❌ Failed to update:\n{result['error']}"
        
    #     else:
    #         return (
    #             "❌ Unknown update field.\n\n"
    #             "**Supported updates:**\n"
    #             "• `update IA-123 set summary New Title`\n"
    #             "• `update IA-123 set description New description`\n"
    #             "• `update IA-123 set priority High`"
    #         )
    
    # async def _handle_add_comment(self, message: str) -> str:
    #     """Add comment to ticket"""
        
    #     # Parse: "add comment to IA-123 This is my comment"
    #     parts = message.upper().split()
    #     ticket_key = None
        
    #     for part in parts:
    #         if '-' in part and len(part) > 2:
    #             ticket_key = part
    #             break
        
    #     if not ticket_key:
    #         return "❌ Please specify a ticket key.\n\n**Usage:** `add comment to IA-123 Your comment here`"
        
    #     # Extract comment
    #     message_lower = message.lower()
    #     comment_start = message_lower.find(ticket_key.lower()) + len(ticket_key)
    #     comment = message[comment_start:].strip()
        
    #     if not comment:
    #         return "❌ Please provide a comment.\n\n**Usage:** `add comment to IA-123 Your comment here`"
        
    #     result = self.jira.add_comment(ticket_key, comment)
        
    #     if result['success']:
    #         return f"✅ Comment added to **{ticket_key}**"
    #     else:
    #         return f"❌ Failed to add comment:\n{result['error']}"
    

    # Add these enhanced methods to your bot.py
# Replace the existing _handle_add_comment and _handle_update_ticket methods

    async def _handle_add_comment(self, message: str) -> str:
        """Add comment to ticket - ENHANCED WITH LOGGING"""
        
        print(f"\n{'='*60}")
        print(f"🔍 DEBUG _handle_add_comment")
        print(f"{'='*60}")
        print(f"Raw message: {message}")
        print(f"Message length: {len(message)}")
        
        # Parse: "add comment to IA-123 This is my comment"
        parts = message.upper().split()
        print(f"Parts after split: {parts}")
        
        ticket_key = None
        
        for i, part in enumerate(parts):
            print(f"  Checking part {i}: '{part}' (has dash: {'-' in part}, len: {len(part)})")
            if '-' in part and len(part) > 2:
                ticket_key = part
                print(f"  ✅ Found ticket key: {ticket_key}")
                break
        
        if not ticket_key:
            print(f"❌ No ticket key found!")
            return "❌ Please specify a ticket key.\n\n**Usage:** `add comment to IA-123 Your comment here`"
        
        # Extract comment
        message_lower = message.lower()
        print(f"Message lower: {message_lower}")
        print(f"Looking for: {ticket_key.lower()}")
        
        key_position = message_lower.find(ticket_key.lower())
        print(f"Key position in message: {key_position}")
        
        comment_start = key_position + len(ticket_key)
        print(f"Comment starts at position: {comment_start}")
        
        comment = message[comment_start:].strip()
        print(f"Extracted comment: '{comment}'")
        print(f"Comment length: {len(comment)}")
        
        if not comment:
            print(f"❌ Comment is empty!")
            return "❌ Please provide a comment.\n\n**Usage:** `add comment to IA-123 Your comment here`"
        
        print(f"\n📤 Calling jira.add_comment('{ticket_key}', '{comment[:50]}...')")
        result = self.jira.add_comment(ticket_key, comment)
        print(f"📥 Result: {result}")
        print(f"{'='*60}\n")
        
        if result['success']:
            return f"✅ Comment added to **{ticket_key}**"
        else:
            return f"❌ Failed to add comment:\n{result['error']}"


    async def _handle_update_ticket(self, message: str, user_id: str) -> str:
        """Update ticket fields - ENHANCED WITH LOGGING"""
        
        print(f"\n{'='*60}")
        print(f"🔍 DEBUG _handle_update_ticket")
        print(f"{'='*60}")
        print(f"Raw message: {message}")
        
        # Parse: "update ticket IA-123 set summary New Title"
        parts = message.upper().split()
        print(f"Parts: {parts}")
        
        ticket_key = None
        
        # Find ticket key
        for i, part in enumerate(parts):
            print(f"  Checking part {i}: '{part}'")
            if '-' in part and len(part) > 2:
                ticket_key = part
                print(f"  ✅ Found ticket key: {ticket_key}")
                break
        
        if not ticket_key:
            print(f"❌ No ticket key found!")
            return (
                "❌ Please specify a ticket key.\n\n"
                "**Usage:**\n"
                "`update ticket IA-123 set summary New Title`\n"
                "`update IA-123 set priority High`"
            )
        
        # Find what to update
        message_lower = message.lower()
        print(f"Message lower: {message_lower}")
        
        if "set summary" in message_lower or "summary" in message_lower:
            print(f"📝 Detected: SUMMARY update")
            
            # Extract new summary
            if "set summary" in message_lower:
                new_value = message[message_lower.find("set summary") + 11:].strip()
            else:
                new_value = message[message_lower.find("summary") + 7:].strip()
            
            print(f"New summary value: '{new_value}'")
            print(f"\n📤 Calling jira.update_issue('{ticket_key}', summary='{new_value}')")
            
            result = self.jira.update_issue(ticket_key, summary=new_value)
            print(f"📥 Result: {result}")
            print(f"{'='*60}\n")
            
            if result['success']:
                return f"✅ Updated **{ticket_key}** summary\n🔗 [View]({result['url']})"
            else:
                return f"❌ Failed to update:\n{result['error']}"
        
        elif "set description" in message_lower or "description" in message_lower:
            print(f"📝 Detected: DESCRIPTION update")
            
            if "set description" in message_lower:
                new_value = message[message_lower.find("set description") + 15:].strip()
            else:
                new_value = message[message_lower.find("description") + 11:].strip()
            
            print(f"New description value: '{new_value}'")
            print(f"\n📤 Calling jira.update_issue('{ticket_key}', description='{new_value}')")
            
            result = self.jira.update_issue(ticket_key, description=new_value)
            print(f"📥 Result: {result}")
            print(f"{'='*60}\n")
            
            if result['success']:
                return f"✅ Updated **{ticket_key}** description\n🔗 [View]({result['url']})"
            else:
                return f"❌ Failed to update:\n{result['error']}"
        
        elif "set priority" in message_lower or "priority" in message_lower:
            print(f"📝 Detected: PRIORITY update")
            
            # Extract priority
            priorities = ['Critical', 'High', 'Medium', 'Low']
            new_priority = None
            
            for priority in priorities:
                if priority.lower() in message_lower:
                    new_priority = priority
                    print(f"Found priority: {new_priority}")
                    break
            
            if not new_priority:
                print(f"❌ No valid priority found!")
                return (
                    "❌ Please specify a priority.\n\n"
                    "**Valid priorities:** Critical, High, Medium, Low\n\n"
                    "**Example:** `update IA-123 set priority High`"
                )
            
            print(f"\n📤 Calling jira.update_issue('{ticket_key}', priority='{new_priority}')")
            result = self.jira.update_issue(ticket_key, priority=new_priority)
            print(f"📥 Result: {result}")
            print(f"{'='*60}\n")
            
            if result['success']:
                return f"✅ Updated **{ticket_key}** priority to **{new_priority}**\n🔗 [View]({result['url']})"
            else:
                return f"❌ Failed to update:\n{result['error']}"
        
        else:
            print(f"❌ Unknown update field!")
            return (
                "❌ Unknown update field.\n\n"
                "**Supported updates:**\n"
                "• `update IA-123 set summary New Title`\n"
                "• `update IA-123 set description New description`\n"
                "• `update IA-123 set priority High`"
            )
        
    async def _handle_assign(self, message: str) -> str:
        """Assign ticket to user"""
        
        # Parse: "assign IA-123 to john@example.com"
        parts = message.upper().split()
        ticket_key = None
        
        for part in parts:
            if '-' in part and len(part) > 2:
                ticket_key = part
                break
        
        if not ticket_key:
            return "❌ Please specify a ticket key.\n\n**Usage:** `assign IA-123 to user@email.com`"
        
        # Extract email/username
        message_lower = message.lower()
        if " to " in message_lower:
            assignee = message[message_lower.find(" to ") + 4:].strip()
        else:
            return "❌ Please specify assignee.\n\n**Usage:** `assign IA-123 to user@email.com`"
        
        result = self.jira.update_issue(ticket_key, assignee=assignee)
        
        if result['success']:
            return f"✅ Assigned **{ticket_key}** to **{assignee}**\n🔗 [View]({result['url']})"
        else:
            return f"❌ Failed to assign:\n{result['error']}"
    
    async def _handle_set_priority(self, message: str) -> str:
        """Set ticket priority"""
        
        parts = message.upper().split()
        ticket_key = None
        
        for part in parts:
            if '-' in part and len(part) > 2:
                ticket_key = part
                break
        
        if not ticket_key:
            return "❌ Please specify a ticket key.\n\n**Usage:** `set priority IA-123 High`"
        
        # Extract priority
        priorities = ['Critical', 'High', 'Medium', 'Low']
        new_priority = None
        
        for priority in priorities:
            if priority.lower() in message.lower():
                new_priority = priority
                break
        
        if not new_priority:
            return (
                "❌ Please specify a priority.\n\n"
                "**Valid priorities:** Critical, High, Medium, Low"
            )
        
        result = self.jira.update_issue(ticket_key, priority=new_priority)
        
        if result['success']:
            return f"✅ Set **{ticket_key}** priority to **{new_priority}**\n🔗 [View]({result['url']})"
        else:
            return f"❌ Failed to set priority:\n{result['error']}"
    
    # ========== TRANSITION OPERATIONS ==========
    
    async def _handle_transition(self, message: str) -> str:
        """Transition ticket status"""
        
        # Parse: "move IA-123 to In Progress" or "transition IA-123 to Done"
        parts = message.upper().split()
        ticket_key = None
        
        for part in parts:
            if '-' in part and len(part) > 2:
                ticket_key = part
                break
        
        if not ticket_key:
            return "❌ Please specify a ticket key.\n\n**Usage:** `move IA-123 to In Progress`"
        
        # Extract status
        message_lower = message.lower()
        if " to " in message_lower:
            status = message[message_lower.find(" to ") + 4:].strip()
        else:
            return "❌ Please specify target status.\n\n**Usage:** `move IA-123 to In Progress`"
        
        result = self.jira.transition_issue(ticket_key, status)
        
        if result['success']:
            return f"✅ {result['message']}\n🔗 [View]({result['url']})"
        else:
            if 'available_transitions' in result:
                available = ", ".join([f"**{t}**" for t in result['available_transitions']])
                return (
                    f"❌ {result['error']}\n\n"
                    f"**Available transitions:** {available}"
                )
            return f"❌ Failed:\n{result['error']}"
    
    async def _handle_mark_done(self, message: str) -> str:
        """Mark ticket as done"""
        
        parts = message.upper().split()
        ticket_key = None
        
        for part in parts:
            if '-' in part and len(part) > 2:
                ticket_key = part
                break
        
        if not ticket_key:
            return "❌ Please specify a ticket key.\n\n**Usage:** `mark IA-123 as done`"
        
        result = self.jira.transition_issue(ticket_key, "Done")
        
        if result['success']:
            return f"✅ Marked **{ticket_key}** as Done\n🔗 [View]({result['url']})"
        else:
            return f"❌ Failed:\n{result['error']}"
    
    async def _handle_start_work(self, message: str) -> str:
        """Start working on ticket"""
        
        parts = message.upper().split()
        ticket_key = None
        
        for part in parts:
            if '-' in part and len(part) > 2:
                ticket_key = part
                break
        
        if not ticket_key:
            return "❌ Please specify a ticket key.\n\n**Usage:** `start working on IA-123`"
        
        result = self.jira.transition_issue(ticket_key, "In Progress")
        
        if result['success']:
            return f"✅ Moved **{ticket_key}** to In Progress\n🔗 [View]({result['url']})"
        else:
            return f"❌ Failed:\n{result['error']}"
    
    # ========== DELETE OPERATIONS ==========
    
    async def _handle_delete_ticket(self, message: str, user_id: str) -> str:
        """Delete a ticket (with confirmation)"""
        
        parts = message.upper().split()
        ticket_key = None
        
        for part in parts:
            if '-' in part and len(part) > 2:
                ticket_key = part
                break
        
        if not ticket_key:
            return "❌ Please specify a ticket key.\n\n**Usage:** `delete ticket IA-123`"
        
        # Store pending delete action
        self.pending_approvals[user_id] = {
            'action': 'delete',
            'ticket_key': ticket_key
        }
        
        return (
            f"⚠️ **Are you sure you want to delete {ticket_key}?**\n\n"
            f"This action cannot be undone.\n\n"
            f"Reply **'approve'** to delete\n"
            f"Reply **'cancel'** to keep the ticket"
        )
    
    async def _execute_pending_action(self, action_data: Dict, user_id: str) -> str:
        """Execute approved action"""
        
        if action_data['action'] == 'delete':
            ticket_key = action_data['ticket_key']
            
            try:
                issue = self.jira.client.issue(ticket_key)
                issue.delete()
                return f"✅ Deleted **{ticket_key}**"
            except Exception as e:
                return f"❌ Failed to delete:\n{str(e)}"
        
        return "❌ Unknown action"
    
    # ========== NATURAL LANGUAGE HANDLERS ==========
    
    def _is_feature_request(self, message: str) -> bool:
        """Detect if message is a feature request"""
        
        message_lower = message.lower()
        
        feature_keywords = [
            'add', 'implement', 'create', 'build', 'need', 'want', 
            'should', 'require', 'feature', 'functionality', 'ability',
            'allow', 'enable', 'support', 'integrate', 'include'
        ]
        
        has_keyword = any(kw in message_lower for kw in feature_keywords)
        is_detailed = len(message.split()) > 10
        is_question = message.strip().endswith('?')
        is_command = message_lower.startswith(('get ', 'show ', 'update ', 'search ', 'list '))
        
        return has_keyword and is_detailed and not is_question and not is_command
    
    def _is_ticket_query(self, message: str) -> bool:
        """Detect if asking about a ticket"""
        
        message_lower = message.lower()
        
        query_patterns = [
            'what is', 'what\'s', 'tell me about', 'show me',
            'status of', 'who is working on', 'when is', 'where is'
        ]
        
        has_ticket_ref = bool([word for word in message.split() if '-' in word and len(word) > 2])
        has_query = any(pattern in message_lower for pattern in query_patterns)
        
        return has_ticket_ref and has_query
    
    def _is_ticket_update(self, message: str) -> bool:
        """Detect if trying to update a ticket"""
        
        message_lower = message.lower()
        
        update_keywords = [
            'change', 'update', 'modify', 'set', 'assign',
            'move', 'transition', 'complete', 'done'
        ]
        
        has_ticket_ref = bool([word for word in message.split() if '-' in word and len(word) > 2])
        has_update_keyword = any(kw in message_lower for kw in update_keywords)
        
        return has_ticket_ref and has_update_keyword
    
    async def _handle_natural_feature_request(self, message: str, user_id: str) -> str:
        """Handle natural language feature request"""
        
        return (
            f"🎯 **I detected a feature request!**\n\n"
            f"Would you like me to analyze this and create JIRA tickets?\n\n"
            f"📝 Your request:\n"
            f"_{message[:200]}{'...' if len(message) > 200 else ''}_\n\n"
            f"Reply:\n"
            f"• **'yes'** or **'create'** - I'll analyze and create tickets\n"
            f"• **'no'** or **'cancel'** - Ignore this\n\n"
            f"Or use: `ai create {message[:50]}...`"
        )
    
    async def _handle_natural_query(self, message: str) -> str:
        """Handle natural language ticket query"""
        
        # Extract ticket key
        ticket_key = None
        for word in message.split():
            if '-' in word and len(word) > 2:
                ticket_key = word.upper()
                break
        
        if ticket_key:
            return await self._handle_get_ticket(f"get ticket {ticket_key}")
        else:
            return "🤔 I detected a question about a ticket, but couldn't find the ticket key."
    
    async def _handle_natural_update(self, message: str, user_id: str) -> str:
        """Handle natural language update"""
        
        return (
            "🔄 **I detected an update request!**\n\n"
            "For best results, use specific commands:\n"
            "• `update IA-123 set summary New Title`\n"
            "• `move IA-123 to In Progress`\n"
            "• `add comment to IA-123 Your comment`\n"
            "• `assign IA-123 to user@email.com`\n\n"
            "Or reply with the ticket key and what you'd like to update."
        )
    
    # ========== STATEFUL CONVERSATIONS ==========
    
    async def _handle_stateful_conversation(self, message: str, user_id: str) -> str:
        """Handle multi-turn conversations"""
        
        state = self.user_states[user_id]
        flow = state['flow']
        
        if flow == 'create_ticket':
            return await self._handle_create_ticket_flow(message, user_id, state)
        
        return "Flow not implemented"
    
    async def _handle_create_ticket_flow(self, message: str, user_id: str, state: Dict) -> str:
        """Handle manual ticket creation flow"""
        
        step = state['step']
        data = state['data']
        
        if step == 'type':
            # Parse ticket type
            message_lower = message.lower()
            
            if '1' in message or 'task' in message_lower:
                data['type'] = 'Task'
            elif '2' in message or 'feature' in message_lower:
                data['type'] = 'Story'
            elif '3' in message or 'epic' in message_lower:
                data['type'] = 'Epic'
            elif '4' in message or 'subtask' in message_lower:
                data['type'] = 'Sub-task'
            else:
                return (
                    "❌ Invalid ticket type.\n\n"
                    "Please choose:\n"
                    "1. Task\n"
                    "2. Feature\n"
                    "3. Epic\n"
                    "4. Subtask"
                )
            
            state['step'] = 'summary'
            return f"✅ Creating a **{data['type']}**\n\n📝 What's the summary/title?"
        
        elif step == 'summary':
            data['summary'] = message
            state['step'] = 'description'
            return "📄 Great! Now provide a description:\n(Or type 'skip' to leave blank)"
        
        elif step == 'description':
            if message.lower() != 'skip':
                data['description'] = message
            
            state['step'] = 'priority'
            return (
                "🎯 What priority?\n\n"
                "1. Critical\n"
                "2. High\n"
                "3. Medium\n"
                "4. Low\n\n"
                "Reply with number or name (or 'skip' for default Medium)"
            )
        
        elif step == 'priority':
            if message.lower() == 'skip':
                data['priority'] = 'Medium'
            elif '1' in message or 'critical' in message.lower():
                data['priority'] = 'Critical'
            elif '2' in message or 'high' in message.lower():
                data['priority'] = 'High'
            elif '3' in message or 'medium' in message.lower():
                data['priority'] = 'Medium'
            elif '4' in message or 'low' in message.lower():
                data['priority'] = 'Low'
            else:
                data['priority'] = 'Medium'
            
            state['step'] = 'assignee'
            return (
                "👤 Assign to someone?\n\n"
                "Enter email address or username\n"
                "(Or type 'skip' to leave unassigned)"
            )
        
        elif step == 'assignee':
            if message.lower() != 'skip':
                data['assignee'] = message
            
            # Create the ticket
            del self.user_states[user_id]
            
            return await self._create_manual_ticket(data)
        
        return "Unknown step"
    
    async def _create_manual_ticket(self, data: Dict) -> str:
        """Create ticket from manual input"""
        
        try:
            # Build fields
            fields = {
                'summary': data['summary'],
                'issuetype': {'name': data['type']}
            }
            
            if 'description' in data:
                fields['description'] = data['description']
            
            if 'priority' in data:
                fields['priority'] = {'name': data['priority']}
            
            if 'assignee' in data:
                fields['assignee'] = {'name': data['assignee']}
            
            result = self.jira.create_issue(fields)
            
            if result['success']:
                return (
                    f"✅ **Ticket Created!**\n\n"
                    f"🎫 **{result['key']}**: {data['summary']}\n"
                    f"📊 Type: {data['type']}\n"
                    f"🎯 Priority: {data.get('priority', 'Medium')}\n\n"
                    f"🔗 [View in JIRA]({result['url']})"
                )
            else:
                return f"❌ Failed to create ticket:\n{result['error']}"
        
        except Exception as e:
            return f"❌ Error creating ticket:\n{str(e)}"
    
    # ========== TEST & UTILITY METHODS ==========
    
    async def _test_jira_connection(self) -> str:
        """Test JIRA connection"""
        
        try:
            # Try to get server info
            server_info = self.jira.client.server_info()
            
            # Try to search for one issue
            search_result = self.jira.search_issues(max_results=1)
            
            if search_result['success']:
                return (
                    "✅ **JIRA Connection Successful!**\n\n"
                    f"🌐 Server: {server_info.get('baseUrl', 'Unknown')}\n"
                    f"📦 Version: {server_info.get('version', 'Unknown')}\n"
                    f"🎫 Can access issues: Yes\n"
                    f"📊 Sample issue count: {search_result['count']}"
                )
            else:
                return (
                    "⚠️ **Connected to JIRA but issues with search**\n\n"
                    f"Server: {server_info.get('baseUrl', 'Unknown')}\n"
                    f"Error: {search_result['error']}"
                )
        
        except Exception as e:
            return f"❌ **JIRA Connection Failed**\n\n{str(e)}"
    
    def _get_help_message(self) -> str:
        """Return help message with all commands"""
        
        return """
🤖 **JIRA PMO Bot - Help**

**🎯 SMART CREATION (AI-Powered)**
• `ai create [description]` - AI analyzes and creates structured tickets
• `smart create [description]` - Same as above

**📝 CREATE TICKETS**
• `create ticket` - Interactive ticket creation
• `create` - Same as above

**📖 READ TICKETS**
• `get ticket IA-123` - Show ticket details
• `show ticket IA-123` - Same as above
• `search barcode` - Search for tickets
• `list tickets` - Show recent tickets

**✏️ UPDATE TICKETS**
• `update IA-123 set summary New Title` - Update summary
• `update IA-123 set description New desc` - Update description
• `update IA-123 set priority High` - Update priority
• `add comment to IA-123 Your comment` - Add comment
• `assign IA-123 to user@email.com` - Assign ticket

**🔄 TRANSITIONS**
• `move IA-123 to In Progress` - Change status
• `mark IA-123 as done` - Complete ticket
• `start working on IA-123` - Move to In Progress

**🗑️ DELETE**
• `delete ticket IA-123` - Delete (with confirmation)

**🔧 UTILITY**
• `test jira` - Test JIRA connection
• `help` - Show this message

**💡 TIPS**
• Natural language is supported for many operations
• You can use ticket keys anywhere in your message
• The bot remembers context in conversations
"""
    
    def _get_default_response(self, message: str) -> str:
        """Default response for unrecognized input"""
        
        return (
            "🤔 I'm not sure what you want me to do.\n\n"
            "Here are some things I can help with:\n"
            "• `ai create Add push notifications` - Smart ticket creation\n"
            "• `create ticket` - Manual ticket creation\n"
            "• `get ticket IA-123` - View ticket details\n"
            "• `search barcode` - Search tickets\n"
            "• `help` - See all commands\n\n"
            "Or just describe what you need in natural language!"
        )
    
    # ========== MEMBER ADDED EVENT ==========
    
    async def on_members_added_activity(
        self,
        members_added: list[ChannelAccount],
        turn_context: TurnContext
    ):
        """Handle when bot or user joins conversation"""
        
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                welcome_message = (
                    "👋 **Welcome to JIRA PMO Bot!**\n\n"
                    "I can help you manage JIRA tickets through chat.\n\n"
                    "**Quick Start:**\n"
                    "• `ai create Add user authentication` - Smart ticket creation\n"
                    "• `create ticket` - Manual ticket creation\n"
                    "• `get ticket IA-123` - View tickets\n"
                    "• `help` - See all commands\n\n"
                    "Just describe what you need and I'll help! 🚀"
                )
                await turn_context.send_activity(welcome_message)