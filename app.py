import streamlit as st
from recommender import load_content, recommend_path, recommend_path_ml
from ml_model import get_trained_model
import db
import json

st.set_page_config(page_title="NextStep AI - Study Path Recommender")
st.title("🎓NextStep AI: Personalized Study Path Recommender")

# Initialize ML model
@st.cache_resource
def initialize_ml_model():
    """Load and cache the ML model"""
    modules = load_content()
    try:
        model = get_trained_model(modules)
        return model, modules
    except Exception as e:
        st.error(f"Error loading ML model: {e}")
        return None, modules

ml_model, all_modules = initialize_ml_model()

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Settings")
    use_ml = st.toggle("Use ML Recommendations", value=True, help="Toggle between ML-powered and rule-based recommendations")
    st.markdown(f"**Model Status:** {'✅ ML Active' if (use_ml and ml_model) else '📋 Rule-Based'}")
    st.markdown("---")
    st.markdown("### About")
    st.markdown("This system uses **machine learning** to match your profile with the best learning modules.")
    st.markdown("**Features:**")
    st.markdown("- Content-based filtering")
    st.markdown("- Smart prerequisite handling")
    st.markdown("- Time-aware recommendations")

# Main input form
st.markdown("### Tell us about yourself")
with st.form("student_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        name = st.text_input("Your Name", placeholder="Enter your full name")
        class_year = st.selectbox(
            "Class/Year", 
            ["High School", "College - 1st Year", "College - 2nd Year", 
             "College - 3rd Year", "College - 4th Year", "Other"]
        )
        interests = st.text_input(
            "Interests (comma-separated)", 
            placeholder="Enter your interests here",
            help="e.g. python, java, c++, web, software development, statistics, machine learning"
        )
    
    with col2:
        goals = st.text_area(
            "Your Learning Goals",
            placeholder="Describe what you want to achieve with your learning path",
            height=100
        )
        time_availability = st.number_input(
            "Available Study Hours (total)", 
            min_value=1, 
            max_value=200, 
            value=20,
            help="Total hours you can dedicate to learning"
        )
    
    submitted = st.form_submit_button("🚀 Generate My Study Path", use_container_width=True)

if submitted and name and interests:
    student_profile = {
        'name': name,
        'class_year': class_year,
        'interests': interests,
        'goals': goals,
        'time_availability': time_availability
    }
    
    try:
        # Save student profile to DB
        student_id = db.insert_student(student_profile)
        
        # Generate study path using ML or rule-based
        with st.spinner('🧠 Analyzing your profile and generating personalized recommendations...'):
            try:
                if use_ml and ml_model:
                    roadmap = recommend_path_ml(student_profile, all_modules, ml_model, use_ml=True)
                    recommendation_type = 'ml-based'
                else:
                    roadmap = recommend_path(student_profile, all_modules)
                    recommendation_type = 'rule-based'
            except Exception as rec_error:
                st.error(f"Error generating recommendations: {rec_error}")
                st.warning("Falling back to rule-based recommendations...")
                roadmap = recommend_path(student_profile, all_modules)
                recommendation_type = 'rule-based'
        
        if roadmap and len(roadmap) > 0:
            st.success(f"✨ Your personalized study roadmap is ready! ({len(roadmap)} modules)")
            
            # Display total time
            total_time = sum(step['estimated_hours'] for step in roadmap)
            st.info(f"📊 **Total Study Time:** {total_time} hours out of {time_availability} available")
            
            # Display roadmap
            st.markdown("---")
            for i, step in enumerate(roadmap, 1):
                with st.expander(f"**Step {i}: {step['name']}** - {step['difficulty']}", expanded=(i <= 2)):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"**🎯 Skills:** {', '.join(step['skill_tags'])}")
                        st.markdown(f"**📚 Difficulty:** {step['difficulty']}")
                        st.markdown(f"**📋 Prerequisites:** {', '.join(step['prerequisites']) if step['prerequisites'] else 'None'}")
                        st.markdown(f"**⏱️ Estimated Hours:** {step['estimated_hours']}")
                        st.markdown(f"**🔗 [Start Learning]({step['resource_link']})**")
                    
                    with col2:
                        if 'ml_score' in step and 'confidence' in step:
                            confidence = step['confidence']
                            color = {"High": "🟢", "Medium": "🟡", "Low": "🟠"}
                            st.metric("ML Confidence", f"{color.get(confidence, '⚪')} {confidence}")
                            st.caption(f"Score: {step['ml_score']:.3f}")
            
            st.markdown("---")
            
            # Save recommendation
            col1, col2, col3 = st.columns([1, 1, 2])
            with col1:
                if st.button("💾 Save Recommendation", use_container_width=True):
                    db.save_recommendation(
                        student_id, 
                        json.dumps([step['name'] for step in roadmap]),
                        recommendation_type
                    )
                    st.success("✅ Saved to your profile!")
            
            with col2:
                if st.button("📥 Download Roadmap", use_container_width=True):
                    roadmap_text = f"NextStep AI Study Roadmap for {name}\n\n"
                    for i, step in enumerate(roadmap, 1):
                        roadmap_text += f"{i}. {step['name']} ({step['difficulty']})\n"
                        roadmap_text += f"   Skills: {', '.join(step['skill_tags'])}\n"
                        roadmap_text += f"   Hours: {step['estimated_hours']}\n"
                        roadmap_text += f"   Link: {step['resource_link']}\n\n"
                    st.download_button(
                        "Download as TXT",
                        roadmap_text,
                        file_name=f"roadmap_{name.replace(' ', '_')}.txt",
                        use_container_width=True
                    )
        else:
            # Check if modules matched but time was insufficient
            if use_ml and ml_model:
                all_matches = ml_model.recommend(student_profile, top_k=len(all_modules), min_similarity=0.05)
            else:
                interests_lower = [i.strip().lower() for i in interests.split(',')]
                def matches_interest(module):
                    module_tags = [tag.strip().lower() for tag in module['skill_tags']]
                    for interest in interests_lower:
                        for tag in module_tags:
                            if interest in tag or tag in interest:
                                return True
                    return False
                all_matches = [m for m in all_modules if matches_interest(m)]
            
            if all_matches:
                min_hours = min([m.get('estimated_hours', m['estimated_hours']) for m in all_matches])
                st.warning(f"⚠️ Found {len(all_matches)} matching modules, but none fit in your available time ({time_availability} hours).")
                st.info(f"💡 **Tip:** The shortest matching module needs {min_hours} hours. Try increasing your study time to at least {min_hours} hours!")
                
                # Show top 3 matching modules anyway
                st.markdown("### 🎯 Modules that match your interests:")
                for i, module in enumerate(all_matches[:3], 1):
                    st.markdown(f"**{i}. {module['name']}** ({module['difficulty']}) - {module.get('estimated_hours', module['estimated_hours'])} hours")
                    if isinstance(module['skill_tags'], list):
                        st.markdown(f"   Skills: {', '.join(module['skill_tags'])}")
                    else:
                        st.markdown(f"   Skills: {module['skill_tags']}")
            else:
                st.warning("⚠️ No modules found matching your interests.")
                st.info(f"**Debug Info:** Searched for interests: {interests}")
                st.markdown("### 💡 Try these interest keywords:")
                st.markdown("- **Programming:** python, java, c++, programming")
                st.markdown("- **Web:** web, html, css, javascript, frontend, backend")
                st.markdown("- **Data Science:** statistics, math, ml, machine learning, data")
                st.markdown("- **Soft Skills:** communication, management, productivity")
    
    except Exception as e:
        st.error(f"❌ An error occurred: {e}")
        st.exception(e)

elif submitted:
    st.error("⚠️ Please fill in your name and interests to generate recommendations.")

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("📚 Available Modules", len(all_modules))
with col2:
    st.metric("🤖 ML Status", "Active" if (use_ml and ml_model) else "Inactive")
with col3:
    st.metric("💾 Database", "Connected")

st.markdown("_Built with Python, Streamlit, Scikit-learn, and SQLite_")
