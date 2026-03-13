from typing import Dict, Any, List
from jira_service import JiraService
from ai_service import AITicketGenerator

class IntelligentTicketCreator:
    def __init__(self):
        self.jira = JiraService()
        self.ai = AITicketGenerator()
        print("✅ IntelligentTicketCreator initialized")
    
    def create_from_conversation(
        self,
        conversation: str,
        reference_tickets: List[str] = None,
        create_epic: bool = True,
        auto_create: bool = False
    ) -> Dict[str, Any]:
        """
        Create complete JIRA ticket structure from conversation
        
        Args:
            conversation: The feature discussion
            reference_tickets: List of ticket keys to use as reference
            create_epic: Whether to create an epic
            auto_create: If False, returns preview for approval
        
        Returns:
            Created tickets or preview
        """
        
        print("🤖 Analyzing conversation with AI...")
        
        # Step 1: Analyze conversation with context
        analysis = self.ai.analyze_conversation(
            conversation=conversation,
            reference_tickets=reference_tickets
        )
        
        if not analysis['success']:
            return {
                'success': False,
                'error': f"AI analysis failed: {analysis['error']}"
            }
        
        ticket_structure = analysis['ticket_structure']
        
        # Step 2: Preview mode - return structure for approval
        if not auto_create:
            return {
                'success': True,
                'mode': 'preview',
                'structure': ticket_structure,
                'message': 'Review the structure below. Reply "approve" to create tickets.'
            }
        
        # Step 3: Auto-create mode - create tickets in JIRA
        return self._create_tickets_from_structure(ticket_structure, create_epic)
    
    def _create_tickets_from_structure(
        self, 
        structure: Dict, 
        create_epic: bool = True
    ) -> Dict[str, Any]:
        """Helper to create tickets from approved structure"""
        
        print("📝 Creating tickets in JIRA...")
        created = {}
        
        try:
            # ====== STEP 1: Create Epic using create_issue() ======
            epic_key = None
            if create_epic and 'epic' in structure:
                epic_data = structure['epic']
                
                print("\n🔵 Creating Epic...")
                
                # Build epic description with fallback
                epic_description = epic_data.get('description', f"Epic: {epic_data['summary']}")
                
                # Add additional epic details
                if epic_data.get('problem_statement'):
                    epic_description += f"\n\n## Problem Statement\n{epic_data['problem_statement']}"
                
                if epic_data.get('goals'):
                    goals_text = "\n".join([f"- {goal}" for goal in epic_data['goals']])
                    epic_description += f"\n\n## Goals\n{goals_text}"
                
                if epic_data.get('platform'):
                    platforms = ", ".join(epic_data['platform'])
                    epic_description += f"\n\n## Platforms\n{platforms}"
                
                if epic_data.get('personas'):
                    personas = ", ".join(epic_data['personas'])
                    epic_description += f"\n\n## Target Personas\n{personas}"
                
                # Use create_issue() with Epic type
                epic_result = self.jira.create_issue(
                    summary=epic_data['summary'],
                    description=epic_description,
                    issue_type='Epic',
                    labels=epic_data.get('labels', []),
                    components=epic_data.get('components', [])
                )
                
                if epic_result['success']:
                    epic_key = epic_result['key']
                    created['epic'] = epic_result
                    print(f"✅ Epic created: {epic_key}")
                    print(f"   URL: {epic_result['url']}")
                else:
                    print(f"⚠️ Epic creation failed: {epic_result.get('error')}")
            
            # ====== STEP 2: Build Story Description with fallback ======
            story_data = structure['story']
            
            # Ensure description exists with fallback
            description = story_data.get('description', f"Story: {story_data['summary']}")
            
            # Add epic reference at the top
            if epic_key:
                description = f"**Part of Epic:** [{epic_key}]({self.jira.jira_url}/browse/{epic_key})\n\n{description}"
            
            # Format acceptance criteria
            if 'acceptance_criteria' in story_data:
                description += "\n\n---\n## Acceptance Criteria\n"
                for i, criterion in enumerate(story_data['acceptance_criteria'], 1):
                    if isinstance(criterion, dict):
                        description += f"\n### Scenario {i}: {criterion.get('scenario', 'Unnamed')}\n"
                        description += f"```gherkin\n"
                        description += f"Given {criterion.get('given', '')}\n"
                        description += f"When {criterion.get('when', '')}\n"
                        description += f"Then {criterion.get('then', '')}\n"
                        description += f"```\n"
                    else:
                        description += f"{i}. {criterion}\n"
            
            # Add epic metadata if present
            if 'epic' in structure:
                epic_info = structure['epic']
                description += "\n\n---\n## Epic Details\n"
                
                if epic_info.get('platform'):
                    description += f"**Platform:** {', '.join(epic_info['platform'])}\n\n"
                if epic_info.get('trip_journey'):
                    description += f"**Trip Journey:** {', '.join(epic_info['trip_journey'])}\n\n"
                if epic_info.get('sectors'):
                    description += f"**Sectors:** {', '.join(epic_info['sectors'])}\n\n"
                if epic_info.get('personas'):
                    description += f"**Personas:** {', '.join(epic_info['personas'])}\n\n"
            
            # ====== STEP 3: Create Story/Task with Epic as Parent ======
            print("\n🔵 Creating Story...")
            
            story_result = self.jira.create_issue(
                summary=story_data['summary'],
                description=description,
                issue_type='Task',
                priority=story_data.get('priority', 'Medium'),
                labels=story_data.get('labels', []),
                components=story_data.get('components', []),
                story_points=story_data.get('story_points'),
                epic_link=epic_key  # This will set Epic as parent
            )
            
            if not story_result['success']:
                return {
                    'success': False,
                    'error': f"Failed to create story: {story_result['error']}"
                }
            
            created['story'] = story_result
            story_key = story_result['key']
            print(f"✅ Story created: {story_key}")
            print(f"   URL: {story_result['url']}")
            
            if epic_key:
                print(f"   📘 Parent Epic: {epic_key}")
            
            # ====== STEP 4: Create Dev Sub-tasks ======
            dev_subtasks = []
            if structure.get('dev_subtasks'):
                print(f"\n🔵 Creating {len(structure['dev_subtasks'])} Dev Sub-tasks...")
                
                for i, subtask_data in enumerate(structure['dev_subtasks'], 1):
                    # Ensure description exists with fallback
                    subtask_description = subtask_data.get('description', f"Dev task: {subtask_data['summary']}")
                    
                    if 'technical_notes' in subtask_data:
                        subtask_description += f"\n\n**Technical Notes:**\n{subtask_data['technical_notes']}"
                    
                    if 'acceptance_criteria' in subtask_data:
                        subtask_description += f"\n\n**Acceptance Criteria:**\n"
                        for criterion in subtask_data['acceptance_criteria']:
                            subtask_description += f"- {criterion}\n"
                    
                    print(f"   Creating subtask {i}/{len(structure['dev_subtasks'])}...")
                    
                    subtask_result = self.jira.create_issue(
                        summary=subtask_data['summary'],
                        description=subtask_description,
                        issue_type='Subtask',
                        parent=story_key,
                        labels=subtask_data.get('labels', []),
                        story_points=subtask_data.get('story_points')
                    )
                    
                    if subtask_result['success']:
                        dev_subtasks.append(subtask_result)
                        print(f"   ✅ {subtask_result['key']}")
                    else:
                        print(f"   ⚠️ Failed: {subtask_result.get('error')}")
            
            created['dev_subtasks'] = dev_subtasks
            
            # ====== STEP 5: Create QA Sub-tasks ======
            qa_subtasks = []
            if structure.get('qa_subtasks'):
                print(f"\n🔵 Creating {len(structure['qa_subtasks'])} QA Sub-tasks...")
                
                for i, qa_data in enumerate(structure['qa_subtasks'], 1):
                    # Ensure description exists with fallback
                    qa_description = qa_data.get('description', f"QA task: {qa_data['summary']}")
                    
                    if 'test_cases' in qa_data:
                        qa_description += "\n\n**Test Cases:**\n"
                        for j, test_case in enumerate(qa_data['test_cases'], 1):
                            qa_description += f"{j}. {test_case}\n"
                    
                    if 'platforms' in qa_data:
                        qa_description += f"\n**Platforms:** {', '.join(qa_data['platforms'])}\n"
                    
                    if 'test_data' in qa_data:
                        qa_description += f"\n**Test Data:** {qa_data['test_data']}\n"
                    
                    print(f"   Creating QA subtask {i}/{len(structure['qa_subtasks'])}...")
                    
                    qa_result = self.jira.create_issue(
                        summary=qa_data['summary'],
                        description=qa_description,
                        issue_type='Subtask',
                        parent=story_key,
                        labels=['qa', 'testing']
                    )
                    
                    if qa_result['success']:
                        qa_subtasks.append(qa_result)
                        print(f"   ✅ {qa_result['key']}")
                    else:
                        print(f"   ⚠️ Failed: {qa_result.get('error')}")
            
            created['qa_subtasks'] = qa_subtasks
            
            # ====== STEP 6: Create DevOps Sub-task ======
            if 'devops_subtask' in structure:
                print(f"\n🔵 Creating DevOps Sub-task...")
                
                devops_data = structure['devops_subtask']
                # Ensure description exists with fallback
                devops_description = devops_data.get('description', f"DevOps task: {devops_data['summary']}")
                
                devops_result = self.jira.create_issue(
                    summary=devops_data['summary'],
                    description=devops_description,
                    issue_type='Subtask',
                    parent=story_key,
                    labels=['devops', 'deployment']
                )
                
                if devops_result['success']:
                    created['devops_subtask'] = devops_result
                    print(f"   ✅ {devops_result['key']}")
            
            # ====== STEP 7: Summary ======
            print("\n" + "="*60)
            print("✅ TICKET CREATION COMPLETE")
            print("="*60)
            
            if epic_key:
                print(f"📘 Epic: {epic_key}")
            print(f"📋 Story: {story_key}")
            if dev_subtasks:
                print(f"🔧 Dev Subtasks: {len(dev_subtasks)}")
                for st in dev_subtasks:
                    print(f"   - {st['key']}")
            if qa_subtasks:
                print(f"🧪 QA Subtasks: {len(qa_subtasks)}")
                for st in qa_subtasks:
                    print(f"   - {st['key']}")
            if 'devops_subtask' in created:
                print(f"🚀 DevOps: {created['devops_subtask']['key']}")
            
            print("="*60)
            
            return {
                'success': True,
                'mode': 'created',
                'tickets': created,
                'summary': self._generate_summary(created)
            }
            
        except Exception as e:
            print(f"\n❌ ERROR IN TICKET CREATION")
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e)
            }
    
    def _generate_summary(self, tickets: Dict) -> str:
        """Generate human-readable summary of created tickets"""
        summary = []
        
        if 'epic' in tickets:
            summary.append(f"📘 Epic: {tickets['epic']['key']}")
        
        if 'story' in tickets:
            summary.append(f"📋 Story: {tickets['story']['key']}")
        
        if 'dev_subtasks' in tickets and tickets['dev_subtasks']:
            summary.append(f"🔧 Dev Tasks: {len(tickets['dev_subtasks'])}")
            for subtask in tickets['dev_subtasks']:
                summary.append(f"  - {subtask['key']}")
        
        if 'qa_subtasks' in tickets and tickets['qa_subtasks']:
            summary.append(f"🧪 QA Tasks: {len(tickets['qa_subtasks'])}")
            for subtask in tickets['qa_subtasks']:
                summary.append(f"  - {subtask['key']}")
        
        if 'devops_subtask' in tickets:
            summary.append(f"🚀 DevOps: {tickets['devops_subtask']['key']}")
        
        return "\n".join(summary)
    
    def format_preview(self, structure: Dict) -> str:
        """Format ticket structure for preview"""
        lines = ["**📋 Ticket Structure Preview:**\n"]
        
        # Epic section
        if 'epic' in structure:
            epic = structure['epic']
            lines.append(f"**📘 Epic:**")
            lines.append(f"└─ {epic['summary']}")
            
            # Show epic metadata
            details = []
            if epic.get('platform'):
                details.append(f"Platform: {', '.join(epic['platform'])}")
            if epic.get('personas'):
                details.append(f"Personas: {', '.join(epic['personas'])}")
            if epic.get('trip_journey'):
                details.append(f"Journey: {', '.join(epic['trip_journey'])}")
            if details:
                lines.append(f"   {' | '.join(details)}")
            
            if epic.get('problem_statement'):
                prob = epic['problem_statement'][:100]
                lines.append(f"   Problem: {prob}...")
            lines.append("")
        
        # Story section
        story = structure['story']
        lines.append(f"**📋 Story:** ({story.get('story_points', '?')} points)")
        lines.append(f"└─ {story['summary']}")
        lines.append(f"   Priority: {story.get('priority', 'Medium')}")
        
        if story.get('labels'):
            labels = story.get('labels', [])[:5]
            lines.append(f"   Labels: {', '.join(labels)}")
        
        if story.get('components'):
            comps = story.get('components', [])[:3]
            lines.append(f"   Components: {', '.join(comps)}")
        
        if story.get('due_date'):
            lines.append(f"   Due Date: {story['due_date']}")
        
        lines.append("")
        
        # Acceptance criteria summary
        if 'acceptance_criteria' in story:
            criteria_count = len(story['acceptance_criteria'])
            lines.append(f"**Acceptance Criteria:** ({criteria_count} scenarios)")
            
            # Show first 3 scenarios
            for i, criterion in enumerate(story['acceptance_criteria'][:3], 1):
                if isinstance(criterion, dict):
                    scenario_name = criterion.get('scenario', 'Scenario')
                    lines.append(f"{i}. **{scenario_name}**")
                    given = criterion.get('given', '')[:60]
                    lines.append(f"   Given: {given}...")
                else:
                    criterion_text = criterion[:80] if len(criterion) > 80 else criterion
                    lines.append(f"{i}. {criterion_text}")
            
            if criteria_count > 3:
                lines.append(f"   ... and {criteria_count - 3} more scenarios")
            lines.append("")
        
        # Dev subtasks
        if structure.get('dev_subtasks'):
            dev_count = len(structure['dev_subtasks'])
            lines.append(f"**🔧 Dev Sub-tasks:** ({dev_count})")
            for i, subtask in enumerate(structure['dev_subtasks'][:5], 1):
                points = subtask.get('story_points', '?')
                summary = subtask['summary'][:70]
                lines.append(f"{i}. {summary} ({points} pts)")
            if dev_count > 5:
                lines.append(f"   ... and {dev_count - 5} more")
            lines.append("")
        
        # QA subtasks
        if structure.get('qa_subtasks'):
            qa_count = len(structure['qa_subtasks'])
            lines.append(f"**🧪 QA Sub-tasks:** ({qa_count})")
            for i, qa in enumerate(structure['qa_subtasks'][:5], 1):
                summary = qa['summary'][:70]
                lines.append(f"{i}. {summary}")
            if qa_count > 5:
                lines.append(f"   ... and {qa_count - 5} more")
            lines.append("")
        
        # DevOps subtask
        if structure.get('devops_subtask'):
            lines.append(f"**🚀 DevOps:**")
            summary = structure['devops_subtask']['summary']
            lines.append(f"└─ {summary}\n")
        
        # Summary
        total_tasks = 0
        if 'epic' in structure:
            total_tasks += 1
        total_tasks += 1  # Story
        total_tasks += len(structure.get('dev_subtasks', []))
        total_tasks += len(structure.get('qa_subtasks', []))
        if structure.get('devops_subtask'):
            total_tasks += 1
        
        lines.append("---")
        lines.append(f"**Total: {total_tasks} tickets will be created**")
        lines.append("")
        lines.append("Reply **'approve'** to create these tickets in JIRA")
        lines.append("Reply **'cancel'** to discard")
        
        return "\n".join(lines)