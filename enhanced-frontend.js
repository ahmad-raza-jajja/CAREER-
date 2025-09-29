// Enhanced JavaScript for Backend Integration
// Add this to your HTML file or create as separate JS file

const API_BASE_URL = 'http://localhost:5000/api';
let currentInterviewSession = null;

// Enhanced Interview Functions with Backend Integration
async function startInterviewWithAPI() {
    const jobRole = document.getElementById('jobRole').value;
    const experienceLevel = document.getElementById('experienceLevel').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/interview/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                job_role: jobRole,
                experience_level: experienceLevel,
                type: 'behavioral'
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            currentInterviewSession = data.session_id;
            document.getElementById('interviewArea').style.display = 'block';
            
            const chatContainer = document.getElementById('chatContainer');
            chatContainer.innerHTML = `
                <div class="message bot">
                    <strong>AI Interviewer:</strong> ${data.first_question}
                </div>
                <div class="progress-info" style="margin: 1rem 0; padding: 1rem; background: rgba(102, 126, 234, 0.1); border-radius: 10px;">
                    <small>Question ${data.current_question} of ${data.total_questions}</small>
                </div>
            `;
            
            userProgress.interviews++;
        } else {
            alert('Error starting interview: ' + data.error);
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Failed to start interview. Please try again.');
    }
}

async function submitAnswerToAPI() {
    const answerInput = document.getElementById('answerInput');
    const answer = answerInput.value.trim();
    
    if (!answer || !currentInterviewSession) return;
    
    const chatContainer = document.getElementById('chatContainer');
    
    // Add user answer to chat
    const userMessage = document.createElement('div');
    userMessage.className = 'message user';
    userMessage.innerHTML = `<strong>You:</strong> ${answer}`;
    chatContainer.appendChild(userMessage);
    
    // Show loading
    const loadingMessage = document.createElement('div');
    loadingMessage.className = 'message bot loading';
    loadingMessage.innerHTML = '<strong>AI:</strong> <i class="fas fa-spinner fa-spin"></i> Analyzing your answer...';
    chatContainer.appendChild(loadingMessage);
    
    try {
        const response = await fetch(`${API_BASE_URL}/interview/answer`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                session_id: currentInterviewSession,
                answer: answer
            })
        });
        
        const data = await response.json();
        
        // Remove loading message
        chatContainer.removeChild(loadingMessage);
        
        if (response.ok) {
            // Add feedback
            const feedbackMessage = document.createElement('div');
            feedbackMessage.className = 'message bot';
            feedbackMessage.innerHTML = `
                <strong>AI Feedback:</strong> ${data.feedback}
                <div style="margin-top: 1rem;">
                    <div class="score-badge" style="background: ${getScoreColor(data.score)}; color: white; padding: 0.5rem 1rem; border-radius: 20px; display: inline-block;">
                        Score: ${data.score}/10
                    </div>
                </div>
                ${data.suggestions ? `
                    <div style="margin-top: 1rem;">
                        <strong>💡 Suggestions:</strong>
                        <ul style="margin-top: 0.5rem;">
                            ${data.suggestions.map(s => `<li>${s}</li>`).join('')}
                        </ul>
                    </div>
                ` : ''}
            `;
            chatContainer.appendChild(feedbackMessage);
            
            // Check if interview is complete
            if (data.interview_complete) {
                const finalMessage = document.createElement('div');
                finalMessage.className = 'message bot';
                finalMessage.innerHTML = `
                    <strong>🎉 Interview Complete!</strong><br>
                    ${data.final_feedback}
                    <div style="margin-top: 1rem;">
                        <div class="final-score" style="background: ${getScoreColor(data.overall_score)}; color: white; padding: 1rem; border-radius: 15px; text-align: center;">
                            <h3 style="margin: 0;">Overall Score: ${data.overall_score}/10</h3>
                            <p style="margin: 0.5rem 0 0 0;">Questions Answered: ${data.total_questions_answered}</p>
                        </div>
                    </div>
                    <div style="margin-top: 1rem; text-align: center;">
                        <button class="btn btn-primary" onclick="exportInterviewResults()">
                            <i class="fas fa-download"></i> Export Results
                        </button>
                        <button class="btn btn-secondary" onclick="startInterviewWithAPI()">
                            <i class="fas fa-redo"></i> Try Again
                        </button>
                    </div>
                `;
                chatContainer.appendChild(finalMessage);
                currentInterviewSession = null;
            } else if (data.next_question) {
                // Add next question
                setTimeout(() => {
                    const nextQuestion = document.createElement('div');
                    nextQuestion.className = 'message bot';
                    nextQuestion.innerHTML = `
                        <strong>AI Interviewer:</strong> ${data.next_question}
                        <div class="progress-info" style="margin: 1rem 0; padding: 1rem; background: rgba(102, 126, 234, 0.1); border-radius: 10px;">
                            <small>Question ${data.question_number} of ${data.total_questions}</small>
                            <div class="progress-bar" style="margin-top: 0.5rem;">
                                <div class="progress-fill" style="width: ${(data.question_number / data.total_questions) * 100}%;"></div>
                            </div>
                        </div>
                    `;
                    chatContainer.appendChild(nextQuestion);
                    chatContainer.scrollTop = chatContainer.scrollHeight;
                }, 1000);
            }
        }
        
        answerInput.value = '';
        chatContainer.scrollTop = chatContainer.scrollHeight;
        
    } catch (error) {
        console.error('Error:', error);
        chatContainer.removeChild(loadingMessage);
        alert('Failed to submit answer. Please try again.');
    }
}

