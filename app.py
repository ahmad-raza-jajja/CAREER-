from flask import Flask, request, jsonify, render_template_string, send_file
from flask_cors import CORS
import json
import random
import os
from datetime import datetime
import uuid
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import base64

app = Flask(__name__)
CORS(app)

# Mock databases
users_db = {}
interviews_db = {}
resumes_db = {}
roadmaps_db = {}

# AI Knowledge Base
INTERVIEW_QUESTIONS = {
    'behavioral': {
        'software-engineer': {
            'entry': [
                "Tell me about yourself and why you're interested in software engineering.",
                "Describe a challenging project you worked on during your studies.",
                "How do you handle debugging when you're stuck on a problem?",
                "Tell me about a time you had to learn a new technology quickly.",
                "How do you prioritize tasks when working on multiple assignments?",
                "What programming languages are you most comfortable with and why?",
                "Describe your experience with version control systems like Git.",
                "How do you stay updated with new technologies and programming trends?"
            ],
            'mid': [
                "Describe a time when you had to work with a difficult team member.",
                "Tell me about a project where you had to make technical decisions.",
                "How do you handle code reviews and feedback?",
                "Describe a situation where you had to mentor a junior developer.",
                "Tell me about a time you improved an existing system.",
                "How do you approach debugging complex issues in production?",
                "Describe your experience with agile development methodologies.",
                "Tell me about a time you had to learn a completely new technology stack."
            ],
            'senior': [
                "How do you approach system design for scalable applications?",
                "Describe your experience leading a development team.",
                "Tell me about a time you had to make architectural decisions.",
                "How do you handle technical debt in large codebases?",
                "Describe your approach to cross-functional collaboration.",
                "How do you ensure code quality across a large development team?",
                "Tell me about a time you had to migrate a legacy system.",
                "How do you balance technical excellence with business requirements?"
            ]
        },
        'data-scientist': {
            'entry': [
                "What attracted you to data science?",
                "Describe a data analysis project you've worked on.",
                "How do you handle missing data in datasets?",
                "Tell me about your experience with statistical modeling.",
                "How do you communicate complex findings to non-technical stakeholders?",
                "What's your experience with Python libraries like Pandas and NumPy?",
                "Describe a time when you had to clean messy data.",
                "How do you validate the accuracy of your models?"
            ],
            'mid': [
                "Describe a machine learning project from start to finish.",
                "How do you evaluate model performance?",
                "Tell me about a time you had to work with messy, real-world data.",
                "How do you handle bias in machine learning models?",
                "Describe your experience with A/B testing.",
                "How do you choose between different machine learning algorithms?",
                "Tell me about a time when your initial hypothesis was wrong.",
                "How do you handle feature engineering for complex datasets?"
            ],
            'senior': [
                "How do you design data science solutions for business problems?",
                "Describe your experience building ML systems in production.",
                "How do you manage a data science team?",
                "Tell me about implementing MLOps in your organization.",
                "How do you ensure data governance and compliance?",
                "Describe your approach to building scalable data pipelines.",
                "How do you communicate ROI of data science projects to executives?",
                "Tell me about a time you had to make a strategic data science decision."
            ]
        },
        'product-manager': {
            'entry': [
                "Why do you want to be a product manager?",
                "How would you prioritize features for a product?",
                "Describe a product you love and why.",
                "How do you gather and analyze user feedback?",
                "Tell me about a time you had to make a difficult decision.",
                "How do you work with engineering and design teams?",
                "What metrics would you use to measure product success?",
                "Describe your experience with user research."
            ],
            'mid': [
                "How do you develop and communicate product strategy?",
                "Tell me about a product launch you managed.",
                "How do you handle conflicting stakeholder requirements?",
                "Describe your experience with data-driven product decisions.",
                "How do you prioritize technical debt vs new features?",
                "Tell me about a time a product didn't meet expectations.",
                "How do you work with cross-functional teams?",
                "Describe your approach to competitive analysis."
            ],
            'senior': [
                "How do you build and execute long-term product vision?",
                "Describe your experience managing a product portfolio.",
                "How do you influence without authority across the organization?",
                "Tell me about scaling a product to new markets.",
                "How do you balance user needs with business objectives?",
                "Describe your experience with product-led growth strategies.",
                "How do you mentor junior product managers?",
                "Tell me about a strategic pivot you recommended."
            ]
        }
    },
    'technical': {
        'software-engineer': [
            "Explain the difference between SQL and NoSQL databases.",
            "What are the principles of REST API design?",
            "How does garbage collection work in your preferred language?",
            "Explain the concept of Big O notation.",
            "What's the difference between synchronous and asynchronous programming?",
            "How would you optimize a slow database query?",
            "Explain the MVC architecture pattern.",
            "What are microservices and their benefits?"
        ],
        'data-scientist': [
            "Explain the bias-variance tradeoff.",
            "What's the difference between supervised and unsupervised learning?",
            "How do you handle overfitting in machine learning models?",
            "Explain cross-validation and its importance.",
            "What are the assumptions of linear regression?",
            "How do you choose the right evaluation metric for a model?",
            "Explain the difference between Type I and Type II errors.",
            "What is feature scaling and when is it needed?"
        ]
    }
}

