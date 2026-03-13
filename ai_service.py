import os
import json
from openai import OpenAI
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
from product_context import INDIGO_PRODUCT_CONTEXT, get_components_from_text
from context_manager import ProductContextManager
from datetime import datetime, timedelta

load_dotenv()

class AITicketGenerator:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not found in .env")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = os.getenv('OPENAI_MODEL', 'gpt-4o')
        self.product_context = INDIGO_PRODUCT_CONTEXT
        self.product_name = os.getenv('PRODUCT_NAME', 'Indigo Mobile App')
        self.context_manager = ProductContextManager()
        
        print(f"✅ AI Service initialized with OpenAI {self.model} for {self.product_name}")
    
    def analyze_conversation(
        self,
        conversation: str,
        reference_tickets: Optional[List[str]] = None,
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Analyze conversation with enhanced context from similar/reference tickets
        """
        
        # Build enhanced context
        enhanced_context = self.product_context
        
        # Add reference ticket context if provided
        if reference_tickets:
            ticket_context = self.context_manager.build_context_from_tickets(reference_tickets)
            enhanced_context += f"\n\n{ticket_context}"
        else:
            # Auto-discover similar tickets
            # similar = self.context_manager.get_similar_tickets(conversation, max_results=3)
            print("ℹ️ Similar ticket search disabled - using product context only")
            similar = []
            if similar:
                similar_context = "\n\n# Similar Tickets for Reference\n"
                for ticket in similar:
                    similar_context += f"\n## {ticket['key']}: {ticket['summary']}\n"
                    similar_context += f"Components: {', '.join(ticket['components'])}\n"
                    similar_context += f"Labels: {', '.join(ticket['labels'])}\n"
                    if ticket['acceptance_criteria']:
                        similar_context += f"Acceptance Criteria Pattern:\n{ticket['acceptance_criteria'][:300]}...\n"
                
                enhanced_context += similar_context
        
        system_prompt = f"""You are a senior Product Manager and JIRA expert for {self.product_name}.

{enhanced_context}

Your task is to analyze feature discussions and generate comprehensive, production-ready JIRA ticket structures.

CRITICAL REQUIREMENTS:

1. **Epic Details** (if major feature):
   - Platform coverage (Web, M-web, Android, IOS, 6SKI, Droid, Email)
   - Trip journey types (International/Domestic routes)
   - Sectors (Direct, Connecting, Round, Multicity, Codeshare)
   - Personas (Members, Anonymous, Rewards, Loyalty, Corporate)
   - Problem statement
   - Epic goals/benefits

2. **User Story Format**:
   - Follow "As a [persona], when I [action], I want [feature], so that [benefit]" format
   - Include detailed context
   - Specify all affected platforms
   - Clear acceptance criteria in Given-When-Then format

3. **Acceptance Criteria**:
   - Write comprehensive scenarios covering ALL edge cases
   - Use Given-When-Then format (Gherkin style)
   - Include scenarios for: Domestic, International, Different fare types, Different class types
   - Cover positive and negative test cases
   - Include validation rules

4. **Development Sub-tasks**:
   - Frontend: Specific UI components and screens
   - Backend: API endpoints, business logic
   - Database: Schema changes if needed
   - Integration: Third-party systems
   - Include technical implementation notes

5. **QA Sub-tasks**:
   - Functional testing scenarios
   - Integration testing
   - Performance testing (if applicable)
   - Security testing considerations
   - Accessibility testing
   - Cross-platform testing (iOS, Android, Web)
   - Regression testing impact

6. **Additional Fields**:
   - Due date (calculate based on story points: 1-2pts=2days, 3-5pts=1week, 8pts=2weeks, 13pts=3weeks)
   - Links to related tickets
   - Environment (Dev, QA, Staging, Production)

Use the similar tickets provided as reference for:
- Acceptance criteria format and depth
- Component assignment patterns
- Label conventions
- Level of technical detail expected

IMPORTANT: Return ONLY a valid JSON object with no additional text."""

        user_prompt = f"""Analyze this feature request and generate comprehensive JIRA tickets:

{conversation}

Return ONLY a JSON object with this structure:
{{
  "epic": {{
    "summary": "Epic title",
    "description": "Detailed epic description with problem statement and goals",
    "epic_name": "Short epic name",
    "platform": ["Web", "M-web", "Android", "IOS", "6SKI", "Droid", "Email"],
    "trip_journey": ["International", "Domestic"],
    "sectors": ["Direct", "Connecting", "Round", "Multicity", "Codeshare"],
    "personas": ["Members", "Anonymous", "Rewards", "Loyalty"],
    "problem_statement": "Clear problem statement",
    "goals": ["Goal 1", "Goal 2"]
  }},
  "story": {{
    "summary": "As a [persona], when I [action], I want [feature], so that [benefit]",
    "description": "Detailed story description with full context and platform details",
    "acceptance_criteria": [
      {{
        "scenario": "Scenario name (e.g., Domestic Economy passenger)",
        "given": "Given condition",
        "when": "When action",
        "then": "Then expected result"
      }}
    ],
    "story_points": 13,
    "priority": "High",
    "labels": ["barcode", "boarding-pass", "mobile-ios", "mobile-android", "web"],
    "components": ["Barcode-Service", "Check-in-Service", "Mobile-Frontend"],
    "due_date": "2025-12-15",
    "environment": ["Dev", "QA", "Staging", "Production"]
  }},
  "dev_subtasks": [
    {{
      "summary": "Frontend: Implement barcode V5 generation in React Native",
      "description": "Technical implementation details with specific requirements",
      "story_points": 5,
      "labels": ["frontend", "mobile"],
      "technical_notes": "Use IATA BCBP V5 standard, encode FAST field for business class",
      "acceptance_criteria": ["Specific technical validation"]
    }}
  ],
  "qa_subtasks": [
    {{
      "summary": "QA: Test barcode V5 with all fare types and class combinations",
      "description": "Comprehensive testing scenarios",
      "test_cases": [
        "Domestic Economy Saver fare - Verify standard barcode elements",
        "Domestic Business Stretch fare - Verify FAST field inclusion",
        "International Business LHR - Verify all V5 elements",
        "QR code scan at airport - Verify special services display"
      ],
      "platforms": ["iOS", "Android", "Web", "6SKI"],
      "test_data": "Use test PNRs for each scenario"
    }}
  ],
  "devops_subtask": {{
    "summary": "DevOps: Deploy barcode V5 service to production",
    "description": "Deployment steps and rollback plan"
  }}
}}

Critical: 
- Write 5-10 acceptance criteria scenarios covering all combinations
- QA test cases should cover ALL platforms, personas, and journey types
- Include both happy path and error scenarios
- Be as detailed as the reference tickets provided"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            response_text = response.choices[0].message.content
            ticket_structure = json.loads(response_text)
            
            # Calculate due dates based on story points
            if 'story' in ticket_structure:
                story_points = ticket_structure['story'].get('story_points', 5)
                due_date = self._calculate_due_date(story_points)
                ticket_structure['story']['due_date'] = due_date
            
            return {
                'success': True,
                'ticket_structure': ticket_structure,
                'raw_response': response_text,
                'context_used': enhanced_context[:500] + "..."
            }
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            return {
                'success': False,
                'error': f'Failed to parse AI response: {str(e)}',
                'raw_response': response_text if 'response_text' in locals() else None
            }
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    def _calculate_due_date(self, story_points: int) -> str:
        """Calculate due date based on story points"""
        days_map = {
            1: 2,
            2: 3,
            3: 5,
            5: 7,
            8: 14,
            13: 21,
            21: 30
        }
        
        days = days_map.get(story_points, 7)
        due_date = datetime.now() + timedelta(days=days)
        return due_date.strftime('%Y-%m-%d')