function getScoreColor(score) {
    if (score >= 8) return '#28a745';
    if (score >= 6) return '#17a2b8';
    if (score >= 4) return '#ffc107';
    return '#dc3545';
}

// Enhanced Resume Analysis with Backend
async function analyzeResumeWithAPI(input) {
    const file = input.files[0];
    if (!file) return;
    
    const uploadArea = document.querySelector('.upload-area');
    uploadArea.innerHTML = `
        <i class="fas fa-spinner fa-spin loading" style="font-size: 3rem; color: #667eea; margin-bottom: 1rem;"></i>
        <h3>Analyzing Resume...</h3>
        <p>Our AI is scanning your resume for optimization opportunities</p>
    `;
    
    // Create FormData for file upload
    const formData = new FormData();
    formData.append('resume', file);
    
    try {
        const response = await fetch(`${API_BASE_URL}/resume/analyze`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayEnhancedResumeResults(data);
            userProgress.resumesAnalyzed++;
        } else {
            throw new Error(data.error || 'Analysis failed');
        }
        
    } catch (error) {
        console.error('Error:', error);
        uploadArea.innerHTML = `
            <i class="fas fa-exclamation-triangle" style="font-size: 3rem; color: #dc3545; margin-bottom: 1rem;"></i>
            <h3>Analysis Failed</h3>
            <p>Please try again or contact support</p>
        `;
    }
}