SKILLS_DATABASE = {
    'technology': {
        'software engineer': {
            'technical': ['JavaScript', 'Python', 'Java', 'React', 'Node.js', 'SQL', 'Git', 'AWS', 'Docker', 'Kubernetes'],
            'soft': ['Problem Solving', 'Team Collaboration', 'Communication', 'Agile Methodology', 'Code Review']
        },
        'data scientist': {
            'technical': ['Python', 'R', 'SQL', 'Machine Learning', 'Statistics', 'Pandas', 'NumPy', 'Scikit-learn', 'TensorFlow', 'Tableau'],
            'soft': ['Analytical Thinking', 'Business Understanding', 'Communication', 'Project Management', 'Research Skills']
        },
        'product manager': {
            'technical': ['Product Strategy', 'Analytics', 'User Research', 'Agile', 'SQL', 'Wireframing', 'A/B Testing', 'Roadmap Planning'],
            'soft': ['Leadership', 'Strategic Thinking', 'Communication', 'Stakeholder Management', 'Decision Making']
        },
        'frontend developer': {
            'technical': ['HTML', 'CSS', 'JavaScript', 'React', 'Vue.js', 'TypeScript', 'Webpack', 'SASS', 'Responsive Design'],
            'soft': ['Attention to Detail', 'User Experience', 'Creative Problem Solving', 'Team Collaboration']
        },
        'backend developer': {
            'technical': ['Python', 'Java', 'Node.js', 'APIs', 'Databases', 'Docker', 'AWS', 'Microservices', 'Testing'],
            'soft': ['System Thinking', 'Problem Solving', 'Documentation', 'Performance Optimization']
        }
    },
    'marketing': {
        'digital marketer': {
            'technical': ['Google Analytics', 'SEO', 'SEM', 'Social Media Marketing', 'Email Marketing', 'Content Marketing', 'PPC'],
            'soft': ['Creativity', 'Analytical Thinking', 'Communication', 'Brand Management', 'Customer Understanding']
        },
        'content marketer': {
            'technical': ['Content Strategy', 'SEO Writing', 'Social Media', 'Analytics', 'Email Marketing', 'Copywriting'],
            'soft': ['Storytelling', 'Creativity', 'Research Skills', 'Brand Voice', 'Audience Understanding']
        }
    },
    'finance': {
        'financial analyst': {
            'technical': ['Excel', 'SQL', 'Financial Modeling', 'Valuation', 'Bloomberg', 'Python/R', 'Tableau'],
            'soft': ['Analytical Thinking', 'Attention to Detail', 'Communication', 'Business Acumen', 'Risk Assessment']
        },
        'investment banker': {
            'technical': ['Financial Modeling', 'Valuation', 'M&A Analysis', 'Excel', 'PowerPoint', 'Bloomberg', 'Capital Markets'],
            'soft': ['Client Relations', 'Pressure Management', 'Attention to Detail', 'Communication', 'Networking']
        }
    }
}

FEEDBACK_TEMPLATES = [
    {
        'score_range': (8, 10),
        'feedback': "Excellent answer! You provided specific examples, showed strong problem-solving skills, and demonstrated clear communication. Your response shows deep understanding and practical experience."
    },
    {
        'score_range': (6, 7),
        'feedback': "Good response! You covered the main points well. To strengthen your answer, consider providing more concrete examples and quantifying the impact of your actions."
    },
    {
        'score_range': (4, 5),
        'feedback': "Decent answer. You touched on relevant points, but could improve by being more specific about your role and the outcomes. Try to use the STAR method (Situation, Task, Action, Result)."
    },
    {
        'score_range': (0, 3),
        'feedback': "Your answer needs more development. Focus on providing specific examples from your experience and clearly explaining the situation, your actions, and the results. Practice structuring your responses."
    }
]

