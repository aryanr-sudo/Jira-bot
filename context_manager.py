import os
from typing import Dict, List, Any, Optional
from jira import JIRA
from dotenv import load_dotenv

load_dotenv()

class ProductContextManager:
    def __init__(self):
        self.jira = JIRA(
            server=os.getenv('JIRA_URL'),
            basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
        )
        self.project_key = os.getenv('JIRA_PROJECT_KEY')
        self.context_cache = {}
    
    def get_similar_tickets(self, description: str, max_results: int = 5) -> List[Dict]:
        """
        Find similar JIRA tickets based on description
        """
        # Search for tickets with similar keywords
        keywords = self._extract_keywords(description)
        
        # Build JQL query
        jql_parts = [f"project = {self.project_key}"]
        
        if keywords:
            keyword_query = " OR ".join([f'text ~ "{kw}"' for kw in keywords[:5]])
            jql_parts.append(f"({keyword_query})")
        
        jql = " AND ".join(jql_parts)
        jql += " ORDER BY created DESC"
        
        try:
            issues = self.jira.search_issues(jql, maxResults=max_results)
            
            similar_tickets = []
            for issue in issues:
                ticket_info = {
                    'key': issue.key,
                    'summary': issue.fields.summary,
                    'description': issue.fields.description or '',
                    'type': issue.fields.issuetype.name,
                    'status': issue.fields.status.name,
                    'components': [c.name for c in issue.fields.components] if issue.fields.components else [],
                    'labels': issue.fields.labels if hasattr(issue.fields, 'labels') else [],
                    'acceptance_criteria': self._extract_acceptance_criteria(issue.fields.description or '')
                }
                similar_tickets.append(ticket_info)
            
            return similar_tickets
        except Exception as e:
            print(f"⚠️ Error searching similar tickets: {e}")
            return []
    
    def get_ticket_details(self, ticket_key: str) -> Optional[Dict]:
        """
        Get detailed information about a specific ticket
        """
        try:
            issue = self.jira.issue(ticket_key, expand='changelog')
            
            return {
                'key': issue.key,
                'summary': issue.fields.summary,
                'description': issue.fields.description or '',
                'type': issue.fields.issuetype.name,
                'status': issue.fields.status.name,
                'priority': issue.fields.priority.name if issue.fields.priority else 'None',
                'assignee': issue.fields.assignee.displayName if issue.fields.assignee else 'Unassigned',
                'reporter': issue.fields.reporter.displayName if issue.fields.reporter else 'Unknown',
                'components': [c.name for c in issue.fields.components] if issue.fields.components else [],
                'labels': issue.fields.labels if hasattr(issue.fields, 'labels') else [],
                'acceptance_criteria': self._extract_acceptance_criteria(issue.fields.description or ''),
                'subtasks': [{'key': st.key, 'summary': st.fields.summary} for st in issue.fields.subtasks] if hasattr(issue.fields, 'subtasks') else [],
                'created': str(issue.fields.created),
                'updated': str(issue.fields.updated)
            }
        except Exception as e:
            print(f"⚠️ Error getting ticket {ticket_key}: {e}")
            return None
    
    def build_context_from_tickets(self, ticket_keys: List[str]) -> str:
        """
        Build comprehensive context from multiple reference tickets
        """
        context_parts = ["# Reference Tickets Context\n"]
        
        for key in ticket_keys:
            ticket = self.get_ticket_details(key)
            if ticket:
                context_parts.append(f"\n## {ticket['key']}: {ticket['summary']}")
                context_parts.append(f"**Type:** {ticket['type']}")
                context_parts.append(f"**Status:** {ticket['status']}")
                context_parts.append(f"**Components:** {', '.join(ticket['components'])}")
                context_parts.append(f"**Labels:** {', '.join(ticket['labels'])}")
                context_parts.append(f"\n**Description:**\n{ticket['description'][:500]}...")
                
                if ticket['acceptance_criteria']:
                    context_parts.append(f"\n**Acceptance Criteria:**\n{ticket['acceptance_criteria']}")
                
                if ticket['subtasks']:
                    context_parts.append(f"\n**Sub-tasks ({len(ticket['subtasks'])}):**")
                    for st in ticket['subtasks'][:5]:
                        context_parts.append(f"- {st['key']}: {st['summary']}")
        
        return "\n".join(context_parts)
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Remove common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                     'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'be', 'been',
                     'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
                     'can', 'could', 'may', 'might', 'must', 'shall'}
        
        words = text.lower().split()
        keywords = [w for w in words if w not in stop_words and len(w) > 3]
        
        # Return top keywords
        return list(set(keywords))[:10]
    
    def _extract_acceptance_criteria(self, description: str) -> str:
        """Extract acceptance criteria from description"""
        if not description:
            return ""
        
        # Look for acceptance criteria section
        lower_desc = description.lower()
        
        markers = [
            'acceptance criteria',
            'acceptance criterion',
            'ac:',
            'scenarios:',
            'given',
            'when',
            'then'
        ]
        
        for marker in markers:
            if marker in lower_desc:
                start_idx = lower_desc.find(marker)
                # Extract next 500 characters
                return description[start_idx:start_idx + 500]
        
        return ""