function displayEnhancedResumeResults(data) {
    const uploadArea = document.querySelector('.upload-area');
    uploadArea.innerHTML = `
        <i class="fas fa-check-circle" style="font-size: 3rem; color: #28a745; margin-bottom: 1rem;"></i>
        <h3>Analysis Complete!</h3>
        <p>Your resume has been thoroughly analyzed</p>
    `;
    
    const resultsDiv = document.getElementById('resumeAnalysis');
    resultsDiv.style.display = 'block';
    
    // Animate score progression
    animateScore('resumeScore', 'scoreText', data.overall_score);
    
    // Update all stats with animation
    animateCounter('strengthsCount', data.strengths_count);
    animateCounter('improvementsCount', data.improvements_count);
    animateCounter('keywordsCount', data.keywords_count);
    document.getElementById('atsScore').textContent = data.ats_score + '%';
    
    // Generate enhanced detailed feedback
    const detailedFeedback = document.getElementById('detailedFeedback');
    detailedFeedback.innerHTML = `
        <div class="analysis-sections">
            <div class="section-scores" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; margin: 2rem 0;">
                ${Object.entries(data.detailed_sections || {}).map(([section, info]) => `
                    <div class="score-card" style="text-align: center; padding: 1rem; background: var(--glass-bg); border-radius: 10px;">
                        <h4 style="margin: 0; text-transform: capitalize;">${section.replace('_', ' ')}</h4>
                        <div class="score-circle" style="font-size: 1.5rem; font-weight: bold; color: ${getScoreColor(info.score/10)};">
                            ${info.score}/100
                        </div>
                        <p style="font-size: 0.9rem; margin: 0.5rem 0 0 0;">${info.feedback}</p>
                    </div>
                `).join('')}
            </div>
            
            <h4 style="color: #28a745; margin-top: 2rem;">✅ Strengths:</h4>
            <div class="strengths-list">
                ${data.strengths.map(strength => `
                    <div class="feedback-item" style="padding: 0.8rem; margin: 0.5rem 0; background: rgba(40, 167, 69, 0.1); border-left: 4px solid #28a745; border-radius: 5px;">
                        <i class="fas fa-check-circle" style="color: #28a745; margin-right: 0.5rem;"></i>
                        ${strength}
                    </div>
                `).join('')}
            </div>
            
            <h4 style="color: #dc3545; margin-top: 2rem;">⚠️ Areas for Improvement:</h4>
            <div class="improvements-list">
                ${data.improvements.map(improvement => `
                    <div class="feedback-item" style="padding: 0.8rem; margin: 0.5rem 0; background: rgba(220, 53, 69, 0.1); border-left: 4px solid #dc3545; border-radius: 5px;">
                        <i class="fas fa-exclamation-triangle" style="color: #dc3545; margin-right: 0.5rem;"></i>
                        ${improvement}
                    </div>
                `).join('')}
            </div>
            
            <h4 style="color: #007bff; margin-top: 2rem;">💡 Smart Recommendations:</h4>
            <div class="recommendations-list">
                ${data.recommendations.map(rec => `
                    <div class="feedback-item" style="padding: 0.8rem; margin: 0.5rem 0; background: rgba(0, 123, 255, 0.1); border-left: 4px solid #007bff; border-radius: 5px;">
                        <i class="fas fa-lightbulb" style="color: #007bff; margin-right: 0.5rem;"></i>
                        ${rec}
                    </div>
                `).join('')}
            </div>
            
            <div style="text-align: center; margin-top: 2rem;">
                <button class="btn btn-primary" onclick="exportResumeAnalysis()">
                    <i class="fas fa-download"></i> Export Analysis
                </button>
                <button class="btn btn-secondary" onclick="shareAnalysis()">
                    <i class="fas fa-share"></i> Share Results
                </button>
            </div>
        </div>
    `;
}

