import csv
from typing import List, Dict, Any

# Load content modules from CSV
def load_content(csv_path: str = 'data/content.csv') -> List[Dict[str, Any]]:
    modules = []
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            row['skill_tags'] = [tag.strip() for tag in row['skill_tags'].split(',')]
            row['prerequisites'] = [p.strip() for p in row['prerequisites'].split(';') if p.strip()]
            row['estimated_hours'] = int(row['estimated_hours'])
            modules.append(row)
    return modules

# Rule-based recommendation engine (LEGACY - kept for fallback)
def recommend_path(student: Dict[str, Any], modules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    interests = [i.strip().lower() for i in student['interests'].split(',')]
    time_limit = int(student['time_availability'])
    
    # Filter modules by interests (flexible case-insensitive matching)
    def matches_interest(module):
        module_tags = [tag.strip().lower() for tag in module['skill_tags']]
        for interest in interests:
            for tag in module_tags:
                # Check if interest word is in tag or tag is in interest
                if interest in tag or tag in interest:
                    return True
        return False
    
    filtered = [m for m in modules if matches_interest(m)]
    
    # Sort by difficulty (Beginner < Intermediate < Advanced)
    diff_order = {'Beginner': 0, 'Intermediate': 1, 'Advanced': 2}
    filtered.sort(key=lambda m: diff_order.get(m['difficulty'], 99))
    # Simple prerequisite handling: add prereqs if missing
    roadmap = []
    added = set()
    def add_with_prereqs(module):
        for prereq in module['prerequisites']:
            if prereq and prereq not in added:
                prereq_mod = next((m for m in modules if m['name'] == prereq), None)
                if prereq_mod:
                    add_with_prereqs(prereq_mod)
        if module['name'] not in added:
            roadmap.append(module)
            added.add(module['name'])
    total_hours = 0
    for mod in filtered:
        if mod['name'] not in added:
            add_with_prereqs(mod)
    # Limit by time availability
    final_roadmap = []
    for mod in roadmap:
        if total_hours + mod['estimated_hours'] <= time_limit:
            final_roadmap.append(mod)
            total_hours += mod['estimated_hours']
        else:
            break
    return final_roadmap

# NEW: ML-powered hybrid recommendation system
def recommend_path_ml(
    student: Dict[str, Any], 
    modules: List[Dict[str, Any]],
    ml_model=None,
    use_ml: bool = True
) -> List[Dict[str, Any]]:
    """
    Hybrid recommendation combining ML content-based filtering with rule-based logic
    
    Steps:
    1. Use ML to score and rank modules by relevance
    2. Apply prerequisite logic to ensure proper learning sequence
    3. Apply time constraints
    4. Return ordered roadmap with ML confidence scores
    """
    time_limit = int(student['time_availability'])
    
    # Step 1: Get ML-based recommendations if available
    if use_ml and ml_model and ml_model.is_trained:
        ml_recommendations = ml_model.recommend(student, top_k=len(modules), min_similarity=0.05)
        # Create a lookup for ML scores
        ml_scores = {rec['name']: rec['ml_score'] for rec in ml_recommendations}
        # Sort modules by ML score
        scored_modules = sorted(
            modules,
            key=lambda m: ml_scores.get(m['name'], 0),
            reverse=True
        )
    else:
        # Fallback to rule-based filtering
        interests = [i.strip().lower() for i in student['interests'].split(',')]
        scored_modules = [m for m in modules if any(tag in interests for tag in m['skill_tags'])]
        ml_scores = {}
    
    # Step 2: Apply difficulty progression
    diff_order = {'Beginner': 0, 'Intermediate': 1, 'Advanced': 2}
    
    # Step 3: Handle prerequisites and build roadmap
    roadmap = []
    added = set()
    
    def add_with_prereqs(module, depth=0):
        """Recursively add prerequisites before the module"""
        if depth > 10:  # Prevent infinite recursion
            return
        
        for prereq in module['prerequisites']:
            if prereq and prereq not in added:
                prereq_mod = next((m for m in modules if m['name'] == prereq), None)
                if prereq_mod:
                    add_with_prereqs(prereq_mod, depth + 1)
        
        if module['name'] not in added:
            # Add ML score if available
            if ml_scores and module['name'] in ml_scores:
                module['ml_score'] = ml_scores[module['name']]
                module['confidence'] = _score_to_confidence(ml_scores[module['name']])
            roadmap.append(module)
            added.add(module['name'])
    
    # Add modules respecting prerequisites
    for mod in scored_modules:
        if mod['name'] not in added:
            add_with_prereqs(mod)
    
    # Step 4: Apply time constraints
    final_roadmap = []
    total_hours = 0
    
    for mod in roadmap:
        if total_hours + mod['estimated_hours'] <= time_limit:
            final_roadmap.append(mod)
            total_hours += mod['estimated_hours']
        else:
            break
    
    return final_roadmap

def _score_to_confidence(score: float) -> str:
    """Convert ML similarity score to confidence level"""
    if score >= 0.5:
        return "High"
    elif score >= 0.3:
        return "Medium"
    else:
        return "Low"

# Example usage (for testing only)
if __name__ == '__main__':
    modules = load_content()
    student = {
        'interests': 'python, web',
        'time_availability': 40
    }
    path = recommend_path(student, modules)
    for step in path:
        print(f"{step['name']} ({step['difficulty']}) - {step['estimated_hours']}h")