def generate_ai_feedback(answer, question_type='behavioral'):
    """Generate intelligent feedback based on answer quality"""
    
    # Simple scoring based on answer length and keywords
    score = min(10, len(answer.split()) / 10)  # Basic scoring
    
    # Bonus points for specific keywords
    positive_keywords = ['example', 'result', 'achieved', 'improved', 'led', 'managed', 'developed', 'implemented']
    for keyword in positive_keywords:
        if keyword.lower() in answer.lower():
            score += 0.5
    
    # Find appropriate feedback template
    feedback_template = FEEDBACK_TEMPLATES[-1]  # Default to lowest score
    for template in FEEDBACK_TEMPLATES:
        if template['score_range'][0] <= score <= template['score_range'][1]:
            feedback_template = template
            break
    
    return {
        'feedback': feedback_template['feedback'],
        'score': min(10, score),
        'suggestions': [
            "Use specific examples from your experience",
            "Quantify your achievements with numbers",
            "Explain the impact of your actions",
            "Structure your answer using the STAR method"
        ][:2]  # Return first 2 suggestions
    }

@app.route('/')
def index():
    """Serve the main application"""
    # Return the HTML content directly
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Career Copilot</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body>
        <h1>AI Career Copilot Backend is Running!</h1>
        <p>API Endpoints:</p>
        <ul>
            <li>POST /api/interview/start - Start mock interview</li>
            <li>POST /api/interview/answer - Submit interview answer</li>
            <li>POST /api/resume/analyze - Analyze resume</li>
            <li>POST /api/skills/analyze - Analyze skills</li>
            <li>POST /api/roadmap/generate - Generate roadmap</li>
        </ul>
    </body>
    </html>
    """
    return html_content

@app.route('/api/interview/start', methods=['POST'])
def start_interview():
    """Start a new mock interview session"""
    data = request.json
    job_role = data.get('job_role', 'software-engineer')
    experience_level = data.get('experience_level', 'entry')
    interview_type = data.get('type', 'behavioral')
    
    # Generate session ID
    session_id = str(uuid.uuid4())
    
    # Get questions for this combination
    questions = INTERVIEW_QUESTIONS.get(interview_type, {}).get(job_role, {}).get(experience_level, [])
    
    if not questions:
        # Fallback to default questions
        questions = [
            "Tell me about yourself.",
            "Why are you interested in this position?",
            "What are your greatest strengths?",
            "Describe a challenge you overcame.",
            "Where do you see yourself in 5 years?"
        ]
    
    # Shuffle and select 5 questions
    random.shuffle(questions)
    selected_questions = questions[:5]
    
    # Store session data
    interviews_db[session_id] = {
        'questions': selected_questions,
        'current_question': 0,
        'answers': [],
        'scores': [],
        'job_role': job_role,
        'experience_level': experience_level,
        'interview_type': interview_type,
        'started_at': datetime.now().isoformat()
    }
    
    return jsonify({
        'session_id': session_id,
        'first_question': selected_questions[0],
        'total_questions': len(selected_questions),
        'current_question': 1
    })

@app.route('/api/interview/answer', methods=['POST'])
def submit_interview_answer():
    """Submit an answer to the current interview question"""
    data = request.json
    session_id = data.get('session_id')
    answer = data.get('answer', '')
    
    if session_id not in interviews_db:
        return jsonify({'error': 'Invalid session ID'}), 400
    
    session = interviews_db[session_id]
    current_q_index = session['current_question']
    
    # Generate AI feedback
    feedback_data = generate_ai_feedback(answer, session['interview_type'])
    
    # Store answer and feedback
    session['answers'].append(answer)
    session['scores'].append(feedback_data['score'])
    
    # Move to next question
    session['current_question'] += 1
    
    response = {
        'feedback': feedback_data['feedback'],
        'score': feedback_data['score'],
        'suggestions': feedback_data['suggestions']
    }
    
    # Check if there are more questions
    if session['current_question'] < len(session['questions']):
        response['next_question'] = session['questions'][session['current_question']]
        response['question_number'] = session['current_question'] + 1
        response['total_questions'] = len(session['questions'])
        response['interview_complete'] = False
    else:
        # Interview complete
        avg_score = sum(session['scores']) / len(session['scores'])
        response['interview_complete'] = True
        response['overall_score'] = round(avg_score, 1)
        response['total_questions_answered'] = len(session['answers'])
        response['final_feedback'] = generate_final_feedback(avg_score, session)
    
    return jsonify(response)

def generate_final_feedback(avg_score, session):
    """Generate comprehensive final feedback"""
    
    performance_level = "excellent" if avg_score >= 8 else "good" if avg_score >= 6 else "fair" if avg_score >= 4 else "needs improvement"
    
    feedback = f"Interview completed! Your overall performance was {performance_level} with an average score of {avg_score:.1f}/10. "
    
    if avg_score >= 8:
        feedback += "You demonstrated strong communication skills, provided specific examples, and showed excellent problem-solving abilities. You're well-prepared for interviews!"
    elif avg_score >= 6:
        feedback += "You showed good understanding and provided relevant answers. Focus on giving more specific examples and quantifying your achievements to improve further."
    elif avg_score >= 4:
        feedback += "You have the foundation but need more practice. Work on structuring your answers using the STAR method and providing concrete examples from your experience."
    else:
        feedback += "Consider practicing more interview questions and focusing on clear communication. Prepare specific examples from your experience and practice explaining them concisely."
    
    return feedback

@app.route('/api/resume/analyze', methods=['POST'])
def analyze_resume():
    """Analyze uploaded resume and provide feedback"""
    
    # In a real app, you'd process the actual file
    # For demo, we'll generate mock analysis
    
    # Simulate processing time
    import time
    time.sleep(1)
    
    # Generate realistic scores
    overall_score = random.randint(70, 95)
    strengths_count = random.randint(6, 12)
    improvements_count = random.randint(2, 6)
    keywords_count = random.randint(12, 25)
    ats_score = random.randint(75, 95)
    
    # Generate detailed feedback
    strengths = [
        "Strong technical skills section with relevant technologies",
        "Clear and concise work experience descriptions",
        "Good use of action verbs and quantified achievements",
        "Professional formatting and clean layout",
        "Relevant education and certifications listed",
        "Contact information is complete and professional"
    ]
    
    improvements = [
        "Add more industry-specific keywords for ATS optimization",
        "Include a professional summary at the top",
        "Consider adding relevant certifications or courses",
        "Use more metrics to demonstrate impact (e.g., percentages, dollar amounts)",
        "Tailor content more specifically to target job descriptions",
        "Add links to portfolio or professional profiles"
    ]
    
    recommendations = [
        "Customize resume for each job application",
        "Keep resume to 1-2 pages maximum",
        "Use consistent formatting throughout",
        "Include relevant keywords from job descriptions",
        "Proofread for grammar and spelling errors",
        "Save as PDF to preserve formatting"
    ]
    
    # Select random subsets
    selected_strengths = random.sample(strengths, min(strengths_count, len(strengths)))
    selected_improvements = random.sample(improvements, min(improvements_count, len(improvements)))
    selected_recommendations = random.sample(recommendations, 4)
    
    analysis_result = {
        'overall_score': overall_score,
        'strengths_count': len(selected_strengths),
        'improvements_count': len(selected_improvements),
        'keywords_count': keywords_count,
        'ats_score': ats_score,
        'strengths': selected_strengths,
        'improvements': selected_improvements,
        'recommendations': selected_recommendations,
        'detailed_sections': {
            'contact_info': {'score': random.randint(85, 100), 'feedback': 'Complete and professional'},
            'summary': {'score': random.randint(60, 90), 'feedback': 'Could be more compelling'},
            'experience': {'score': random.randint(75, 95), 'feedback': 'Good use of action verbs'},
            'skills': {'score': random.randint(70, 90), 'feedback': 'Relevant technical skills listed'},
            'education': {'score': random.randint(80, 95), 'feedback': 'Appropriate education background'},
            'formatting': {'score': random.randint(80, 100), 'feedback': 'Clean and professional layout'}
        }
    }
    
    return jsonify(analysis_result)

@app.route('/api/skills/analyze', methods=['POST'])
def analyze_skills():
    """Analyze user skills against job requirements"""
    data = request.json
    target_job = data.get('target_job', '').lower()
    current_skills = [skill.strip() for skill in data.get('current_skills', '').split(',')]
    industry = data.get('industry', 'technology')
    
    # Find matching job category
    required_skills = []
    job_match = None
    
    for job_category in SKILLS_DATABASE.get(industry, {}):
        if any(keyword in target_job for keyword in job_category.split()):
            job_match = job_category
            job_skills = SKILLS_DATABASE[industry][job_category]
            required_skills = job_skills.get('technical', []) + job_skills.get('soft', [])
            break
    
    if not required_skills:
        # Default skills if no match found
        required_skills = ['Communication', 'Problem Solving', 'Teamwork', 'Leadership', 'Time Management', 'Analytical Thinking']
    
    # Analyze skills
    current_skills_lower = [skill.lower() for skill in current_skills if skill]
    required_skills_lower = [skill.lower() for skill in required_skills]
    
    matched_skills = []
    missing_skills = []
    
    for req_skill in required_skills:
        if any(req_skill.lower() in curr_skill or curr_skill in req_skill.lower() 
               for curr_skill in current_skills_lower):
            matched_skills.append(req_skill)
        else:
            missing_skills.append(req_skill)
    
    additional_skills = [skill for skill in current_skills 
                        if skill and not any(skill.lower() in req_skill.lower() 
                                           for req_skill in required_skills_lower)]
    
    # Calculate match percentage
    match_percentage = round((len(matched_skills) / len(required_skills)) * 100) if required_skills else 0
    
    # Assign priorities to missing skills
    missing_skills_with_priority = []
    for skill in missing_skills:
        # High priority for core technical skills
        priority = "High Priority" if any(tech in skill.lower() 
                                        for tech in ['python', 'javascript', 'sql', 'react', 'java']) else "Medium Priority"
        missing_skills_with_priority.append({
            'skill': skill,
            'priority': priority,
            'learning_resources': generate_learning_resources(skill)
        })
    
    # Generate skill development recommendations
    recommendations = generate_skill_recommendations(missing_skills, matched_skills, target_job)
    
    result = {
        'match_percentage': match_percentage,
        'matched_skills': matched_skills,
        'missing_skills': missing_skills_with_priority,
        'additional_skills': additional_skills,
        'total_required': len(required_skills),
        'total_matched': len(matched_skills),
        'job_category': job_match,
        'recommendations': recommendations,
        'learning_path': generate_learning_path(missing_skills[:3])  # Top 3 missing skills
    }
    
    return jsonify(result)

def generate_learning_resources(skill):
    """Generate learning resources for a skill"""
    resources = {
        'python': ['Python.org Tutorial', 'Codecademy Python Course', 'Real Python'],
        'javascript': ['MDN Web Docs', 'JavaScript.info', 'FreeCodeCamp'],
        'react': ['React Official Docs', 'React Tutorial', 'Scrimba React Course'],
        'sql': ['W3Schools SQL', 'SQLBolt', 'Mode SQL Tutorial'],
        'machine learning': ['Coursera ML Course', 'Kaggle Learn', 'Fast.ai'],
        'data analysis': ['Pandas Documentation', 'DataCamp', 'Kaggle Courses']
    }
    
    skill_lower = skill.lower()
    for key in resources:
        if key in skill_lower:
            return resources[key]
    
    return ['Online Courses', 'Documentation', 'Practice Projects']

def generate_skill_recommendations(missing_skills, matched_skills, target_job):
    """Generate personalized recommendations"""
    recommendations = []
    
    if len(missing_skills) > 5:
        recommendations.append("Focus on 2-3 core skills first rather than trying to learn everything at once")
    
    if 'python' in [s.lower() for s in missing_skills]:
        recommendations.append("Python is highly valuable for your target role - prioritize learning it")
    
    if len(matched_skills) > len(missing_skills):
        recommendations.append("You have a strong skill foundation - focus on deepening your expertise")
    
    recommendations.extend([
        "Build projects to demonstrate your skills practically",
        "Consider getting relevant certifications",
        "Join professional communities and networking groups",
        "Practice with real-world scenarios and case studies"
    ])
    
    return recommendations

def generate_learning_path(priority_skills):
    """Generate a structured learning path"""
    path = []
    
    for i, skill in enumerate(priority_skills, 1):
        path.append({
            'week': f"Week {i}-{i+1}",
            'skill': skill,
            'activities': [
                f"Complete online course on {skill}",
                f"Build a practice project using {skill}",
                f"Join {skill} community forums",
                f"Read documentation and best practices"
            ]
        })
    
    return path

@app.route('/api/roadmap/generate', methods=['POST'])
def generate_roadmap():
    """Generate personalized career roadmap"""
    data = request.json
    career_goal = data.get('career_goal', '')
    current_level = data.get('current_level', 'beginner')
    time_commitment = int(data.get('time_commitment', 10))
    
    # Generate roadmap based on inputs
    roadmap = {
        '30_day': generate_phase_plan(career_goal, current_level, time_commitment, '30_day'),
        '60_day': generate_phase_plan(career_goal, current_level, time_commitment, '60_day'),
        '90_day': generate_phase_plan(career_goal, current_level, time_commitment, '90_day')
    }
    
    # Generate session ID for tracking
    roadmap_id = str(uuid.uuid4())
    roadmaps_db[roadmap_id] = {
        'roadmap': roadmap,
        'career_goal': career_goal,
        'current_level': current_level,
        'time_commitment': time_commitment,
        'created_at': datetime.now().isoformat(),
        'progress': {
            '30_day': 0,
            '60_day': 0,
            '90_day': 0
        }
    }
    
    return jsonify({
        'roadmap_id': roadmap_id,
        'roadmap': roadmap,
        'estimated_hours': calculate_total_hours(roadmap, time_commitment)
    })

def generate_phase_plan(career_goal, level, time_commitment, phase):
    """Generate specific phase plan"""
    
    phase_plans = {
        '30_day': {
            'beginner': [
                {
                    'title': 'Foundation Building',
                    'duration': 'Week 1-2',
                    'description': 'Establish core fundamentals and learning routine',
                    'activities': [
                        'Set up development environment and tools',
                        'Complete beginner tutorials and courses',
                        'Join relevant online communities and forums',
                        'Create a structured daily learning schedule',
                        'Set up portfolio website or GitHub profile'
                    ],
                    'deliverables': ['Development environment setup', 'Learning schedule', 'Online profiles']
                },
                {
                    'title': 'Skill Development',
                    'duration': 'Week 3-4',
                    'description': 'Focus on core technical skills',
                    'activities': [
                        'Practice coding or relevant skills daily',
                        'Build your first portfolio project',
                        'Read industry documentation and best practices',
                        'Watch educational videos and tutorials',
                        'Complete online courses or certifications'
                    ],
                    'deliverables': ['First portfolio project', 'Course completion certificate', 'Daily practice log']
                }
            ],
            'intermediate': [
                {
                    'title': 'Advanced Skill Building',
                    'duration': 'Week 1-2',
                    'description': 'Deepen existing skills and learn advanced concepts',
                    'activities': [
                        'Take advanced courses in your field',
                        'Contribute to open source projects',
                        'Build complex portfolio projects',
                        'Network with industry professionals',
                        'Attend webinars and virtual conferences'
                    ],
                    'deliverables': ['Advanced project', 'Open source contributions', 'Professional connections']
                },
                {
                    'title': 'Specialization Focus',
                    'duration': 'Week 3-4',
                    'description': 'Develop expertise in specific area',
                    'activities': [
                        'Choose specialization area',
                        'Deep dive into specialized tools/technologies',
                        'Build specialized portfolio projects',
                        'Connect with experts in the field',
                        'Start building thought leadership content'
                    ],
                    'deliverables': ['Specialized portfolio', 'Expert network', 'Content creation']
                }
            ]
        },
        '60_day': {
            'beginner': [
                {
                    'title': 'Intermediate Projects',
                    'duration': 'Week 5-6',
                    'description': 'Apply skills to real-world scenarios',
                    'activities': [
                        'Build 2-3 substantial portfolio projects',
                        'Start contributing to open source projects',
                        'Network with professionals in your field',
                        'Begin building your online presence',
                        'Practice technical interviews if applicable'
                    ],
                    'deliverables': ['Multiple portfolio projects', 'Open source contributions', 'Professional network']
                },
                {
                    'title': 'Portfolio Enhancement',
                    'duration': 'Week 7-8',
                    'description': 'Polish and showcase your work',
                    'activities': [
                        'Create professional portfolio website',
                        'Write technical blog posts or articles',
                        'Optimize LinkedIn and other professional profiles',
                        'Gather testimonials and recommendations',
                        'Prepare elevator pitch and personal brand'
                    ],
                    'deliverables': ['Professional portfolio', 'Blog content', 'Optimized profiles']
                }
            ]
        },
        '90_day': {
            'beginner': [
                {
                    'title': 'Job Market Preparation',
                    'duration': 'Week 9-10',
                    'description': 'Prepare for job applications and interviews',
                    'activities': [
                        'Practice technical interviews and coding challenges',
                        'Prepare and rehearse elevator pitch',
                        'Research target companies and roles',
                        'Update resume with new projects and skills',
                        'Prepare for behavioral interviews'
                    ],
                    'deliverables': ['Updated resume', 'Interview preparation', 'Company research']
                },
                {
                    'title': 'Active Job Search',
                    'duration': 'Week 11-12',
                    'description': 'Apply and pursue opportunities',
                    'activities': [
                        'Apply to targeted job positions',
                        'Attend networking events and meetups',
                        'Schedule informational interviews',
                        'Follow up on applications professionally',
                        'Negotiate job offers when they come'
                    ],
                    'deliverables': ['Job applications', 'Interview schedule', 'Job offers']
                }
            ]
        }
    }
    
    # Get plan for the specific phase and level
    if phase in phase_plans and level in phase_plans[phase]:
        return phase_plans[phase][level]
    
    # Default fallback plan
    return [
        {
            'title': f'{phase.replace("_", " ").title()} Goals',
            'duration': 'This Phase',
            'description': f'Focus on {career_goal} development',
            'activities': [
                'Set clear learning objectives',
                'Practice relevant skills daily',
                'Build portfolio projects',
                'Network with professionals',
                'Track progress regularly'
            ],
            'deliverables': ['Progress tracking', 'Skill development', 'Professional growth']
        }
    ]

def calculate_total_hours(roadmap, time_commitment):
    """Calculate estimated total hours needed"""
    total_weeks = 12  # 3 months
    return total_weeks * time_commitment

@app.route('/api/roadmap/<roadmap_id>/progress', methods=['POST'])
def update_roadmap_progress():
    """Update progress on roadmap"""
    data = request.json
    roadmap_id = data.get('roadmap_id')
    phase = data.get('phase')
    progress = data.get('progress', 0)
    
    if roadmap_id in roadmaps_db:
        roadmaps_db[roadmap_id]['progress'][phase] = progress
        return jsonify({'success': True, 'updated_progress': progress})
    
    return jsonify({'error': 'Roadmap not found'}), 404

@app.route('/api/export/roadmap/<roadmap_id>', methods=['GET'])
def export_roadmap_pdf():
    """Export roadmap as PDF"""
    roadmap_id = request.args.get('roadmap_id')
    
    if roadmap_id not in roadmaps_db:
        return jsonify({'error': 'Roadmap not found'}), 404
    
    roadmap_data = roadmaps_db[roadmap_id]
    
    # Create PDF
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, height - 50, f"Career Roadmap: {roadmap_data['career_goal']}")
    
    y = height - 100
    p.setFont("Helvetica", 12)
    
    for phase_name, phase_data in roadmap_data['roadmap'].items():
        p.setFont("Helvetica-Bold", 14)
        p.drawString(50, y, f"{phase_name.replace('_', ' ').title()} Plan")
        y -= 30
        
        for item in phase_data:
            p.setFont("Helvetica-Bold", 12)
            p.drawString(70, y, item['title'])
            y -= 20
            
            p.setFont("Helvetica", 10)
            p.drawString(70, y, f"Duration: {item['duration']}")
            y -= 15
            p.drawString(70, y, item['description'])
            y -= 20
            
            for activity in item['activities']:
                p.drawString(90, y, f"• {activity}")
                y -= 15
            
            y -= 10
            
            if y < 100:  # Start new page
                p.showPage()
                y = height - 50
    
    p.save()
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'career_roadmap_{roadmap_id}.pdf',
        mimetype='application/pdf'
    )

@app.route('/api/share/roadmap/<roadmap_id>', methods=['GET'])
def share_roadmap():
    """Generate shareable link for roadmap"""
    roadmap_id = request.args.get('roadmap_id')
    
    if roadmap_id not in roadmaps_db:
        return jsonify({'error': 'Roadmap not found'}), 404
    
    # Generate shareable URL
    base_url = request.url_root
    share_url = f"{base_url}roadmap/{roadmap_id}"
    
    return jsonify({
        'share_url': share_url,
        'roadmap_id': roadmap_id,
        'created_at': roadmaps_db[roadmap_id]['created_at']
    })

@app.route('/roadmap/<roadmap_id>')
def view_shared_roadmap(roadmap_id):
    """View shared roadmap"""
    if roadmap_id not in roadmaps_db:
        return "Roadmap not found", 404
    
    roadmap_data = roadmaps_db[roadmap_id]
    
    # Return simple HTML view of roadmap
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Shared Career Roadmap</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
            .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 40px; border-radius: 10px; }}
            h1 {{ color: #333; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
            .phase {{ margin: 30px 0; padding: 20px; background: #f8f9ff; border-radius: 8px; }}
            .phase h2 {{ color: #667eea; }}
            .item {{ margin: 20px 0; padding: 15px; background: white; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
            ul {{ margin: 10px 0; padding-left: 20px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Career Roadmap: {roadmap_data['career_goal']}</h1>
            <p><strong>Level:</strong> {roadmap_data['current_level'].title()}</p>
            <p><strong>Time Commitment:</strong> {roadmap_data['time_commitment']} hours/week</p>
            <p><strong>Created:</strong> {roadmap_data['created_at'][:10]}</p>
    """
    
    for phase_name, phase_data in roadmap_data['roadmap'].items():
        html += f'<div class="phase"><h2>{phase_name.replace("_", " ").title()} Plan</h2>'
        
        for item in phase_data:
            html += f"""
            <div class="item">
                <h3>{item['title']}</h3>
                <p><strong>Duration:</strong> {item['duration']}</p>
                <p>{item['description']}</p>
                <ul>
            """
            for activity in item['activities']:
                html += f"<li>{activity}</li>"
            html += "</ul></div>"
        
        html += "</div>"
    
    html += """
        </div>
        <script>
            // Add some interactivity
            document.addEventListener('DOMContentLoaded', function() {
                const items = document.querySelectorAll('.item');
                items.forEach(item => {
                    item.addEventListener('click', function() {
                        this.style.backgroundColor = '#e8f4fd';
                        setTimeout(() => {
                            this.style.backgroundColor = 'white';
                        }, 1000);
                    });
                });
            });
        </script>
    </body>
    </html>
    """
    
    return html

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get application statistics"""
    total_interviews = len(interviews_db)
    total_resumes = len(resumes_db)
    total_roadmaps = len(roadmaps_db)
    
    return jsonify({
        'total_interviews': total_interviews,
        'total_resumes_analyzed': total_resumes,
        'total_roadmaps_generated': total_roadmaps,
        'success_rate': random.randint(85, 95),  # Mock success rate
        'avg_interview_score': round(random.uniform(6.5, 8.5), 1),
        'avg_resume_score': random.randint(75, 90),
        'industries_covered': 15,
        'active_users': random.randint(100, 500)
    })

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Submit user feedback"""
    data = request.json
    feedback = {
        'rating': data.get('rating'),
        'comment': data.get('comment'),
        'feature': data.get('feature'),
        'timestamp': datetime.now().isoformat(),
        'user_id': data.get('user_id', 'anonymous')
    }
    
    # In real app, save to database
    feedback_id = str(uuid.uuid4())
    
    return jsonify({
        'feedback_id': feedback_id,
        'message': 'Thank you for your feedback!',
        'status': 'received'
    })