// Enhanced Skills Analysis with Backend
async function analyzeSkillsWithAPI() {
    const targetJob = document.getElementById('targetJob').value;
    const currentSkills = document.getElementById('currentSkills').value;
    const industry = document.getElementById('industry').value;
    
    if (!targetJob || !currentSkills) {
        showNotification('Please fill in all required fields.', 'warning');
        return;
    }
    
    // Show loading
    const skillsResults = document.getElementById('skillsResults');
    skillsResults.style.display = 'block';
    skillsResults.innerHTML = `
        <div style="text-align: center; padding: 2rem;">
            <i class="fas fa-spinner fa-spin" style="font-size: 2rem; color: #667eea;"></i>
            <h3>Analyzing Your Skills...</h3>
            <p>Comparing against industry requirements</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE_URL}/skills/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                target_job: targetJob,
                current_skills: currentSkills,
                industry: industry
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayEnhancedSkillsResults(data);
            userProgress.skillsAnalyzed++;
        } else {
            throw new Error(data.error || 'Analysis failed');
        }
        
    } catch (error) {
        console.error('Error:', error);
        skillsResults.innerHTML = `
            <div style="text-align: center; padding: 2rem; color: #dc3545;">
                <i class="fas fa-exclamation-triangle" style="font-size: 2rem;"></i>
                <h3>Analysis Failed</h3>
                <p>Please try again</p>
            </div>
        `;
    }
}

function displayEnhancedSkillsResults(data) {
    const skillsResults = document.getElementById('skillsResults');
    const breakdown = document.getElementById('skillsBreakdown');
    
    skillsResults.innerHTML = `
        <h3>Skills Analysis Results</h3>
        <div id="skillsBreakdown"></div>
    `;
    
    // Create enhanced breakdown
    let html = `
        <div class="skills-overview" style="margin-bottom: 2rem;">
            <div class="match-score" style="text-align: center; padding: 2rem; background: var(--glass-bg); border-radius: 15px; margin-bottom: 2rem;">
                <div style="font-size: 3rem; font-weight: bold; background: var(--success-gradient); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;">
                    ${data.match_percentage}%
                </div>
                <h3>Skills Match Score</h3>
                <p>${data.total_matched} out of ${data.total_required} required skills</p>
                <div class="progress-bar" style="margin-top: 1rem;">
                    <div class="progress-fill" style="width: ${data.match_percentage}%;"></div>
                </div>
            </div>
        </div>
    `;
    
    // Matched Skills Section
    if (data.matched_skills && data.matched_skills.length > 0) {
        html += '<h4 style="color: #28a745; margin: 2rem 0 1rem 0;">✅ Skills You Have:</h4>';
        data.matched_skills.forEach(skill => {
            html += `
                <div class="skill-item" style="animation: fadeInLeft 0.5s ease;">
                    <span><i class="fas fa-check-circle" style="color: #28a745; margin-right: 0.5rem;"></i>${skill}</span>
                    <span class="skill-level skill-advanced">Matched</span>
                </div>
            `;
        });
    }
    
    // Missing Skills Section
    if (data.missing_skills && data.missing_skills.length > 0) {
        html += '<h4 style="color: #dc3545; margin: 2rem 0 1rem 0;">❌ Skills to Develop:</h4>';
        data.missing_skills.forEach((skillObj, index) => {
            const skill = typeof skillObj === 'object' ? skillObj.skill : skillObj;
            const priority = typeof skillObj === 'object' ? skillObj.priority : (Math.random() > 0.5 ? 'High Priority' : 'Medium Priority');
            const priorityClass = priority === 'High Priority' ? 'skill-beginner' : 'skill-intermediate';
            
            html += `
                <div class="skill-item" style="animation: fadeInRight 0.5s ease; animation-delay: ${index * 0.1}s;">
                    <div>
                        <span><i class="fas fa-exclamation-circle" style="color: #dc3545; margin-right: 0.5rem;"></i>${skill}</span>
                        ${typeof skillObj === 'object' && skillObj.learning_resources ? `
                            <div style="margin-top: 0.5rem; font-size: 0.9rem;">
                                <strong>Resources:</strong> ${skillObj.learning_resources.join(', ')}
                            </div>
                        ` : ''}
                    </div>
                    <span class="skill-level ${priorityClass}">${priority}</span>
                </div>
            `;
        });
    }
    
    // Additional Skills Section
    if (data.additional_skills && data.additional_skills.length > 0) {
        html += '<h4 style="color: #007bff; margin: 2rem 0 1rem 0;">💡 Additional Skills:</h4>';
        data.additional_skills.forEach(skill => {
            html += `
                <div class="skill-item">
                    <span><i class="fas fa-plus-circle" style="color: #007bff; margin-right: 0.5rem;"></i>${skill}</span>
                    <span class="skill-level skill-advanced">Bonus</span>
                </div>
            `;
        });
    }
    
    // Recommendations Section
    if (data.recommendations && data.recommendations.length > 0) {
        html += `
            <div class="recommendations-section" style="margin-top: 3rem; padding: 2rem; background: var(--glass-bg); border-radius: 15px;">
                <h4 style="color: #667eea; margin-bottom: 1rem;"><i class="fas fa-lightbulb"></i> Smart Recommendations:</h4>
                <ul style="list-style: none; padding: 0;">
                    ${data.recommendations.map(rec => `
                        <li style="padding: 0.8rem; margin: 0.5rem 0; background: rgba(102, 126, 234, 0.1); border-radius: 8px; border-left: 4px solid #667eea;">
                            <i class="fas fa-arrow-right" style="color: #667eea; margin-right: 0.5rem;"></i>
                            ${rec}
                        </li>
                    `).join('')}
                </ul>
            </div>
        `;
    }
    
    // Learning Path Section
    if (data.learning_path && data.learning_path.length > 0) {
        html += `
            <div class="learning-path-section" style="margin-top: 3rem; padding: 2rem; background: var(--glass-bg); border-radius: 15px;">
                <h4 style="color: #28a745; margin-bottom: 1rem;"><i class="fas fa-route"></i> Suggested Learning Path:</h4>
                <div class="learning-timeline">
                    ${data.learning_path.map((pathItem, index) => `
                        <div class="learning-step" style="position: relative; padding: 1.5rem; margin: 1rem 0; background: white; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); border-left: 4px solid #28a745;">
                            <h5 style="margin: 0 0 0.5rem 0; color: #28a745;">${pathItem.week}: ${pathItem.skill}</h5>
                            <ul style="margin: 0; padding-left: 1.5rem;">
                                ${pathItem.activities.map(activity => `<li style="margin: 0.3rem 0;">${activity}</li>`).join('')}
                            </ul>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
    
    // Action buttons
    html += `
        <div style="text-align: center; margin-top: 2rem;">
            <button class="btn btn-primary" onclick="generateRoadmapFromSkills('${data.job_category || 'general'}')">
                <i class="fas fa-route"></i> Generate Learning Roadmap
            </button>
            <button class="btn btn-secondary" onclick="exportSkillsAnalysis()">
                <i class="fas fa-download"></i> Export Analysis
            </button>
        </div>
    `;
    
    document.getElementById('skillsBreakdown').innerHTML = html;
}

// Enhanced Roadmap Generation with Backend
async function generateRoadmapWithAPI() {
    const careerGoal = document.getElementById('careerGoal').value;
    const currentLevel = document.getElementById('currentLevel').value;
    const timeCommitment = document.getElementById('timeCommitment').value;
    
    if (!careerGoal) {
        showNotification('Please enter your career goal.', 'warning');
        return;
    }
    
    const roadmapResults = document.getElementById('roadmapResults');
    roadmapResults.style.display = 'block';
    roadmapResults.innerHTML = `
        <div style="text-align: center; padding: 3rem;">
            <i class="fas fa-spinner fa-spin" style="font-size: 3rem; color: #667eea; margin-bottom: 1rem;"></i>
            <h3>Generating Your Personalized Roadmap...</h3>
            <p>Creating a tailored learning path based on your goals</p>
        </div>
    `;
    
    try {
        const response = await fetch(`${API_BASE_URL}/roadmap/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                career_goal: careerGoal,
                current_level: currentLevel,
                time_commitment: timeCommitment
            })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayEnhancedRoadmap(data);
            userProgress.roadmapsGenerated++;
        } else {
            throw new Error(data.error || 'Roadmap generation failed');
        }
        
    } catch (error) {
        console.error('Error:', error);
        roadmapResults.innerHTML = `
            <div style="text-align: center; padding: 2rem; color: #dc3545;">
                <i class="fas fa-exclamation-triangle" style="font-size: 2rem;"></i>
                <h3>Generation Failed</h3>
                <p>Please try again</p>
            </div>
        `;
    }
}

