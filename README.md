
NextStep AI - ML-Powered Study Path Recommender

Overview

NextStep AI is an intelligent learning path recommendation system that helps students and learners create personalized study roadmaps. Using machine learning algorithms, the system analyzes your interests, goals, and available time to recommend the most relevant courses in the optimal learning sequence.

Problem Statement

Students and self-learners often struggle with:
- Information Overload: Too many online courses and resources to choose from
- Learning Path Confusion: Not knowing which courses to take or in what order
- Prerequisite Knowledge: Missing foundational skills needed for advanced topics
- Time Management: Difficulty fitting learning into available schedules
- Personalization: Generic recommendations that don't match individual interests and goals

NextStep AI solves these problems by providing intelligent, personalized study roadmaps that respect prerequisites, match your interests, and fit your available time.

Features

Core Functionality
- ML-Powered Recommendations: Uses TF-IDF vectorization and cosine similarity for intelligent course matching
- Smart Prerequisite Handling: Automatically includes required foundational courses
- Time-Aware Planning: Fits recommendations within your available study hours
- Confidence Scoring: Shows how well each course matches your profile
- Interactive Web Interface: Easy-to-use Streamlit-based application
- Progress Tracking: Monitor your learning journey
- Course Ratings: Rate courses and provide feedback
- Download Roadmaps: Export your personalized study plan

Technical Features
- Hybrid recommendation system (ML + rule-based logic)
- Content-based filtering using TF-IDF
- Model persistence and caching
- SQLite database for data storage
- Real-time recommendation generation

Technology Stack

- Python 3.x - Core programming language
- Streamlit - Web application framework
- Scikit-learn - Machine learning algorithms
- Pandas - Data manipulation and analysis
- NumPy - Numerical computing
- SQLite - Lightweight database
- Joblib - Model serialization

Installation

Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

Setup Steps

1. Clone or navigate to the project directory:
```powershell
cd "C:\Users\sonig\.vscode\NextStep Ai"
```

2. Install required dependencies:
```powershell
python -m pip install streamlit scikit-learn pandas numpy joblib
```

Or use the requirements file:
```powershell
python -m pip install -r requirements.txt
```

3. Verify installation:
```powershell
python -c "import sklearn; print('ML libraries installed successfully!')"
```

Usage

Running the Main App
```powershell
python -m streamlit run app.py
```

The application will open in your browser at http://localhost:8502

Running the Feedback System
```powershell
python -m streamlit run feedback_page.py
```

Testing the ML Model
```powershell
python ml_model.py
```

How to Use

1. Enter Your Profile:
   - Fill in your name
   - Select your education level
   - Enter interests (comma-separated, e.g., "python, web development, data science")
   - Describe your learning goals
   - Set available study hours

2. Generate Recommendations:
   - Click "Generate My Study Path"
   - View personalized course recommendations
   - Check ML confidence scores for each course

3. Review Your Roadmap:
   - See courses organized in learning order
   - View prerequisites and estimated hours
   - Access direct links to learning resources

4. Save or Download:
   - Save recommendations to your profile
   - Download roadmap as text file

How It Works

Machine Learning Pipeline

1. Data Preparation:
   - Loads 50+ courses from CSV database
   - Extracts features: skill tags, difficulty, course names
   - Creates TF-IDF vectors for each course

2. Profile Vectorization:
   - Combines user interests and goals into text
   - Transforms into feature vector using same TF-IDF model

3. Similarity Calculation:
   - Computes cosine similarity between user profile and all courses
   - Ranks courses by relevance score (0 to 1)
   - Assigns confidence levels: High (>0.5), Medium (0.3-0.5), Low (<0.3)

4. Roadmap Generation:
   - Applies prerequisite logic to ensure proper learning sequence
   - Filters courses based on available time
   - Returns ordered learning path with confidence scores

Database Schema

students
- Student profiles (name, education level, interests, goals, time availability)

recommendations
- Saved study roadmaps with timestamps

module_ratings
- User ratings and feedback for courses

student_progress
- Learning progress tracking (status, hours spent, completion dates)

Project Structure

```
NextStep Ai/
├── app.py                    # Main Streamlit application
├── feedback_page.py          # Course rating and progress tracking
├── ml_model.py              # Machine learning recommendation engine
├── recommender.py           # Hybrid recommendation logic
├── db.py                    # Database operations
├── requirements.txt         # Python dependencies
├── README.md               # Project documentation
├── data/
│   └── content.csv         # Course catalog (50+ courses)
├── models/                 # ML model files (auto-generated)
│   ├── vectorizer.pkl
│   ├── module_vectors.pkl
│   └── modules_df.pkl
└── nextstep_ai.db         # SQLite database (auto-generated)
```

Available Courses

The system includes 50+ courses across multiple domains:

- Programming: Python, JavaScript, Java, C++, TypeScript
- Web Development: HTML/CSS, React, Backend, API Design, GraphQL
- Data Science: Statistics, Data Analysis, Machine Learning, Deep Learning
- AI/ML: Natural Language Processing, Computer Vision
- DevOps: Docker, Kubernetes, Cloud Computing (AWS)
- Databases: SQL, Redis, Database Design
- Security: Cybersecurity, Ethical Hacking
- Soft Skills: Communication, Leadership, Project Management, Time Management
- Business: Financial Literacy, Business Analytics, Negotiation
- Design: UI/UX Design, Data Visualization

Configuration

ML Model Settings

Edit ml_model.py to adjust:
```python
max_features=100          # TF-IDF feature limit
min_similarity=0.1        # Minimum score threshold
top_k=10                  # Max recommendations
```

Adding New Courses

Edit data/content.csv with format:
```csv
id,name,skill_tags,difficulty,prerequisites,estimated_hours,resource_link
```

The model will automatically retrain on next launch.

Example Use Cases

Data Science Career Path
Input: "python, statistics, machine learning, data"
Output: Python Basics → Statistics Fundamentals → Machine Learning Intro → Data Analysis with Pandas → Deep Learning

Web Developer Path
Input: "web, javascript, frontend, backend"
Output: Web Development Basics → JavaScript Basics → Frontend Frameworks → Backend Development → API Design

DevOps Engineer Path
Input: "docker, kubernetes, cloud, devops"
Output: Backend Development → Docker and Containers → Cloud Computing AWS → Kubernetes

Performance

- Model Training: ~2 seconds for 50 courses
- Recommendation Generation: <1 second
- Model Caching: Instant load after first run
- Database Queries: <100ms

Future Enhancements

- Collaborative filtering based on user success patterns
- Deep learning models for advanced recommendations
- Skill gap analysis and career path suggestions
- Integration with online learning platforms
- Mobile application
- Multi-language support

Contributing

To contribute to the project:
1. Add new courses to data/content.csv
2. Improve ML algorithms in ml_model.py
3. Enhance UI/UX in app.py
4. Add new features or bug fixes

License

This is an educational project available for free use and modification.

Support

For issues or questions:
- Check existing course tags in data/content.csv
- Ensure adequate study hours (minimum 5 hours recommended)
- Try broader interest keywords for better matches

Acknowledgments

Built with modern Python libraries and best practices for machine learning recommendation systems.

---

Start your personalized learning journey today! 🚀
