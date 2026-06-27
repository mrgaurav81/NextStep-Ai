"""
Test script - Exact user scenario
"""
from recommender import load_content, recommend_path

# Load modules
modules = load_content()
print(f"Loaded {len(modules)} modules\n")

# EXACT user input from screenshot
test_student = {
    'interests': 'python, web development',
    'time_availability': 4
}

print("="*60)
print("Testing with: 'python, web development' and 4 hours")
print("="*60)

# Test matching
interests_lower = [i.strip().lower() for i in test_student['interests'].split(',')]
print(f"Interests parsed: {interests_lower}\n")

def matches_interest(module):
    module_tags = [tag.strip().lower() for tag in module['skill_tags']]
    for interest in interests_lower:
        for tag in module_tags:
            if interest in tag or tag in interest:
                return True
    return False

# Find ALL matching modules
all_matches = [m for m in modules if matches_interest(m)]
print(f"Modules matching interests: {len(all_matches)}")
for m in all_matches:
    print(f"  - {m['name']}: {m['skill_tags']} ({m['estimated_hours']}h)")

# Now try with time constraint
print(f"\n{'='*60}")
print("Applying time constraint of 4 hours:")
print("="*60)
roadmap = recommend_path(test_student, modules)
print(f"Modules that fit: {len(roadmap)}")
for m in roadmap:
    print(f"  - {m['name']} ({m['estimated_hours']}h)")

# Try with 40 hours
print(f"\n{'='*60}")
print("Now testing with 40 hours:")
print("="*60)
test_student['time_availability'] = 40
roadmap2 = recommend_path(test_student, modules)
print(f"Modules that fit: {len(roadmap2)}")
for m in roadmap2:
    print(f"  - {m['name']} ({m['estimated_hours']}h)")