function displayEnhancedRoadmap(data) {
    const roadmapResults = document.getElementById('roadmapResults');
    
    roadmapResults.innerHTML = `
        <div class="roadmap-header" style="text-align: center; margin-bottom: 2rem; padding: 2rem; background: var(--glass-bg); border-radius: 15px;">
            <h3>Your Personalized Career Roadmap</h3>
            <p><strong>Estimated Time:</strong> ${data.estimated_hours} hours total</p>
            <div class="roadmap-stats" style="display: flex; justify-content: space-around; margin-top: 1rem;">
                <div style="text-align: center;">
                    <div style="font-size: 1.5rem; font-weight: bold; color: #667eea;">90</div>
                    <div style="font-size: 0.9rem;">Days</div>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 1.5rem; font-weight: bold; color: #667eea;">${Math.ceil(data.estimated_hours / 12)}</div>
                    <div style="font-size: 0.9rem;">Weeks</div>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 1.5rem; font-weight: bold; color: #667eea;">${data.estimated_hours}</div>
                    <div style="font-size: 0.9rem;">Hours</div>
                </div>
            </div>
        </div>
        
        <div class="tabs">
            <button class="tab active" onclick="switchRoadmapTab('30day', this)">30 Days</button>
            <button class="tab" onclick="switchRoadmapTab('60day', this)">60 Days</button>
            <button class="tab" onclick="switchRoadmapTab('90day', this)">90 Days</button>
        </div>
        
        <div id="30day" class="tab-content active">
            <div class="roadmap-timeline" id="roadmap30"></div>
        </div>
        
        <div id="60day" class="tab-content">
            <div class="roadmap-timeline" id="roadmap60"></div>
        </div>
        
        <div id="90day" class="tab-content">
            <div class="roadmap-timeline" id="roadmap90"></div>
        </div>
        
        <div style="margin-top: 2rem; text-align: center;">
            <button class="btn btn-primary" onclick="exportRoadmapPDF('${data.roadmap_id}')">
                <i class="fas fa-download"></i> Export as PDF
            </button>
            <button class="btn btn-secondary" onclick="shareRoadmapLink('${data.roadmap_id}')">
                <i class="fas fa-share"></i> Share Roadmap
            </button>
            <button class="btn btn-secondary" onclick="trackRoadmapProgress('${data.roadmap_id}')">
                <i class="fas fa-chart-line"></i> Track Progress
            </button>
        </div>
    `;
    
    // Generate roadmap phases
    generateEnhancedRoadmapPhase('roadmap30', data.roadmap['30_day'] || []);
    generateEnhancedRoadmapPhase('roadmap60', data.roadmap['60_day'] || []);
    generateEnhancedRoadmapPhase('roadmap90', data.roadmap['90_day'] || []);
    
    // Store roadmap ID for future use
    window.currentRoadmapId = data.roadmap_id;
}

