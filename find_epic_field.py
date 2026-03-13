from jira import JIRA
import os
from dotenv import load_dotenv

load_dotenv()

jira = JIRA(
    server=os.getenv('JIRA_URL'),
    basic_auth=(os.getenv('JIRA_EMAIL'), os.getenv('JIRA_API_TOKEN'))
)

project_key = os.getenv('JIRA_PROJECT_KEY')

print(f"🔍 Finding Epic Link field for project: {project_key}\n")
print("=" * 80)

# Method 1: Check Task/Story fields
try:
    meta = jira.createmeta(
        projectKeys=project_key,
        issuetypeNames='Task',
        expand='projects.issuetypes.fields'
    )
    
    if 'projects' in meta and len(meta['projects']) > 0:
        project_meta = meta['projects'][0]
        
        if 'issuetypes' in project_meta and len(project_meta['issuetypes']) > 0:
            issue_type_meta = project_meta['issuetypes'][0]
            fields = issue_type_meta.get('fields', {})
            
            print(f"📋 Fields for Task issue type:\n")
            
            # Look for Epic-related fields
            epic_fields = []
            for field_key, field_info in fields.items():
                field_name = field_info.get('name', '').lower()
                
                if 'epic' in field_name or 'parent' in field_name:
                    epic_fields.append({
                        'key': field_key,
                        'name': field_info.get('name'),
                        'required': field_info.get('required', False),
                        'type': field_info.get('schema', {}).get('type', 'unknown')
                    })
            
            if epic_fields:
                print("✅ Found Epic-related fields:\n")
                for field in epic_fields:
                    print(f"Field Name: {field['name']}")
                    print(f"  Key: {field['key']}")
                    print(f"  Required: {field['required']}")
                    print(f"  Type: {field['type']}")
                    print()
            else:
                print("⚠️ No Epic Link field found in Task metadata")
    
except Exception as e:
    print(f"❌ Error with method 1: {e}")

print("\n" + "=" * 80)

# Method 2: Get all custom fields
print("\n🔍 Searching all custom fields:\n")

try:
    all_fields = jira.fields()
    
    epic_related = []
    for field in all_fields:
        if 'epic' in field['name'].lower() or 'parent' in field['name'].lower():
            epic_related.append(field)
    
    if epic_related:
        print("✅ Found Epic-related custom fields:\n")
        for field in epic_related:
            print(f"Field: {field['name']}")
            print(f"  ID: {field['id']}")
            print(f"  Custom: {field.get('custom', False)}")
            print(f"  Type: {field.get('schema', {}).get('type', 'unknown')}")
            print()
    else:
        print("⚠️ No Epic-related fields found")
        
except Exception as e:
    print(f"❌ Error with method 2: {e}")

print("=" * 80)