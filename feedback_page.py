"""
Feedback and Rating System for NextStep AI
Allows users to rate modules and provide feedback for continuous improvement
"""
import streamlit as st
import db
from recommender import load_content

st.set_page_config(page_title="Feedback - NextStep AI", layout="wide")
st.title("📝 Rate Your Learning Experience")

st.markdown("""
Help us improve! Rate the modules you've completed and provide feedback.
Your ratings help us make better recommendations for future learners.
""")

# Student ID input
col1, col2 = st.columns([1, 3])
with col1:
    student_id = st.number_input("Your Student ID", min_value=1, value=1, help="Enter your student ID from your profile")

# Load all modules
modules = load_content()
module_names = [m['name'] for m in modules]

st.markdown("---")
st.subheader("Rate a Module")

with st.form("rating_form"):
    col1, col2 = st.columns(2)
    
    with col1:
        selected_module = st.selectbox("Select Module", module_names)
        rating = st.slider("Rating (1-5 stars)", 1, 5, 3)
        completed = st.checkbox("I completed this module", value=True)
    
    with col2:
        feedback = st.text_area(
            "Your Feedback (optional)",
            placeholder="What did you like? What could be improved?",
            height=120
        )
    
    submitted = st.form_submit_button("Submit Rating", use_container_width=True)
    
    if submitted:
        try:
            db.add_module_rating(
                student_id=student_id,
                module_name=selected_module,
                rating=rating,
                completed=completed,
                feedback=feedback
            )
            st.success(f"✅ Thank you for rating '{selected_module}'!")
        except Exception as e:
            st.error(f"Error submitting rating: {e}")

st.markdown("---")

# Display student's progress
st.subheader(f"Your Learning Progress")
try:
    progress = db.get_student_progress(student_id)
    
    if progress:
        st.markdown(f"**Total Modules Tracked:** {len(progress)}")
        
        # Create progress metrics
        completed_count = sum(1 for p in progress if p['status'] == 'completed')
        in_progress_count = sum(1 for p in progress if p['status'] == 'in-progress')
        total_hours = sum(p['hours_spent'] for p in progress)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("✅ Completed", completed_count)
        with col2:
            st.metric("🔄 In Progress", in_progress_count)
        with col3:
            st.metric("⏱️ Total Hours", total_hours)
        
        st.markdown("#### Module Details")
        for p in progress:
            status_emoji = {"completed": "✅", "in-progress": "🔄", "not-started": "⏸️"}
            with st.expander(f"{status_emoji.get(p['status'], '📝')} {p['module_name']} - {p['status'].title()}"):
                st.write(f"**Hours Spent:** {p['hours_spent']}")
                if p['started_at']:
                    st.write(f"**Started:** {p['started_at']}")
                if p['completed_at']:
                    st.write(f"**Completed:** {p['completed_at']}")
    else:
        st.info("No progress tracked yet. Start learning and update your progress!")
        
        # Quick progress update form
        st.markdown("#### Update Your Progress")
        with st.form("progress_form"):
            col1, col2, col3 = st.columns(3)
            with col1:
                progress_module = st.selectbox("Module", module_names, key="progress_module")
            with col2:
                status = st.selectbox("Status", ["not-started", "in-progress", "completed"])
            with col3:
                hours = st.number_input("Hours Spent", min_value=0, max_value=100, value=0)
            
            if st.form_submit_button("Update Progress"):
                db.update_progress(student_id, progress_module, status, hours)
                st.success("Progress updated!")
                st.rerun()
                
except Exception as e:
    st.error(f"Error loading progress: {e}")

st.markdown("---")

# Display all ratings statistics (admin view)
if st.checkbox("📊 Show All Ratings (Admin View)"):
    st.subheader("Community Ratings")
    try:
        all_ratings = db.get_all_ratings()
        
        if all_ratings:
            st.markdown(f"**Total Ratings:** {len(all_ratings)}")
            
            # Calculate average ratings per module
            import pandas as pd
            ratings_df = pd.DataFrame(all_ratings)
            
            avg_ratings = ratings_df.groupby('module_name')['rating'].agg(['mean', 'count']).reset_index()
            avg_ratings.columns = ['Module', 'Average Rating', 'Total Ratings']
            avg_ratings = avg_ratings.sort_values('Average Rating', ascending=False)
            
            st.dataframe(avg_ratings, use_container_width=True, hide_index=True)
            
            # Show recent feedback
            st.markdown("#### Recent Feedback")
            recent_feedback = [r for r in all_ratings if r['feedback']][-5:]
            for r in reversed(recent_feedback):
                st.info(f"**{r['module_name']}** (⭐{r['rating']}/5): {r['feedback']}")
        else:
            st.info("No ratings yet. Be the first to rate!")
    except Exception as e:
        st.error(f"Error loading ratings: {e}")

st.markdown("---")
st.markdown("_Your feedback helps improve recommendations for everyone!_")