function generateEnhancedRoadmapPhase(containerId, plan) {
    const container = document.getElementById(containerId);
    container.innerHTML = '';
    
    plan.forEach((item, index) => {
        const roadmapItem = document.createElement('div');
        roadmapItem.className = 'roadmap-item';
        roadmapItem.style.animationDelay = `${index * 0.2}s`;
        roadmapItem.innerHTML = `
            <div class="roadmap-item-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <h4 style="margin: 0; color: #667eea;">${item.title}</h4>
                <span style="background: var(--primary-gradient); color: white; padding: 0.3rem 0.8rem; border-radius: 15px; font-size: 0.8rem;">
                    ${item.duration}
                </span>
            </div>
            <p style="margin-bottom: 1rem; color: var(--text-secondary);">${item.description}</p>
            
            <div class="activities-section" style="margin-bottom: 1rem;">
                <strong style="color: var(--text-primary);"><i class="fas fa-tasks"></i> Key Activities:</strong>
                <ul style="margin-top: 0.8rem; padding-left: 0; list-style: none;">
                    ${item.activities.map(activity => `
                        <li style="padding: 0.5rem; margin: 0.3rem 0; background: rgba(102, 126, 234, 0.05); border-radius: 8px; border-left: 3px solid #667eea;">
                            <label style="display: flex; align-items: center; cursor: pointer;">
                                <input type="checkbox" style="margin-right: 0.8rem;" onchange="updateActivityProgress(this)">
                                ${activity}
                            </label>
                        </li>
                    `).join('')}
                </ul>
            </div>
            
            ${item.deliverables ? `
                <div class="deliverables-section">
                    <strong style="color: var(--text-primary);"><i class="fas fa-trophy"></i> Expected Deliverables:</strong>
                    <ul style="margin-top: 0.5rem; padding-left: 1.5rem;">
                        ${item.deliverables.map(deliverable => `<li style="margin: 0.3rem 0;">${deliverable}</li>`).join('')}
                    </ul>
                </div>
            ` : ''}
            
            <div class="progress-section" style="margin-top: 1rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                    <small style="color: var(--text-secondary);">Progress</small>
                    <small class="progress-text" style="color: var(--text-secondary);">0%</small>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: 0%;"></div>
                </div>
            </div>
        `;
        container.appendChild(roadmapItem);
    });
}

