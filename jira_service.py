import os
from jira import JIRA
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

class JiraService:
    def __init__(self):
        """Initialize JIRA connection"""
        self.jira_url = os.getenv('JIRA_URL')
        self.jira_email = os.getenv('JIRA_EMAIL')
        self.jira_token = os.getenv('JIRA_API_TOKEN')
        self.default_project = os.getenv('JIRA_PROJECT_KEY')
        
        if not all([self.jira_url, self.jira_email, self.jira_token]):
            raise ValueError("JIRA credentials not configured in .env file")
        
        # Initialize JIRA client
        self.client = JIRA(
            server=self.jira_url,
            basic_auth=(self.jira_email, self.jira_token)
        )
        
        print(f"✅ JIRA connected: {self.jira_url}")
    
    # ==================== CREATE OPERATIONS ====================

    # def create_issue(
    #     self,
    #     summary: str,
    #     description: str,
    #     issue_type: str = "Task",
    #     project: Optional[str] = None,
    #     assignee: Optional[str] = None,
    #     priority: Optional[str] = None,
    #     labels: Optional[List[str]] = None,
    #     components: Optional[List[str]] = None,
    #     story_points: Optional[int] = None,
    #     epic_link: Optional[str] = None,
    #     parent: Optional[str] = None
    # ) -> Dict[str, Any]:
    #     """Create a JIRA issue"""
    #     project_key = project or self.default_project
        
    #     # Validate issue type exists
    #     valid_issue_types = self._get_valid_issue_types(project_key)
        
    #     if issue_type not in valid_issue_types:
    #         # Try to map to valid type
    #         issue_type = self._map_issue_type(issue_type, valid_issue_types)
    #         print(f"⚠️ Mapped issue type to: {issue_type}")
        
    #     # Build issue fields
    #     fields = {
    #         'project': {'key': project_key},
    #         'summary': summary,
    #         'description': description,
    #         'issuetype': {'name': issue_type}
    #     }
        
    #     # Add optional fields
    #     if assignee:
    #         try:
    #             fields['assignee'] = {'accountId': self._get_user_account_id(assignee)}
    #         except:
    #             pass
        
    #     if priority:
    #         fields['priority'] = {'name': priority}
        
    #     if labels:
    #         fields['labels'] = labels
        
    #     if components:
    #         fields['components'] = [{'name': comp} for comp in components]
        
    #     # Parent (for Sub-tasks)
    #     if parent and issue_type == 'Sub-task':
    #         fields['parent'] = {'key': parent}
        
    #     try:
    #         issue = self.client.create_issue(fields=fields)
    #         return {
    #             'success': True,
    #             'key': issue.key,
    #             'id': issue.id,
    #             'url': f"{self.jira_url}/browse/{issue.key}",
    #             'summary': summary,
    #             'type': issue_type
    #         }
    #     except Exception as e:
    #         return {
    #             'success': False,
    #             'error': str(e),
    #             'fields_sent': fields
    #         }

    def create_issue(
        self,
        summary: str,
        description: str,
        issue_type: str = "Task",
        project: Optional[str] = None,
        assignee: Optional[str] = None,
        priority: Optional[str] = None,
        labels: Optional[List[str]] = None,
        components: Optional[List[str]] = None,
        story_points: Optional[int] = None,
        epic_link: Optional[str] = None,
        parent: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a JIRA issue"""
        project_key = project or self.default_project
        
        # Validate issue type exists
        valid_issue_types = self._get_valid_issue_types(project_key)
        
        if issue_type not in valid_issue_types:
            issue_type = self._map_issue_type(issue_type, valid_issue_types)
            print(f"⚠️ Mapped issue type to: {issue_type}")
        
        # Build issue fields
        fields = {
            'project': {'key': project_key},
            'summary': summary,
            'description': description,
            'issuetype': {'name': issue_type}
        }
        
        # Add optional fields
        if assignee:
            try:
                fields['assignee'] = {'accountId': self._get_user_account_id(assignee)}
            except:
                pass
        
        if priority:
            fields['priority'] = {'name': priority}
        
        if labels:
            fields['labels'] = labels
        
        if components:
            fields['components'] = [{'name': comp} for comp in components]
        
        # ========== PARENT FIELD LOGIC ==========
        # Parent field works for:
        # 1. Subtasks → Story/Task (use 'parent' parameter)
        # 2. Stories/Tasks → Epic (use 'epic_link' parameter, but set as 'parent' field)
        
        if parent and issue_type == 'Subtask':
            # For subtasks, parent is the Story/Task
            fields['parent'] = {'key': parent}
            print(f"✅ Set parent (Subtask → Story): {parent}")
        
        elif epic_link and issue_type not in ['Epic', 'Subtask']:
            # For Stories/Tasks, epic_link becomes the parent (Epic)
            fields['parent'] = {'key': epic_link}
            print(f"✅ Set parent (Story → Epic): {epic_link}")
        
        try:
            issue = self.client.create_issue(fields=fields)
            
            print(f"✅ Created {issue_type}: {issue.key}")
            
            return {
                'success': True,
                'key': issue.key,
                'id': issue.id,
                'url': f"{self.jira_url}/browse/{issue.key}",
                'summary': summary,
                'type': issue_type
            }
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Failed to create {issue_type}: {error_msg}")
            
            # If parent field failed, try without it
            if 'parent' in fields:
                print("⚠️ Retrying without parent field...")
                try:
                    fields_without_parent = {k: v for k, v in fields.items() if k != 'parent'}
                    issue = self.client.create_issue(fields=fields_without_parent)
                    
                    print(f"✅ Created {issue_type} without parent: {issue.key}")
                    print(f"⚠️ You'll need to manually link to parent in JIRA UI")
                    
                    return {
                        'success': True,
                        'key': issue.key,
                        'id': issue.id,
                        'url': f"{self.jira_url}/browse/{issue.key}",
                        'summary': summary,
                        'type': issue_type,
                        'warning': 'Created without parent link'
                    }
                except Exception as e2:
                    return {
                        'success': False,
                        'error': str(e2),
                        'fields_sent': fields_without_parent
                    }
            
            return {
                'success': False,
                'error': error_msg,
                'fields_sent': fields
            }

    def _get_valid_issue_types(self, project_key: str) -> List[str]:
        """Get valid issue types for a project"""
        try:
            if not hasattr(self, '_cached_issue_types'):
                self._cached_issue_types = {}
            
            if project_key in self._cached_issue_types:
                return self._cached_issue_types[project_key]
            
            meta = self.client.createmeta(
                projectKeys=project_key,
                expand='projects.issuetypes'
            )
            
            issue_types = []
            if 'projects' in meta and len(meta['projects']) > 0:
                for it in meta['projects'][0].get('issuetypes', []):
                    issue_types.append(it['name'])
            
            self._cached_issue_types[project_key] = issue_types
            return issue_types
            
        except Exception as e:
            print(f"⚠️ Could not fetch issue types: {e}")
            return ['Task', 'Bug', 'Sub-task']  # Safe defaults

    def _map_issue_type(self, requested_type: str, valid_types: List[str]) -> str:
        """Map requested issue type to valid one"""
        
        # Direct match (case-insensitive)
        for valid in valid_types:
            if requested_type.lower() == valid.lower():
                return valid
        
        # Mapping rules
        mappings = {
            'story': ['Story', 'Task', 'User Story'],
            'task': ['Task', 'Story'],
            'bug': ['Bug', 'Defect', 'Task'],
            'epic': ['Epic', 'Task'],
            'sub-task': ['Sub-task', 'Subtask', 'Task'],
            'subtask': ['Sub-task', 'Subtask', 'Task']
        }
        
        requested_lower = requested_type.lower()
        if requested_lower in mappings:
            for candidate in mappings[requested_lower]:
                if candidate in valid_types:
                    return candidate
        
        # Fallback to first valid type (usually Task)
        return valid_types[0] if valid_types else 'Task'

    # def create_epic(
    #     self,
    #     summary: str,
    #     description: str,
    #     epic_name: str,
    #     project: Optional[str] = None
    # ) -> Dict[str, Any]:
    #     """Create an Epic (or Task if Epic not available)"""
    #     project_key = project or self.default_project
        
    #     # Check if Epic is available
    #     valid_types = self._get_valid_issue_types(project_key)
        
    #     if 'Epic' not in valid_types:
    #         print("⚠️ Epic not available, creating as Task with [EPIC] label")
    #         return self.create_issue(
    #             summary=f"[EPIC] {summary}",
    #             description=description,
    #             issue_type='Task',
    #             project=project_key,
    #             labels=['epic', 'epic-equivalent']
    #         )
        
    #     fields = {
    #         'project': {'key': project_key},
    #         'summary': summary,
    #         'description': description,
    #         'issuetype': {'name': 'Epic'}
    #     }
        
    #     # Epic Name field (custom field - varies by JIRA instance)
    #     # Try common field IDs
    #     for field_id in ['customfield_10011', 'customfield_10010', 'customfield_10000']:
    #         try:
    #             fields[field_id] = epic_name
    #             break
    #         except:
    #             continue
        
    #     try:
    #         issue = self.client.create_issue(fields=fields)
    #         return {
    #             'success': True,
    #             'key': issue.key,
    #             'url': f"{self.jira_url}/browse/{issue.key}",
    #             'summary': summary
    #         }
    #     except Exception as e:
    #         # Fallback: create as Task
    #         print(f"⚠️ Epic creation failed, creating as Task: {e}")
    #         return self.create_issue(
    #             summary=f"[EPIC] {summary}",
    #             description=description,
    #             issue_type='Task',
    #             project=project_key,
    #             labels=['epic']
    #         ) 

    def create_epic(
        self,
        summary: str,
        description: str,
        epic_name: str,
        project: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create an Epic"""
        project_key = project or self.default_project
        
        # Check if Epic type is available
        valid_types = self._get_valid_issue_types(project_key)
        
        if 'Epic' not in valid_types:
            print("⚠️ Epic issue type not available, creating as Feature")
            return self.create_issue(
                summary=summary,
                description=description,
                issue_type='Feature',
                project=project_key,
                labels=['epic-level', 'initiative']
            )
        
        # Build fields - NO custom Epic Name field needed!
        fields = {
            'project': {'key': project_key},
            'summary': summary,
            'description': description,
            'issuetype': {'name': 'Epic'}
        }
        
        try:
            issue = self.client.create_issue(fields=fields)
            print(f"✅ Epic created: {issue.key}")
            return {
                'success': True,
                'key': issue.key,
                'id': issue.id,
                'url': f"{self.jira_url}/browse/{issue.key}",
                'summary': summary,
                'type': 'Epic'
            }
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Epic creation failed: {error_msg}")
            
            # Fallback: Create as Feature
            print("⚠️ Creating as Feature instead")
            return self.create_issue(
                summary=summary,
                description=description,
                issue_type='Feature',
                project=project_key,
                labels=['epic-level', 'initiative']
            )
        
    def create_story_with_subtasks(
        self,
        story_summary: str,
        story_description: str,
        subtasks: List[Dict[str, str]],
        story_points: Optional[int] = None,
        epic_link: Optional[str] = None,
        project: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a Story with multiple Sub-tasks
        
        Args:
            story_summary: Story title
            story_description: Story description
            subtasks: List of dicts with 'summary' and 'description'
            story_points: Story points
            epic_link: Epic to link to
            project: Project key
        
        Returns:
            Dict with story and subtask details
        """
        # Create the story
        story_result = self.create_issue(
            summary=story_summary,
            description=story_description,
            issue_type='Story',
            story_points=story_points,
            epic_link=epic_link,
            project=project
        )
        
        if not story_result['success']:
            return story_result
        
        story_key = story_result['key']
        created_subtasks = []
        
        # Create subtasks
        for subtask in subtasks:
            subtask_result = self.create_issue(
                summary=subtask['summary'],
                description=subtask.get('description', ''),
                issue_type='Sub-task',
                parent=story_key,
                project=project
            )
            
            if subtask_result['success']:
                created_subtasks.append(subtask_result)
        
        return {
            'success': True,
            'story': story_result,
            'subtasks': created_subtasks,
            'total_subtasks': len(created_subtasks)
        }
    
    # ==================== READ OPERATIONS ====================
    
    def get_issue(self, issue_key: str) -> Dict[str, Any]:
        """Get issue details"""
        try:
            issue = self.client.issue(issue_key)
            return {
                'success': True,
                'key': issue.key,
                'summary': issue.fields.summary,
                'description': issue.fields.description,
                'status': issue.fields.status.name,
                'assignee': issue.fields.assignee.displayName if issue.fields.assignee else 'Unassigned',
                'type': issue.fields.issuetype.name,
                'priority': issue.fields.priority.name if issue.fields.priority else 'None',
                'url': f"{self.jira_url}/browse/{issue.key}",
                'created': str(issue.fields.created),
                'updated': str(issue.fields.updated)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    # def search_issues(
    #     self,
    #     jql: Optional[str] = None,
    #     text: Optional[str] = None,
    #     issue_type: Optional[str] = None,
    #     status: Optional[str] = None,
    #     max_results: int = 50
    # ) -> Dict[str, Any]:
    #     """
    #     Search for issues
        
    #     Args:
    #         jql: Custom JQL query
    #         text: Text search in summary/description
    #         issue_type: Filter by issue type
    #         status: Filter by status
    #         max_results: Maximum results to return
    #     """
    #     if jql:
    #         query = jql
    #     else:
    #         # Build JQL from parameters
    #         conditions = [f"project = {self.default_project}"]
            
    #         if text:
    #             conditions.append(f"text ~ '{text}'")
    #         if issue_type:
    #             conditions.append(f"issuetype = '{issue_type}'")
    #         if status:
    #             conditions.append(f"status = '{status}'")
            
    #         query = " AND ".join(conditions)
        
    #     try:
    #         issues = self.client.search_issues(query, maxResults=max_results)
    #         results = []
            
    #         for issue in issues:
    #             results.append({
    #                 'key': issue.key,
    #                 'summary': issue.fields.summary,
    #                 'status': issue.fields.status.name,
    #                 'type': issue.fields.issuetype.name,
    #                 'url': f"{self.jira_url}/browse/{issue.key}"
    #             })
            
    #         return {
    #             'success': True,
    #             'count': len(results),
    #             'issues': results,
    #             'query': query
    #         }
    #     except Exception as e:
    #         return {
    #             'success': False,
    #             'error': str(e)
    #         }
    

    def search_issues(
        self,
        jql: Optional[str] = None,
        text: Optional[str] = None,
        issue_type: Optional[str] = None,
        status: Optional[str] = None,
        max_results: int = 50
    ) -> Dict[str, Any]:
        """Search for issues using JQL"""
        
        # Build JQL query
        jql_parts = [f"project = {self.default_project}"]
        
        if jql:
            jql_parts.append(jql)
        
        if text:
            jql_parts.append(f'text ~ "{text}"')
        
        if issue_type:
            jql_parts.append(f'issuetype = "{issue_type}"')
        
        if status:
            jql_parts.append(f'status = "{status}"')
        
        jql_query = " AND ".join(jql_parts)
        jql_query += " ORDER BY created DESC"
        
        try:
            # This uses API v3 by default
            issues = self.client.search_issues(jql_query, maxResults=max_results)
            
            results = []
            for issue in issues:
                results.append({
                    'key': issue.key,
                    'summary': issue.fields.summary,
                    'status': issue.fields.status.name,
                    'type': issue.fields.issuetype.name,
                    'url': f"{self.jira_url}/browse/{issue.key}"
                })
            
            return {
                'success': True,
                'issues': results,
                'count': len(results)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'issues': [],
                'count': 0
            }
    # ==================== UPDATE OPERATIONS ====================
    
    # def update_issue(
    #     self,
    #     issue_key: str,
    #     summary: Optional[str] = None,
    #     description: Optional[str] = None,
    #     assignee: Optional[str] = None,
    #     priority: Optional[str] = None,
    #     labels: Optional[List[str]] = None,
    #     story_points: Optional[int] = None
    # ) -> Dict[str, Any]:
    #     """Update issue fields"""
    #     try:
    #         issue = self.client.issue(issue_key)
    #         update_fields = {}
            
    #         if summary:
    #             update_fields['summary'] = summary
    #         if description:
    #             update_fields['description'] = description
    #         if assignee:
    #             update_fields['assignee'] = {'accountId': self._get_user_account_id(assignee)}
    #         if priority:
    #             update_fields['priority'] = {'name': priority}
    #         if labels:
    #             update_fields['labels'] = labels
    #         if story_points:
    #             update_fields['customfield_10016'] = story_points
            
    #         issue.update(fields=update_fields)
            
    #         return {
    #             'success': True,
    #             'key': issue_key,
    #             'message': 'Issue updated successfully',
    #             'url': f"{self.jira_url}/browse/{issue_key}"
    #         }
    #     except Exception as e:
    #         return {
    #             'success': False,
    #             'error': str(e)
    #         }
    
    # def add_comment(self, issue_key: str, comment: str) -> Dict[str, Any]:
    #     """Add a comment to an issue"""
    #     try:
    #         self.client.add_comment(issue_key, comment)
    #         return {
    #             'success': True,
    #             'key': issue_key,
    #             'message': 'Comment added successfully'
    #         }
    #     except Exception as e:
    #         return {
    #             'success': False,
    #             'error': str(e)
    #         }
    

    # Add this enhanced method to your jira_service.py
# Replace the existing add_comment and update_issue methods

    def add_comment(self, issue_key: str, comment: str) -> Dict[str, Any]:
        """Add a comment to an issue - ENHANCED WITH LOGGING"""
        print(f"\n{'='*60}")
        print(f"🔍 JIRA SERVICE: add_comment")
        print(f"{'='*60}")
        print(f"Issue key: '{issue_key}'")
        print(f"Comment: '{comment[:100]}...'")
        print(f"JIRA URL: {self.jira_url}")
        print(f"JIRA Email: {self.jira_email}")
        print(f"Project: {self.default_project}")
        
        try:
            # First, verify issue exists
            print(f"\n1️⃣ Verifying issue exists...")
            try:
                issue = self.client.issue(issue_key)
                print(f"   ✅ Issue exists: {issue.fields.summary[:50]}")
                print(f"   Status: {issue.fields.status.name}")
                print(f"   Type: {issue.fields.issuetype.name}")
            except Exception as verify_error:
                print(f"   ❌ Cannot access issue: {verify_error}")
                return {
                    'success': False,
                    'error': f"Cannot access issue {issue_key}: {str(verify_error)}"
                }
            
            # Now add comment
            print(f"\n2️⃣ Adding comment...")
            result = self.client.add_comment(issue_key, comment)
            print(f"   ✅ Comment added successfully")
            print(f"   Comment ID: {result.id if hasattr(result, 'id') else 'N/A'}")
            print(f"{'='*60}\n")
            
            return {
                'success': True,
                'key': issue_key,
                'message': 'Comment added successfully'
            }
        except Exception as e:
            print(f"\n❌ ERROR adding comment:")
            print(f"   Exception type: {type(e).__name__}")
            print(f"   Exception message: {str(e)}")
            
            # Print detailed error info
            if hasattr(e, 'status_code'):
                print(f"   Status code: {e.status_code}")
            if hasattr(e, 'text'):
                print(f"   Response text: {e.text[:200]}")
            if hasattr(e, 'url'):
                print(f"   URL: {e.url}")
            
            import traceback
            print(f"\n   Full traceback:")
            traceback.print_exc()
            print(f"{'='*60}\n")
            
            return {
                'success': False,
                'error': str(e)
            }


    def update_issue(
        self,
        issue_key: str,
        summary: Optional[str] = None,
        description: Optional[str] = None,
        assignee: Optional[str] = None,
        priority: Optional[str] = None,
        labels: Optional[List[str]] = None,
        story_points: Optional[int] = None
    ) -> Dict[str, Any]:
        """Update an issue - ENHANCED WITH LOGGING"""
        print(f"\n{'='*60}")
        print(f"🔍 JIRA SERVICE: update_issue")
        print(f"{'='*60}")
        print(f"Issue key: '{issue_key}'")
        print(f"Summary: {summary}")
        print(f"Description: {description[:50] if description else None}...")
        print(f"Assignee: {assignee}")
        print(f"Priority: {priority}")
        print(f"Labels: {labels}")
        print(f"Story points: {story_points}")
        print(f"JIRA URL: {self.jira_url}")
        
        try:
            # First, verify issue exists
            print(f"\n1️⃣ Fetching issue...")
            issue = self.client.issue(issue_key)
            print(f"   ✅ Issue exists: {issue.fields.summary[:50]}")
            
            # Build update fields
            update_fields = {}
            
            if summary:
                update_fields['summary'] = summary
                print(f"   Will update summary to: {summary}")
            if description:
                update_fields['description'] = description
                print(f"   Will update description")
            if assignee:
                update_fields['assignee'] = {'accountId': self._get_user_account_id(assignee)}
                print(f"   Will update assignee to: {assignee}")
            if priority:
                update_fields['priority'] = {'name': priority}
                print(f"   Will update priority to: {priority}")
            if labels:
                update_fields['labels'] = labels
                print(f"   Will update labels to: {labels}")
            if story_points:
                update_fields['customfield_10016'] = story_points
                print(f"   Will update story points to: {story_points}")
            
            print(f"\n2️⃣ Updating issue...")
            print(f"   Fields to update: {list(update_fields.keys())}")
            
            issue.update(fields=update_fields)
            print(f"   ✅ Issue updated successfully")
            print(f"{'='*60}\n")
            
            return {
                'success': True,
                'key': issue_key,
                'message': 'Issue updated successfully',
                'url': f"{self.jira_url}/browse/{issue_key}"
            }
        except Exception as e:
            print(f"\n❌ ERROR updating issue:")
            print(f"   Exception type: {type(e).__name__}")
            print(f"   Exception message: {str(e)}")
            
            if hasattr(e, 'status_code'):
                print(f"   Status code: {e.status_code}")
            if hasattr(e, 'text'):
                print(f"   Response text: {e.text[:200]}")
            
            import traceback
            print(f"\n   Full traceback:")
            traceback.print_exc()
            print(f"{'='*60}\n")
            
            return {
                'success': False,
                'error': str(e)
            }
    def transition_issue(
        self,
        issue_key: str,
        transition_name: str
    ) -> Dict[str, Any]:
        """
        Transition issue to a new status
        
        Common transitions: "To Do", "In Progress", "Done", "Closed"
        """
        try:
            issue = self.client.issue(issue_key)
            
            # Get available transitions
            transitions = self.client.transitions(issue)
            transition_id = None
            
            for t in transitions:
                if t['name'].lower() == transition_name.lower():
                    transition_id = t['id']
                    break
            
            if not transition_id:
                available = [t['name'] for t in transitions]
                return {
                    'success': False,
                    'error': f"Transition '{transition_name}' not found",
                    'available_transitions': available
                }
            
            self.client.transition_issue(issue, transition_id)
            
            return {
                'success': True,
                'key': issue_key,
                'message': f"Transitioned to '{transition_name}'",
                'url': f"{self.jira_url}/browse/{issue_key}"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    # ==================== HELPER METHODS ====================
    
    def _get_user_account_id(self, email_or_username: str) -> str:
        """Get user account ID from email or username"""
        try:
            users = self.client.search_users(email_or_username)
            if users:
                return users[0].accountId
            return email_or_username
        except:
            return email_or_username
    
    def get_project_info(self, project_key: Optional[str] = None) -> Dict[str, Any]:
        """Get project information"""
        project_key = project_key or self.default_project
        try:
            project = self.client.project(project_key)
            return {
                'success': True,
                'key': project.key,
                'name': project.name,
                'lead': project.lead.displayName,
                'url': f"{self.jira_url}/browse/{project.key}"
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_available_transitions(self, issue_key: str) -> Dict[str, Any]:
        """Get available transitions for an issue"""
        try:
            issue = self.client.issue(issue_key)
            transitions = self.client.transitions(issue)
            
            return {
                'success': True,
                'key': issue_key,
                'transitions': [
                    {'id': t['id'], 'name': t['name']}
                    for t in transitions
                ]
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def link_issues(
        self,
        from_issue: str,
        to_issue: str,
        link_type: str = "Relates"
    ) -> Dict[str, Any]:
        """
        Link two issues together
        
        Args:
            from_issue: Source issue key (e.g., Story)
            to_issue: Destination issue key (e.g., Epic)
            link_type: Type of link
        
        Returns:
            Result dict
        """
        try:
            print(f"🔗 Attempting to link {from_issue} → {to_issue} ({link_type})")
            
            # Method 1: Try standard link creation
            try:
                self.client.create_issue_link(
                    type=link_type,
                    inwardIssue=from_issue,
                    outwardIssue=to_issue
                )
                print(f"✅ Link created successfully using create_issue_link")
                return {'success': True, 'message': f'Linked {from_issue} to {to_issue}'}
            except Exception as e1:
                print(f"⚠️ Method 1 failed: {e1}")
                
                # Method 2: Try with explicit link type object
                try:
                    link_types = self.client.issue_link_types()
                    link_type_obj = None
                    
                    for lt in link_types:
                        if lt.name.lower() == link_type.lower():
                            link_type_obj = lt
                            break
                    
                    if not link_type_obj and link_types:
                        # Use first available link type
                        link_type_obj = link_types[0]
                        print(f"⚠️ Using fallback link type: {link_type_obj.name}")
                    
                    if link_type_obj:
                        self.client.create_issue_link(
                            type=link_type_obj.name,
                            inwardIssue=from_issue,
                            outwardIssue=to_issue
                        )
                        print(f"✅ Link created using {link_type_obj.name}")
                        return {'success': True, 'message': f'Linked using {link_type_obj.name}'}
                    else:
                        raise Exception("No link types available")
                        
                except Exception as e2:
                    print(f"⚠️ Method 2 failed: {e2}")
                    
                    # Method 3: Add as comment (fallback)
                    try:
                        comment_text = f"This story is part of Epic: [{to_issue}]({self.jira_url}/browse/{to_issue})"
                        self.add_comment(from_issue, comment_text)
                        print(f"✅ Added comment linking to epic")
                        return {
                            'success': True,
                            'message': f'Added comment linking to {to_issue} (link creation not supported)'
                        }
                    except Exception as e3:
                        print(f"⚠️ Method 3 (comment) also failed: {e3}")
                        raise e3
            
        except Exception as e:
            error_msg = str(e)
            print(f"❌ All linking methods failed: {error_msg}")
            return {
                'success': False,
                'error': error_msg
            }