@app.route('/api/resources', methods=['GET'])
def get_learning_resources():
    """Get learning resources by category"""
    category = request.args.get('category', 'general')
    
    resources = {
        'programming': [
            {'title': 'freeCodeCamp', 'url': 'https://freecodecamp.org', 'type': 'free'},
            {'title': 'Codecademy', 'url': 'https://codecademy.com', 'type': 'freemium'},
            {'title': 'LeetCode', 'url': 'https://leetcode.com', 'type': 'freemium'},
            {'title': 'HackerRank', 'url': 'https://hackerrank.com', 'type': 'free'}
        ],
        'data_science': [
            {'title': 'Kaggle Learn', 'url': 'https://kaggle.com/learn', 'type': 'free'},
            {'title': 'Coursera Data Science', 'url': 'https://coursera.org', 'type': 'paid'},
            {'title': 'DataCamp', 'url': 'https://datacamp.com', 'type': 'paid'},
            {'title': 'Fast.ai', 'url': 'https://fast.ai', 'type': 'free'}
        ],
        'design': [
            {'title': 'Figma Academy', 'url': 'https://figma.com', 'type': 'free'},
            {'title': 'Adobe XD Tutorials', 'url': 'https://adobe.com', 'type': 'free'},
            {'title': 'Dribbble', 'url': 'https://dribbble.com', 'type': 'freemium'},
            {'title': 'Behance', 'url': 'https://behance.net', 'type': 'free'}
        ],
        'general': [
            {'title': 'LinkedIn Learning', 'url': 'https://linkedin.com/learning', 'type': 'paid'},
            {'title': 'Coursera', 'url': 'https://coursera.org', 'type': 'freemium'},
            {'title': 'edX', 'url': 'https://edx.org', 'type': 'freemium'},
            {'title': 'Udemy', 'url': 'https://udemy.com', 'type': 'paid'}
        ]
    }
    
    return jsonify({
        'category': category,
        'resources': resources.get(category, resources['general'])
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)