// Utility Functions
function animateScore(progressId, textId, targetScore) {
    const progressElement = document.getElementById(progressId);
    const textElement = document.getElementById(textId);
    let currentScore = 0;
    
    const interval = setInterval(() => {
        currentScore += 2;
        progressElement.style.width = currentScore + '%';
        textElement.textContent = currentScore + '/100';
        
        if (currentScore >= targetScore) {
            progressElement.style.width = targetScore + '%';
            textElement.textContent = targetScore + '/100';
            clearInterval(interval);
        }
    }, 50);
}

function animateCounter(elementId, targetValue) {
    const element = document.getElementById(elementId);
    let currentValue = 0;
    const increment = Math.ceil(targetValue / 20);
    
    const interval = setInterval(() => {
        currentValue += increment;
        element.textContent = currentValue;
        
        if (currentValue >= targetValue) {
            element.textContent = targetValue;
            clearInterval(interval);
        }
    }, 100);
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#28a745' : type === 'warning' ? '#ffc107' : type === 'error' ? '#dc3545' : '#007bff'};
        color: white;
        border-radius: 10px;
        z-index: 9999;
        animation: slideInRight 0.3s ease;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

function updateActivityProgress(checkbox) {
    const roadmapItem = checkbox.closest('.roadmap-item');
    const checkboxes = roadmapItem.querySelectorAll('input[type="checkbox"]');
    const checkedBoxes = roadmapItem.querySelectorAll('input[type="checkbox"]:checked');
    
    const progressPercent = Math.round((checkedBoxes.length / checkboxes.length) * 100);
    
    const progressBar = roadmapItem.querySelector('.progress-fill');
    const progressText = roadmapItem.querySelector('.progress-text');
    
    progressBar.style.width = progressPercent + '%';
    progressText.textContent = progressPercent + '%';
    
    // Save progress if roadmap ID is available
    if (window.currentRoadmapId) {
        // In real implementation, save to backend
        localStorage.setItem(`roadmap_progress_${window.currentRoadmapId}`, JSON.stringify({
            updated: Date.now(),
            progress: progressPercent
        }));
    }
}

// Export Functions
async function exportRoadmapPDF(roadmapId) {
    try {
        const response = await fetch(`${API_BASE_URL}/export/roadmap/${roadmapId}`);
        const blob = await response.blob();
        
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `career_roadmap_${roadmapId}.pdf`;
        a.click();
        
        window.URL.revokeObjectURL(url);
        showNotification('Roadmap exported successfully!', 'success');
    } catch (error) {
        console.error('Export error:', error);
        showNotification('Export failed. Please try again.', 'error');
    }
}

async function shareRoadmapLink(roadmapId) {
    try {
        const response = await fetch(`${API_BASE_URL}/share/roadmap/${roadmapId}`);
        const data = await response.json();
        
        document.getElementById('shareLink').value = data.share_url;
        document.getElementById('shareModal').classList.add('active');
    } catch (error) {
        console.error('Share error:', error);
        showNotification('Failed to generate share link.', 'error');
    }
}

// Enhanced function replacements for existing ones
function startInterview() {
    startInterviewWithAPI();
}

function submitAnswer() {
    submitAnswerToAPI();
}

function analyzeResume(input) {
    analyzeResumeWithAPI(input);
}

function analyzeSkills() {
    analyzeSkillsWithAPI();
}

function generateRoadmap() {
    generateRoadmapWithAPI();
}

// Add these CSS animations
const additionalStyles = `
    @keyframes slideInRight {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes slideOutRight {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
    
    @keyframes fadeInLeft {
        from { transform: translateX(-30px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes fadeInRight {
        from { transform: translateX(30px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    .notification {
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    }
    
    .skill-item:hover {
        transform: translateX(5px);
        transition: transform 0.3s ease;
    }
    
    .roadmap-item {
        animation: fadeInUp 0.6s ease both;
    }
    
    .feedback-item {
        animation: fadeInUp 0.4s ease both;
    }
    
    .score-card {
        transition: transform 0.3s ease;
    }
    
    .score-card:hover {
        transform: translateY(-5px);
    }
`;

// Inject additional styles
const styleSheet = document.createElement('style');
styleSheet.textContent = additionalStyles;
document.head.appendChild(styleSheet);