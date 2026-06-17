// Dashboard JavaScript
class InterviewDashboard {
    constructor() {
        this.currentUser = null;
        this.currentSection = 'dashboard';
        this.currentQuestions = [];
        this.currentQuestionIndex = 0;
        this.interviewStartTime = null;
        this.interviewEndTime = null;
        this.isUploading = false; // Prevent multiple simultaneous uploads

        this.init();
    }

    init() {
        this.loadUserProfile();
        this.setupEventListeners();
        this.loadDashboardStats();
        this.loadRoles();
        
        // Check URL hash and load appropriate section
        const hash = window.location.hash.substring(1); // Remove #
        const validSections = ['dashboard', 'resume', 'roles', 'interview', 'performance', 'settings'];
        const initialSection = validSections.includes(hash) ? hash : 'dashboard';
        
        this.switchSection(initialSection);
    }

    // User Profile Management
    async loadUserProfile() {
        try {
            const response = await fetch('/api/auth/profile');
            const data = await response.json();
            
            if (data.user) {
                this.currentUser = data.user;
                document.getElementById('username').textContent = data.user.username;
                document.getElementById('userEmail').textContent = data.user.email;
                
                // Update interview page user info as well
                const interviewUsername = document.getElementById('interviewUsername');
                const interviewUserEmail = document.getElementById('interviewUserEmail');
                if (interviewUsername) interviewUsername.textContent = data.user.username;
                if (interviewUserEmail) interviewUserEmail.textContent = data.user.email;
                
                // Update settings page user info
                const settingsUsername = document.getElementById('settingsUsername');
                const settingsUserEmail = document.getElementById('settingsUserEmail');
                if (settingsUsername) settingsUsername.textContent = data.user.username;
                if (settingsUserEmail) settingsUserEmail.textContent = data.user.email;
            }
        } catch (error) {
            console.error('Error loading user profile:', error);
        }
    }

    // Event Listeners Setup
    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = link.getAttribute('data-section');
                this.switchSection(section);
            });
        });

        // Resume Upload
        this.setupResumeUpload();
        
        // Interview Setup
        this.setupInterviewHandlers();
        
        // Handle browser back/forward
        window.addEventListener('hashchange', () => {
            const hash = window.location.hash.substring(1);
            const validSections = ['dashboard', 'resume', 'roles', 'interview', 'performance', 'settings'];
            if (validSections.includes(hash)) {
                this.switchSectionFromHash(hash);
            }
        });
    }

    // Section Navigation
    switchSection(sectionName) {
        // Update URL hash
        window.location.hash = sectionName;

        // Update navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        document.querySelector(`[data-section="${sectionName}"]`).parentElement.classList.add('active');

        // Update content
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById(`${sectionName}-section`).classList.add('active');

        this.currentSection = sectionName;

        // Load section-specific data
        switch (sectionName) {
            case 'dashboard':
                this.loadDashboardStats();
                break;
            case 'roles':
                this.loadRoleMatching();
                break;
            case 'performance':
                this.loadPerformanceAnalysis();
                break;
        }
    }

    // Switch section from hash change (avoid updating hash again)
    switchSectionFromHash(sectionName) {
        // Update navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        document.querySelector(`[data-section="${sectionName}"]`).parentElement.classList.add('active');

        // Update content
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });
        document.getElementById(`${sectionName}-section`).classList.add('active');

        this.currentSection = sectionName;

        // Load section-specific data
        switch (sectionName) {
            case 'dashboard':
                this.loadDashboardStats();
                break;
            case 'roles':
                this.loadRoleMatching();
                break;
        }
    }

    // Dashboard Statistics
    async loadDashboardStats() {
        try {
            // Load actual stats from dedicated API endpoint
            const response = await fetch('/api/auth/dashboard-stats');
            const data = await response.json();

            if (response.ok && data.stats) {
                document.getElementById('resumeCount').textContent = data.stats.resumes_uploaded;
                document.getElementById('rolesMatched').textContent = data.stats.roles_matched;
            } else {
                // Fallback to 0 values if API fails
                document.getElementById('resumeCount').textContent = 0;
                document.getElementById('rolesMatched').textContent = 0;
            }
        } catch (error) {
            console.error('Error loading dashboard stats:', error);
            // Fallback to 0 values if API fails
            document.getElementById('resumeCount').textContent = 0;
            document.getElementById('rolesMatched').textContent = 0;
        }
    }


    // Resume Upload Functionality
    setupResumeUpload() {
        const uploadArea = document.getElementById('uploadArea');
        const resumeInput = document.getElementById('resumeInput');
        const browseBtn = uploadArea.querySelector('.browse-btn');

        // Click to browse - only handle clicks on the upload area, not the browse button specifically
        uploadArea.addEventListener('click', (e) => {
            // Prevent multiple triggers by ensuring we only handle the main click
            if (!resumeInput.disabled) {
                resumeInput.click();
            }
        });

        // Drag and drop
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', () => {
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.handleResumeUpload(files[0]);
            }
        });

        // File input change
        resumeInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.handleResumeUpload(e.target.files[0]);
            }
        });
    }

    async handleResumeUpload(file) {
        // Prevent multiple simultaneous uploads
        if (this.isUploading) {
            console.log('⚠️ Upload already in progress, skipping...');
            return;
        }

        console.log('📄 Starting resume upload:', file.name, file.size, file.type);
        this.isUploading = true;

        if (!file.type.includes('pdf')) {
            this.showNotification('Please upload a PDF file only.', 'error');
            this.isUploading = false;
            return;
        }

        if (file.size > 10 * 1024 * 1024) {
            this.showNotification('File size must be less than 10MB.', 'error');
            this.isUploading = false;
            return;
        }

        // Show progress and disable input
        const uploadProgress = document.getElementById('uploadProgress');
        const progressFill = document.getElementById('progressFill');
        const progressText = document.getElementById('progressText');
        const resumeInput = document.getElementById('resumeInput');

        uploadProgress.style.display = 'block';
        progressFill.style.width = '0%';
        progressText.textContent = 'Uploading...';
        resumeInput.disabled = true;

        try {
            // Create FormData for file upload
            const formData = new FormData();
            formData.append('resume', file);

            // Make actual API call to backend
            console.log('🚀 Sending resume to backend...');
            const response = await fetch('/api/resume/upload', {
                method: 'POST',
                body: formData
            });

            console.log('📡 Response status:', response.status, response.statusText);
            const result = await response.json();
            console.log('📝 Response data:', result);

            if (response.ok) {
                // Success
                progressFill.style.width = '100%';
                progressText.textContent = 'Processing complete!';

                setTimeout(() => {
                    uploadProgress.style.display = 'none';
                    console.log('✅ Displaying resume analysis...');
                    this.displayResumeAnalysis(result.data);
                    this.showNotification('Resume uploaded and analyzed successfully!', 'success');

                    // Reload roles after successful upload
                    console.log('🔄 Reloading roles after upload...');
                    this.loadRoles();

                    // Reset upload state and re-enable input
                    this.isUploading = false;
                    resumeInput.disabled = false;
                    resumeInput.value = ''; // Clear the input for next upload
                }, 1000);
            } else {
                // Error
                uploadProgress.style.display = 'none';
                this.showNotification(result.error || 'Upload failed', 'error');
                this.isUploading = false;
                resumeInput.disabled = false;
            }
        } catch (error) {
            console.error('Upload error:', error);
            uploadProgress.style.display = 'none';
            this.showNotification('Network error occurred', 'error');
            this.isUploading = false;
            resumeInput.disabled = false;
        }
    }

    displayResumeAnalysis(analysisData) {
        // Display the actual analysis data from backend
        const resumeAnalysis = document.getElementById('resumeAnalysis');
        const skillsList = document.getElementById('skillsList');
        const experienceInfo = document.getElementById('experienceInfo');
        const suggestedRoles = document.getElementById('suggestedRoles');

        // Show analysis section
        resumeAnalysis.style.display = 'block';

        // Display skills
        if (skillsList && analysisData.skills) {
            skillsList.innerHTML = analysisData.skills.map(skill => 
                `<span class="skill-tag">${skill}</span>`
            ).join('');
        }

        // Display experience
        if (experienceInfo && typeof analysisData.experience_years !== 'undefined') {
            experienceInfo.innerHTML = `
                <div class="experience-badge">
                    <i class="fas fa-briefcase"></i>
                    <span>${analysisData.experience_years} ${analysisData.experience_years === 1 ? 'year' : 'years'} of experience</span>
                </div>
            `;
        }

        // Display suggested roles
        if (suggestedRoles && analysisData.suggested_roles) {
            suggestedRoles.innerHTML = analysisData.suggested_roles.map(role => `
                <div class="role-card">
                    <div class="role-header">
                        <h4>${role.role_name}</h4>
                    </div>
                    <p class="role-description">${role.description || ''}</p>
                </div>
            `).join('');
        }
        
        // Update dashboard stats and refresh roles
        this.loadDashboardStats();
        this.loadRoles();
    }


    // Role Matching
    async loadRoleMatching() {
        const rolesGrid = document.getElementById('rolesGrid');
        rolesGrid.innerHTML = '<div class="loading-spinner"><i class="fas fa-spinner fa-spin"></i><p>Loading roles...</p></div>';

        try {
            // Load actual role matching data from API
            const response = await fetch('/api/resume/analysis');
            const data = await response.json();

            if (response.ok && data.resume && data.resume.suggested_roles && data.resume.suggested_roles.length > 0) {
                // Display matched roles
                const roles = data.resume.suggested_roles;
                console.log('Displaying role matches:', roles); // Debug log
                
                rolesGrid.innerHTML = roles.map(role => `
                    <div class="role-card" style="border: 1px solid #e9ecef; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
                            <h3 style="margin: 0; font-size: 1.3rem; font-weight: 600; color: #2c3e50;">${role.role_name}</h3>
                        </div>
                        <p style="margin: 0 0 1.5rem 0; color: #6c757d; line-height: 1.6; font-size: 0.95rem;">${role.description || 'Analyzes complex data to extract insights and build predictive models using statistical methods.'}</p>
                        <div style="text-align: right;">
                            <button class="btn btn-primary" onclick="dashboard.startInterviewForRole('${role.role_name}')" 
                                    style="background: #667eea; color: white; border: none; padding: 0.75rem 1.5rem; border-radius: 8px; font-weight: 500; cursor: pointer; transition: all 0.3s ease;">
                                Start Interview
                            </button>
                        </div>
                    </div>
                `).join('');
            } else if (response.status === 404) {
                // No resume uploaded yet
                rolesGrid.innerHTML = `
                    <div class="no-data">
                        <i class="fas fa-upload"></i>
                        <h3>No Resume Uploaded</h3>
                        <p>Upload your resume to discover roles that match your skills and experience.</p>
                        <button class="btn btn-primary" onclick="dashboard.switchSection('resume')">
                            Upload Resume Now
                        </button>
                    </div>
                `;
            } else if (data.resume && (!data.resume.suggested_roles || data.resume.suggested_roles.length === 0)) {
                // Resume exists but no roles matched
                rolesGrid.innerHTML = `
                    <div class="no-data">
                        <i class="fas fa-search"></i>
                        <h3>No Roles Found</h3>
                        <p>We couldn't find roles for interviews. Try uploading an updated resume with more detailed skills and experience.</p>
                        <button class="btn btn-primary" onclick="dashboard.switchSection('resume')">
                            Upload New Resume
                        </button>
                    </div>
                `;
            } else {
                // Other error cases
                rolesGrid.innerHTML = `
                    <div class="no-data">
                        <i class="fas fa-info-circle"></i>
                        <h3>No Role Data Available</h3>
                        <p>Unable to load role matching data. Please upload your resume first.</p>
                        <button class="btn btn-primary" onclick="dashboard.switchSection('resume')">
                            Go to Resume Upload
                        </button>
                    </div>
                `;
            }
        } catch (error) {
            console.error('Error loading role matching:', error);
            rolesGrid.innerHTML = `
                <div class="no-data error">
                    <i class="fas fa-exclamation-triangle"></i>
                    <h3>Error Loading Roles</h3>
                    <p>Unable to load role matching data. Please try again or check your connection.</p>
                    <div style="margin-top: 1rem;">
                        <button class="btn btn-secondary" onclick="dashboard.loadRoleMatching()">
                            Retry
                        </button>
                        <button class="btn btn-primary" onclick="dashboard.switchSection('resume')" style="margin-left: 0.5rem;">
                            Upload Resume
                        </button>
                    </div>
                </div>
            `;
        }
    }

    selectRoleForInterview(roleId, roleName) {
        this.switchSection('interview');
        const roleSelect = document.getElementById('roleSelect');
        roleSelect.innerHTML = `<option value="${roleId}" selected>${roleName}</option>`;
    }

    startInterviewForRole(roleName) {
        // Switch to interview section and pre-select the role
        this.switchSection('interview');
        const roleSelect = document.getElementById('roleSelect');
        
        // Find if the role exists in the dropdown, if not add it
        const existingOption = Array.from(roleSelect.options).find(option => option.text === roleName);
        
        if (existingOption) {
            existingOption.selected = true;
        } else {
            // Add the role to the dropdown and select it
            const newOption = new Option(roleName, roleName, true, true);
            roleSelect.appendChild(newOption);
        }
        
        this.showNotification(`Ready to start interview for ${roleName}`, 'success');
    }

    viewRoleDetails(roleId) {
        this.showNotification('Role details feature coming soon!', 'info');
    }

    filterRoles() {
        this.showNotification('Role filtering applied!', 'success');
        this.loadRoleMatching();
    }

    // Show prompt to upload resume
    showResumeUploadPrompt() {
        const interviewSetup = document.getElementById('interviewSetup');
        
        // Check if prompt already exists
        if (document.getElementById('resumeUploadPrompt')) {
            return;
        }
        
        const promptDiv = document.createElement('div');
        promptDiv.id = 'resumeUploadPrompt';
        promptDiv.style.cssText = `
            background: #f8f9ff;
            border: 2px solid #667eea;
            border-radius: 8px;
            padding: 1.5rem;
            margin: 1rem 0;
            text-align: center;
        `;
        
        promptDiv.innerHTML = `
            <div style="color: #667eea; margin-bottom: 1rem;">
                <i class="fas fa-upload" style="font-size: 2rem;"></i>
            </div>
            <h3 style="color: #667eea; margin: 0 0 0.5rem 0;">Resume Required</h3>
            <p style="margin: 0 0 1rem 0; color: #666;">
                Please upload your resume first to get personalized interview questions 
                matching your skills and experience.
            </p>
            <button class="action-btn primary" onclick="dashboard.switchSection('resume')" 
                    style="background: #667eea; color: white; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; cursor: pointer;">
                <i class="fas fa-file-upload"></i> Upload Resume Now
            </button>
        `;
        
        interviewSetup.insertBefore(promptDiv, interviewSetup.firstChild);
    }
    
    // Load resume-matched roles for interview
    async loadRoles() {
        try {
            // First, check if user has uploaded a resume
            const resumeResponse = await fetch('/api/resume/analysis');
            
            if (resumeResponse.status === 404) {
                // No resume uploaded - show upload prompt
                this.showResumeUploadPrompt();
                
                // Disable role selection
                const roleSelect = document.getElementById('roleSelect');
                roleSelect.innerHTML = '<option value="">Upload resume first...</option>';
                roleSelect.disabled = true;
                return;
            }
            
            if (!resumeResponse.ok) {
                throw new Error('Failed to fetch resume analysis');
            }
            
            const resumeData = await resumeResponse.json();
            
            if (resumeData.resume && resumeData.resume.suggested_roles && resumeData.resume.suggested_roles.length > 0) {
                // Show only resume-matched roles
                const roleSelect = document.getElementById('roleSelect');
                roleSelect.disabled = false;
                
                const options = resumeData.resume.suggested_roles.map(role => 
                    `<option value="${role.role_name}">${role.role_name}</option>`
                ).join('');
                
                roleSelect.innerHTML = '<option value="">Choose a role...</option>' + options;
                
                // Remove any existing upload prompt
                const existingPrompt = document.getElementById('resumeUploadPrompt');
                if (existingPrompt) {
                    existingPrompt.remove();
                }
                
                
            } else {
                // Resume exists but no role matches found
                this.showResumeNoMatchesMessage();
                const roleSelect = document.getElementById('roleSelect');
                roleSelect.innerHTML = '<option value="">No roles available</option>';
                roleSelect.disabled = true;
            }
            
        } catch (error) {
            console.error('Error loading roles:', error);
            
            // Fallback - try to load all available roles from backend
            try {
                const response = await fetch('/api/live-interview/available-roles');
                const data = await response.json();
                
                if (data.success && data.roles) {
                    const roleSelect = document.getElementById('roleSelect');
                    roleSelect.disabled = false;
                    roleSelect.innerHTML = '<option value="">Choose a role...</option>' + 
                        data.roles.map(role => `<option value="${role.role_name}">${role.role_name}</option>`).join('');
                    
                    this.showNotification('Showing all available roles (resume analysis failed)', 'warning');
                } else {
                    this.loadDefaultRoles();
                }
            } catch (fallbackError) {
                console.error('Fallback role loading failed:', fallbackError);
                this.loadDefaultRoles();
            }
        }
    }
    
    // Show message when resume exists but no role matches
    showResumeNoMatchesMessage() {
        const interviewSetup = document.getElementById('interviewSetup');
        
        // Remove existing prompts
        const existingPrompt = document.getElementById('resumeUploadPrompt');
        if (existingPrompt) {
            existingPrompt.remove();
        }
        
        const noMatchDiv = document.createElement('div');
        noMatchDiv.id = 'resumeNoMatchPrompt';
        noMatchDiv.style.cssText = `
            background: #fff3cd;
            border: 2px solid #ffc107;
            border-radius: 8px;
            padding: 1.5rem;
            margin: 1rem 0;
            text-align: center;
        `;
        
        noMatchDiv.innerHTML = `
            <div style="color: #856404; margin-bottom: 1rem;">
                <i class="fas fa-exclamation-triangle" style="font-size: 2rem;"></i>
            </div>
            <h3 style="color: #856404; margin: 0 0 0.5rem 0;">No Roles Found</h3>
            <p style="margin: 0 0 1rem 0; color: #856404;">
                We couldn't find interview questions for your resume. 
                Try uploading an updated resume with more detailed skills and experience.
            </p>
            <button class="action-btn secondary" onclick="dashboard.switchSection('resume')" 
                    style="background: #ffc107; color: #856404; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; cursor: pointer;">
                <i class="fas fa-file-upload"></i> Upload Updated Resume
            </button>
        `;
        
        interviewSetup.insertBefore(noMatchDiv, interviewSetup.firstChild);
    }
    
    // Load default roles as fallback
    async loadDefaultRoles() {
        try {
            const response = await fetch('/api/questions/roles');
            if (response.ok) {
                const data = await response.json();

                if (data.roles && data.roles.length > 0) {
                    const roleSelect = document.getElementById('roleSelect');
                    roleSelect.disabled = false;
                    roleSelect.innerHTML = '<option value="">Choose a role...</option>' +
                        data.roles.map(role => `<option value="${role.role_name}">${role.role_name}</option>`).join('');

                    this.showNotification('Using all available roles (resume analysis unavailable)', 'info');
                    return;
                }
            }
        } catch (error) {
            console.error('Error loading roles from database:', error);
        }

        // Fallback to hardcoded roles if database fails
        const roleSelect = document.getElementById('roleSelect');
        roleSelect.disabled = false;
        roleSelect.innerHTML = `
            <option value="">Choose a role...</option>
            <option value="Frontend Developer">Frontend Developer</option>
            <option value="Backend Developer">Backend Developer</option>
            <option value="Full Stack Developer">Full Stack Developer</option>
            <option value="Data Scientist">Data Scientist</option>
        `;
        this.showNotification('Using default roles (resume analysis unavailable)', 'info');
    }

    // Interview Functionality
    setupInterviewHandlers() {
        // Radio button styling
        document.querySelectorAll('input[name="difficulty"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                document.querySelectorAll('.difficulty-badge').forEach(badge => {
                    badge.classList.remove('selected');
                });
                e.target.nextElementSibling.classList.add('selected');
            });
        });
        
        // Live interview functionality
        this.setupLiveInterviewHandlers();
    }
    
    setupLiveInterviewHandlers() {
        // Initialize live interview variables
        this.currentSession = null;
        this.videoStream = null;
        this.mediaRecorder = null;
        this.recordedChunks = [];
        this.currentQuestionIndex = 0;
        this.isRecording = false;
        this.questionStartTime = null;
        this.nextButtonTimer = null;
        this.tabSwitchCount = 0;
        this.interviewActive = false;
    }

    async startInterview() {
        const roleSelect = document.getElementById('roleSelect');
        const interviewDuration = document.getElementById('interviewDuration');

        if (!roleSelect.value) {
            this.showNotification('Please select a role first.', 'error');
            return;
        }

        try {
            // Test camera access first
            await this.testCameraAccess();
            
            // Load questions based on duration instead of count
            const duration = parseInt(interviewDuration.value);
            await this.loadInterviewQuestions(roleSelect.value, 'intermediate', duration);

            // Create a real database session using the backend API
            console.log(`🚀 Creating real interview session for role: ${roleSelect.options[roleSelect.selectedIndex].text}`);

            let realSessionCreated = false;
            let backendSession = null;

            try {
                const sessionResponse = await fetch('/api/live-interview/start-session', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        role: roleSelect.options[roleSelect.selectedIndex].text,
                        duration_minutes: duration
                    })
                });

                if (sessionResponse.ok) {
                    backendSession = await sessionResponse.json();
                    console.log(`✅ Created backend session:`, backendSession);
                    realSessionCreated = true;
                } else {
                    console.warn(`⚠️ Backend session creation failed (${sessionResponse.status}), using frontend session`);
                }
            } catch (error) {
                console.warn(`⚠️ Backend session creation error:`, error);
            }

            if (realSessionCreated && backendSession) {
                // Use real backend session
                this.currentSession = {
                    role: backendSession.role,
                    duration_minutes: backendSession.duration_minutes,
                    total_questions: Math.max(backendSession.total_questions, this.currentQuestions.length),
                    session_id: backendSession.session_id,
                    first_question: backendSession.first_question,
                    backend_managed: true
                };
                console.log(`🎯 Using backend session: ${this.currentSession.session_id}`);
            } else {
                // Fallback to local session
                this.currentSession = {
                    role: roleSelect.options[roleSelect.selectedIndex].text,
                    duration_minutes: duration,
                    total_questions: this.currentQuestions.length,
                    session_id: 'local_' + Date.now(),
                    backend_managed: false
                };
                console.log(`🎯 Using local session: ${this.currentSession.session_id}`);
            }

            console.log(`📝 Interview ready with ${this.currentQuestions.length} questions`);

            // Initialize interview UI - choose flow based on session type
            if (this.currentSession.backend_managed) {
                console.log(`🔥 Using LIVE interview flow for backend session`);
                await this.initializeLiveInterview();
            } else {
                console.log(`📝 Using LOCAL interview flow for frontend session`);
                await this.initializeLocalInterview();
            }

            // Start interview monitoring
            this.startInterviewMonitoring();

        } catch (error) {
            console.error('Error starting interview:', error);

            // Check if it's a "no questions found" error
            if (error.message && error.message.includes('No matching questions found')) {
                this.showNotification(error.message, 'error');
            } else {
                this.showNotification('Failed to start interview. Please try again.', 'error');
            }
        }
    }

    async testCameraAccess() {
        try {
            // Check if getUserMedia is supported
            if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                throw new Error('Your browser does not support camera and microphone access. Please use a modern browser like Chrome, Firefox, or Safari.');
            }

            // Check if HTTPS is being used (required for camera access in many browsers)
            if (location.protocol !== 'https:' && location.hostname !== 'localhost' && location.hostname !== '127.0.0.1') {
                console.warn('Warning: Camera access may not work on HTTP connections. Consider using HTTPS.');
            }

            // Request camera and microphone permissions
            console.log('Requesting camera and microphone access...');
            const stream = await navigator.mediaDevices.getUserMedia({ 
                video: { 
                    width: { ideal: 1280 }, 
                    height: { ideal: 720 },
                    facingMode: 'user'
                }, 
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true
                }
            });
            
            console.log('✅ Camera and microphone access granted');
            stream.getTracks().forEach(track => track.stop()); // Stop test stream
            
            this.showNotification('Camera and microphone access granted!', 'success');
            return true;
            
        } catch (error) {
            console.error('Camera access error:', error);
            
            let errorMessage = 'Camera and microphone access is required for interviews. ';
            
            if (error.name === 'NotAllowedError') {
                errorMessage += 'Please click "Allow" when prompted for camera and microphone access, or check your browser settings.';
            } else if (error.name === 'NotFoundError') {
                errorMessage += 'No camera or microphone found. Please connect a camera and microphone to your device.';
            } else if (error.name === 'NotSupportedError') {
                errorMessage += 'Your browser does not support camera access. Please use Chrome, Firefox, or Safari.';
            } else if (error.name === 'NotReadableError') {
                errorMessage += 'Camera or microphone is already in use by another application. Please close other applications and try again.';
            } else {
                errorMessage += `Error: ${error.message}`;
            }
            
            this.showNotification(errorMessage, 'error');
            throw new Error(errorMessage);
        }
    }

    async initializeLocalInterview() {
        // Hide setup, show interview UI
        document.getElementById('interviewSetup').style.display = 'none';
        document.getElementById('interviewSession').style.display = 'block';

        // Set interview info
        document.getElementById('currentRole').textContent = this.currentSession.role;

        // Setup video elements
        await this.setupVideoCapture();
        
        // Initialize recording variables
        this.currentQuestionIndex = 0;
        this.recordedResponses = [];
        this.interviewStartTime = new Date();
        this.interviewEndTime = null;
        
        // Enable interview mode security
        this.enableInterviewMode();
        
        // Show first question
        this.showCurrentLocalQuestion();
        
        // Start continuous recording immediately
        await this.startContinuousRecording();
    }

    async initializeLiveInterview() {
        // Hide setup, show live interview UI
        document.getElementById('interviewSetup').style.display = 'none';
        document.getElementById('interviewSession').style.display = 'block';

        // Set interview info
        document.getElementById('currentRole').textContent = this.currentSession.role;

        // Setup video elements
        await this.setupVideoCapture();

        // Initialize recording variables for live interview
        this.currentQuestionIndex = 0;
        this.recordedResponses = [];
        this.currentQuestionStartTime = new Date();
        
        // Start automatic continuous recording for live interviews
        await this.startLiveInterviewRecording();

        // Setup live interview button (no recording states)
        this.setupLiveInterviewButtons();

        // Show first question
        this.showCurrentQuestion();

        this.interviewStartTime = new Date();
        this.interviewEndTime = null;
    }
    
    async startLiveInterviewRecording() {
        try {
            if (!this.videoStream) {
                console.error('❌ Cannot start live interview recording: video stream not available');
                return;
            }

            // Ensure any existing recorder is stopped and cleaned up
            if (this.mediaRecorder && this.isRecording) {
                console.log('⚠️ Stopping existing recorder before starting new one...');
                try {
                    if (this.mediaRecorder.state !== 'inactive') {
                        this.mediaRecorder.stop();
                    }
                } catch (e) {
                    console.warn('Error stopping existing recorder:', e);
                }
                this.mediaRecorder = null;
                this.isRecording = false;
                
                // Wait a moment for the recorder to fully stop
                await new Promise(resolve => setTimeout(resolve, 100));
            }

            console.log('🔴 Starting live interview recording for current question...');
            
            // Initialize MediaRecorder for continuous recording with fallback codecs
            this.recordedChunks = [];

            // Try different codec combinations for better compatibility
            let mimeType = 'video/webm;codecs=vp9,opus';
            if (!MediaRecorder.isTypeSupported(mimeType)) {
                console.log('🔧 VP9 not supported, trying VP8...');
                mimeType = 'video/webm;codecs=vp8,opus';
                if (!MediaRecorder.isTypeSupported(mimeType)) {
                    console.log('🔧 VP8 not supported, trying H264...');
                    mimeType = 'video/webm;codecs=h264,opus';
                    if (!MediaRecorder.isTypeSupported(mimeType)) {
                        console.log('🔧 Using default codec');
                        mimeType = 'video/webm';
                    }
                }
            }

            console.log(`🎥 Using MIME type: ${mimeType}`);

            this.mediaRecorder = new MediaRecorder(this.videoStream, {
                mimeType: mimeType,
                videoBitsPerSecond: 2500000,  // 2.5 Mbps for good quality
                audioBitsPerSecond: 128000    // 128 kbps for audio
            });

            this.mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    this.recordedChunks.push(event.data);
                }
            };

            // Start recording with timeslice to get data chunks periodically
            this.mediaRecorder.start(1000); // Collect data every second
            this.isRecording = true;
            this.recordingStartTime = new Date();
            
            console.log('✅ Live interview recording started automatically');
            
        } catch (error) {
            console.error('❌ Error starting live interview recording:', error);
            // Try to recover by resetting state
            this.mediaRecorder = null;
            this.isRecording = false;
        }
    }
    
    async stopCurrentQuestionRecording() {
        if (!this.mediaRecorder || !this.isRecording) {
            console.log('⚠️ No active recording to stop');
            return null;
        }

        console.log('🛑 Stopping current question recording...');
        
        return new Promise((resolve) => {
            // Store the current chunks and recorder before stopping
            const currentChunks = [...this.recordedChunks];
            const currentRecorder = this.mediaRecorder;
            const questionStartTime = this.recordingStartTime;
            
            // Check recorder state
            if (currentRecorder.state === 'inactive') {
                console.log('⚠️ Recorder already stopped');
                resolve(null);
                return;
            }
            
            // Set up the stop handler
            const stopHandler = () => {
                console.log('🎥 Processing live interview recording...');
                
                // Remove the handler to prevent multiple calls
                currentRecorder.onstop = null;
                
                if (currentChunks.length === 0) {
                    console.log('⚠️ No recording data available');
                    resolve(null);
                    return;
                }
                
                // Create blob from recorded chunks
                const recordedBlob = new Blob(currentChunks, { type: 'video/webm' });
                
                // Calculate duration
                const recordingDuration = questionStartTime ? 
                    Date.now() - questionStartTime.getTime() : 0;
                
                // Store the recorded response
                if (!this.recordedResponses) {
                    this.recordedResponses = [];
                }
                
                const recordedResponse = {
                    questionIndex: this.currentQuestionIndex,
                    questionText: this.getCurrentQuestionText(),
                    recordingBlob: recordedBlob,
                    timestamp: new Date(),
                    duration: recordingDuration
                };
                
                this.recordedResponses.push(recordedResponse);
                console.log(`✅ Live interview response recorded for question ${this.currentQuestionIndex + 1}`);
                
                // Reset chunks for next question
                this.recordedChunks = [];
                
                resolve(recordedResponse);
            };
            
            currentRecorder.onstop = stopHandler;
            
            try {
                // Stop the current recording
                if (currentRecorder.state === 'recording') {
                    currentRecorder.stop();
                }
                this.isRecording = false;
                this.mediaRecorder = null; // Clear reference so we can create a new one
            } catch (error) {
                console.error('Error stopping recorder:', error);
                // Still try to resolve with what we have
                setTimeout(() => {
                    if (currentRecorder.state === 'inactive') {
                        stopHandler();
                    } else {
                        resolve(null);
                    }
                }, 100);
            }
        });
    }

    setupLiveInterviewButtons() {
        const nextBtn = document.getElementById('nextBtn');

        if (nextBtn) {
            // For live interviews, always show appropriate next action (NO recording states)
            if (this.currentQuestionIndex === this.currentSession.total_questions - 1) {
                nextBtn.textContent = 'Finish Interview';
                nextBtn.onclick = () => this.completeInterview();
            } else {
                nextBtn.textContent = 'Next Question';
                nextBtn.onclick = () => this.nextQuestion();
            }
            nextBtn.className = 'action-btn primary';
            nextBtn.disabled = false;
            nextBtn.style.opacity = '1';

            // Ensure no recording indicator shows
            this.hideRecordingIndicator();
        }
    }

    async setupVideoCapture() {
        try {
            // Get user media
            this.videoStream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    facingMode: 'user'
                },
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    sampleRate: 44100
                }
            });

            // Create video element if it doesn't exist (Google Meet/Zoom style)
            let videoElement = document.getElementById('interviewVideo');
            if (!videoElement) {
                videoElement = document.createElement('video');
                videoElement.id = 'interviewVideo';
                videoElement.style.cssText = `
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    width: 240px;
                    height: 180px;
                    border: 3px solid #667eea;
                    border-radius: 12px;
                    background: #000;
                    z-index: 1000;
                    box-shadow: 0 8px 25px rgba(0,0,0,0.3);
                    cursor: pointer;
                    transition: all 0.3s ease;
                    transform: scaleX(-1);
                `;
                videoElement.muted = true; // Prevent feedback
                videoElement.autoplay = true;
                
                // Add hover effects
                videoElement.addEventListener('mouseenter', () => {
                    videoElement.style.transform = 'scaleX(-1) scale(1.05)';
                    videoElement.style.boxShadow = '0 12px 35px rgba(0,0,0,0.4)';
                });
                
                videoElement.addEventListener('mouseleave', () => {
                    videoElement.style.transform = 'scaleX(-1) scale(1)';
                    videoElement.style.boxShadow = '0 8px 25px rgba(0,0,0,0.3)';
                });
                
                // Add click to toggle size
                videoElement.addEventListener('click', () => this.toggleVideoSize());
                
                // Add to document body (floating)
                document.body.appendChild(videoElement);
                
                // Add video controls overlay
                this.createVideoControlsOverlay();
            }

            videoElement.srcObject = this.videoStream;
            
            // this.showNotification('Camera and microphone connected successfully', 'success');

        } catch (error) {
            console.error('Error setting up video capture:', error);
            this.showNotification('Failed to access camera/microphone', 'error');
            throw error;
        }
    }

    async loadInterviewQuestions(roleId, difficulty, duration) {
        console.log(`🔍 loadInterviewQuestions called with roleId: "${roleId}", difficulty: "${difficulty}", duration: ${duration}`);

        try {
            // First get the role ID from the database
            console.log(`📞 Fetching roles from API...`);
            const rolesResponse = await fetch('/api/questions/roles');
            if (!rolesResponse.ok) {
                throw new Error('Failed to fetch roles');
            }

            const rolesData = await rolesResponse.json();
            console.log(`📋 Found ${rolesData.roles.length} roles from API`);
            const role = rolesData.roles.find(r => r.role_name === roleId);

            if (!role) {
                console.error(`❌ Role "${roleId}" not found in roles list:`, rolesData.roles.map(r => r.role_name));
                throw new Error(`Role ${roleId} not found`);
            }

            console.log(`✅ Found role: ${role.role_name} (ID: ${role.id})`);

            // Load questions from database API
            const requestBody = {
                role_id: role.id,
                difficulty: difficulty || 'intermediate',
                limit: 50 // Get more questions for time-based interviews
            };
            console.log(`📞 Fetching questions with body:`, requestBody);

            const response = await fetch('/api/questions/by-role', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestBody)
            });

            if (!response.ok) {
                console.error(`❌ Questions API returned status: ${response.status}`);
                throw new Error('Failed to load questions from database');
            }

            const data = await response.json();
            console.log(`📊 Questions API response:`, data);
            this.currentQuestions = data.questions || [];

            console.log(`✅ Loaded ${this.currentQuestions.length} questions from database for ${roleId}`);

            // Check if we actually got questions from the database
            if (this.currentQuestions.length === 0) {
                throw new Error(`No questions found in database for role: ${roleId}`);
            }

        } catch (error) {
            console.error('Error loading questions from database:', error);

            // Try fallback questions
            const fallbackQuestions = this.getQuestionsByRole(roleId);

            if (fallbackQuestions && fallbackQuestions.length > 0) {
                this.currentQuestions = fallbackQuestions;
                console.log(`⚠️ Using fallback questions: ${this.currentQuestions.length} questions`);
            } else {
                // No questions available anywhere - throw error to be handled by caller
                throw new Error(`No matching questions found for role: ${roleId}. Please select a different role or contact administrator to add questions for this role.`);
            }
        }
    }

    getQuestionsByRole(roleId) {
        const questionSets = {
            'Backend Developer': [
                {
                    id: 1,
                    question: "What is the difference between SQL and NoSQL databases?",
                    answer: "SQL databases are relational, use structured schemas, and support ACID transactions. NoSQL databases are non-relational, have flexible schemas, and are designed for horizontal scaling. SQL is better for complex queries and transactions, while NoSQL excels at handling large volumes of unstructured data."
                },
                {
                    id: 2,
                    question: "Explain the concept of database indexing and its impact on performance.",
                    answer: "Database indexing creates data structures that improve query performance by providing faster data retrieval paths. Indexes speed up SELECT operations but slow down INSERT, UPDATE, and DELETE operations. They consume additional storage space but can dramatically reduce query execution time for large datasets."
                },
                {
                    id: 3,
                    question: "What are RESTful APIs and what are the key principles?",
                    answer: "REST (Representational State Transfer) is an architectural style for web services. Key principles include: stateless communication, uniform interface using HTTP methods (GET, POST, PUT, DELETE), resource-based URLs, representation through JSON/XML, and layered system architecture."
                },
                {
                    id: 4,
                    question: "How do you handle authentication and authorization in web applications?",
                    answer: "Authentication verifies user identity using methods like JWT tokens, sessions, or OAuth. Authorization determines what authenticated users can access using role-based access control (RBAC), permissions, or access control lists. Security measures include password hashing, token expiration, and HTTPS encryption."
                },
                {
                    id: 5,
                    question: "Explain the difference between monolithic and microservices architecture.",
                    answer: "Monolithic architecture builds applications as single deployable units, while microservices break applications into small, independent services. Microservices offer better scalability and technology diversity but introduce complexity in communication, data consistency, and deployment management."
                },
                {
                    id: 6,
                    question: "What is caching and how would you implement it in a web application?",
                    answer: "Caching stores frequently accessed data in memory for faster retrieval. Implementation strategies include browser caching, CDNs, application-level caching (Redis, Memcached), and database query caching. Cache invalidation strategies include TTL expiration, write-through, and cache-aside patterns."
                },
                {
                    id: 7,
                    question: "How do you ensure data consistency in distributed systems?",
                    answer: "Data consistency in distributed systems can be achieved through ACID transactions, eventual consistency models, distributed consensus algorithms (Raft, Paxos), two-phase commit protocols, and saga patterns. Trade-offs exist between consistency, availability, and partition tolerance (CAP theorem)."
                },
                {
                    id: 8,
                    question: "What are design patterns and can you explain a few commonly used ones?",
                    answer: "Design patterns are reusable solutions to common programming problems. Common patterns include: Singleton (single instance), Factory (object creation), Observer (event handling), Strategy (algorithm selection), and Repository (data access abstraction). They improve code maintainability and reusability."
                },
                {
                    id: 9,
                    question: "How do you handle errors and exceptions in backend applications?",
                    answer: "Error handling involves try-catch blocks, custom exception classes, logging mechanisms, and graceful degradation. Best practices include specific error types, meaningful error messages, proper HTTP status codes, centralized error handling middleware, and monitoring/alerting systems."
                },
                {
                    id: 10,
                    question: "What is load balancing and what are different load balancing strategies?",
                    answer: "Load balancing distributes incoming requests across multiple servers to ensure high availability and performance. Strategies include round-robin, weighted round-robin, least connections, IP hash, and geographic routing. Load balancers can be hardware-based, software-based, or cloud-managed."
                },
                {
                    id: 11,
                    question: "Explain database transactions and ACID properties.",
                    answer: "Database transactions are units of work that maintain data integrity. ACID properties ensure: Atomicity (all-or-nothing execution), Consistency (valid state transitions), Isolation (concurrent transaction separation), and Durability (permanent change persistence). These properties guarantee reliable database operations."
                },
                {
                    id: 12,
                    question: "How do you optimize database queries for better performance?",
                    answer: "Query optimization includes: creating appropriate indexes, avoiding N+1 queries, using query profiling tools, optimizing JOIN operations, implementing connection pooling, denormalizing when necessary, and using database-specific optimization features like query hints and execution plans."
                },
                {
                    id: 13,
                    question: "What is API rate limiting and how would you implement it?",
                    answer: "API rate limiting controls the number of requests a client can make within a time period. Implementation strategies include token bucket, sliding window, and fixed window algorithms. Can be implemented using Redis counters, API gateways, or middleware with headers like X-RateLimit-Limit and X-RateLimit-Remaining."
                },
                {
                    id: 14,
                    question: "How do you secure backend APIs from common vulnerabilities?",
                    answer: "API security measures include: input validation and sanitization, SQL injection prevention through parameterized queries, XSS protection, CSRF tokens, proper authentication/authorization, HTTPS encryption, rate limiting, and following OWASP security guidelines."
                },
                {
                    id: 15,
                    question: "What are message queues and when would you use them?",
                    answer: "Message queues enable asynchronous communication between services by storing messages until they're processed. Use cases include decoupling services, handling traffic spikes, implementing task queues, and ensuring reliable message delivery. Popular solutions include RabbitMQ, Apache Kafka, and cloud-based queues."
                }
            ],
            'Frontend Developer': [
                {
                    id: 1,
                    question: "What is the difference between let, const, and var in JavaScript?",
                    answer: "let and const are block-scoped and were introduced in ES6, while var is function-scoped. const cannot be reassigned after declaration, but let can be. var declarations are hoisted and initialized with undefined, while let and const are hoisted but not initialized."
                },
                {
                    id: 2,
                    question: "Explain the concept of closures in JavaScript.",
                    answer: "A closure is formed when a function is defined inside another function and has access to the outer function's variables. The inner function retains access to these variables even after the outer function has finished executing. This creates a 'closed-over' environment."
                },
                {
                    id: 3,
                    question: "What is the virtual DOM in React and why is it useful?",
                    answer: "The virtual DOM is a JavaScript representation of the actual DOM. React uses it to optimize rendering by comparing (diffing) the new virtual DOM with the previous version and only updating the parts that have changed. This makes updates more efficient than directly manipulating the DOM."
                },
                {
                    id: 4,
                    question: "How does event delegation work in JavaScript?",
                    answer: "Event delegation leverages event bubbling to handle events at a higher level in the DOM than the element on which the event originated. Instead of attaching event listeners to each child element, you attach a single listener to a parent element and determine which child triggered the event."
                },
                {
                    id: 5,
                    question: "What are the differences between == and === in JavaScript?",
                    answer: "== performs type coercion and compares values after converting them to the same type, while === (strict equality) compares both value and type without any conversion. === is generally preferred as it's more predictable and avoids unexpected type conversions."
                },
                {
                    id: 6,
                    question: "What is responsive web design and how do you implement it?",
                    answer: "Responsive web design creates websites that adapt to different screen sizes and devices. Implementation includes flexible grid layouts, media queries, relative units (em, rem, %), flexible images, and mobile-first design approaches. CSS frameworks like Bootstrap can help streamline the process."
                },
                {
                    id: 7,
                    question: "Explain the concept of hoisting in JavaScript.",
                    answer: "Hoisting is JavaScript's behavior of moving variable and function declarations to the top of their scope during compilation. Variables declared with var are hoisted and initialized with undefined, while let and const are hoisted but not initialized, creating a temporal dead zone."
                },
                {
                    id: 8,
                    question: "What is the event loop in JavaScript?",
                    answer: "The event loop is the mechanism that handles asynchronous operations in JavaScript. It continuously checks the call stack and task queue, moving tasks from the queue to the stack when the stack is empty, enabling non-blocking execution of asynchronous code."
                },
                {
                    id: 9,
                    question: "How do you optimize web page performance?",
                    answer: "Web performance optimization includes: minimizing HTTP requests, optimizing images, using CSS/JavaScript minification, implementing caching strategies, using CDNs, reducing server response time, optimizing critical rendering path, and implementing lazy loading for images and content."
                },
                {
                    id: 10,
                    question: "What are JavaScript promises and how do they work?",
                    answer: "Promises represent eventual completion or failure of asynchronous operations. They have three states: pending, fulfilled, or rejected. Promises can be chained using .then() and .catch(), and can be used with async/await for cleaner asynchronous code."
                },
                {
                    id: 11,
                    question: "Explain CSS Flexbox and CSS Grid layout systems.",
                    answer: "Flexbox is designed for one-dimensional layouts (rows or columns) with features like flexible item sizing, alignment, and space distribution. CSS Grid is for two-dimensional layouts with explicit row and column definitions. Both provide powerful responsive layout capabilities."
                },
                {
                    id: 12,
                    question: "What are React hooks and how do they change component development?",
                    answer: "React hooks are functions that let you use state and lifecycle features in functional components. Common hooks include useState, useEffect, and useContext. They eliminate the need for class components in most cases and make component logic more reusable."
                },
                {
                    id: 13,
                    question: "How does browser caching work and how can you control it?",
                    answer: "Browser caching stores web resources locally to improve load times. Control mechanisms include HTTP headers (Cache-Control, Expires, ETag), versioning strategies, and service workers. Proper cache strategies balance performance with content freshness."
                },
                {
                    id: 14,
                    question: "What is webpack and how does it help in modern web development?",
                    answer: "Webpack is a module bundler that packages JavaScript modules and assets for web applications. It provides features like code splitting, hot module replacement, asset optimization, and plugin ecosystem. It enables modern development practices like ES6 modules and component-based architecture."
                },
                {
                    id: 15,
                    question: "How do you ensure web accessibility in your applications?",
                    answer: "Web accessibility ensures applications are usable by people with disabilities. Best practices include semantic HTML, proper ARIA attributes, keyboard navigation support, sufficient color contrast, alt text for images, and testing with screen readers."
                }
            ],
            'data-scientist': [
                {
                    id: 1,
                    question: "Explain the difference between supervised and unsupervised learning.",
                    answer: "Supervised learning uses labeled training data to learn a mapping between inputs and outputs (classification/regression). Unsupervised learning finds patterns in data without labeled examples (clustering, dimensionality reduction). Semi-supervised learning combines both approaches."
                },
                {
                    id: 2,
                    question: "What is overfitting and how do you prevent it?",
                    answer: "Overfitting occurs when a model learns training data too well, including noise, resulting in poor generalization to new data. Prevention techniques include cross-validation, regularization (L1/L2), dropout, early stopping, data augmentation, and using simpler models with fewer parameters."
                },
                {
                    id: 3,
                    question: "How do you handle missing data in a dataset?",
                    answer: "Missing data can be handled by: deletion (listwise/pairwise), imputation (mean, median, mode, forward fill, backward fill), advanced imputation (KNN, regression), or using algorithms that handle missing values natively. Choice depends on missingness pattern and amount."
                },
                {
                    id: 4,
                    question: "Explain the bias-variance tradeoff in machine learning.",
                    answer: "Bias is error from oversimplified assumptions, variance is error from sensitivity to training data variations. High bias leads to underfitting, high variance to overfitting. Optimal models balance both to minimize total error. Techniques like ensemble methods help manage this tradeoff."
                },
                {
                    id: 5,
                    question: "What are the assumptions of linear regression?",
                    answer: "Linear regression assumes: linearity (relationship between variables is linear), independence of errors, homoscedasticity (constant variance of errors), normality of errors, and no multicollinearity between predictors. Violations can be diagnosed and addressed through various techniques."
                },
                {
                    id: 6,
                    question: "How do you evaluate the performance of a classification model?",
                    answer: "Classification metrics include accuracy, precision, recall, F1-score, ROC-AUC, confusion matrix, and classification report. Choice depends on problem requirements: precision for minimizing false positives, recall for minimizing false negatives, F1-score for balanced measure."
                },
                {
                    id: 7,
                    question: "What is feature engineering and why is it important?",
                    answer: "Feature engineering involves creating, transforming, and selecting features to improve model performance. Techniques include normalization, encoding categorical variables, creating interaction terms, polynomial features, and dimensionality reduction. Good features are often more important than complex algorithms."
                },
                {
                    id: 8,
                    question: "Explain the concept of cross-validation.",
                    answer: "Cross-validation evaluates model performance by splitting data into multiple train-test sets. K-fold CV divides data into k subsets, training on k-1 and testing on 1, repeated k times. It provides more robust performance estimates and helps detect overfitting."
                },
                {
                    id: 9,
                    question: "What is the Central Limit Theorem and why is it important?",
                    answer: "The Central Limit Theorem states that the distribution of sample means approaches normal distribution as sample size increases, regardless of the original distribution. It's fundamental to statistical inference, confidence intervals, and hypothesis testing in data analysis."
                },
                {
                    id: 10,
                    question: "How do you choose between different machine learning algorithms?",
                    answer: "Algorithm selection depends on: data size and type, problem type (classification/regression), interpretability requirements, performance needs, training time constraints, and data characteristics. Start with simple models, then increase complexity if needed, using cross-validation for comparison."
                },
                {
                    id: 11,
                    question: "What is regularization and when would you use it?",
                    answer: "Regularization adds penalty terms to loss functions to prevent overfitting. L1 (Lasso) promotes sparsity by setting coefficients to zero, L2 (Ridge) shrinks coefficients toward zero. Use when model is overfitting, when you have many features, or want feature selection."
                },
                {
                    id: 12,
                    question: "Explain the concept of ensemble methods.",
                    answer: "Ensemble methods combine multiple models to improve performance. Bagging (Random Forest) reduces variance by training models on different data subsets. Boosting (AdaBoost, XGBoost) reduces bias by sequentially training models to correct previous errors. Voting combines predictions from different algorithms."
                },
                {
                    id: 13,
                    question: "How do you handle imbalanced datasets?",
                    answer: "Techniques for imbalanced data include: resampling (oversampling minority class, undersampling majority class), SMOTE for synthetic examples, cost-sensitive learning, ensemble methods, and different evaluation metrics (precision, recall, F1-score, AUC) rather than accuracy."
                },
                {
                    id: 14,
                    question: "What is A/B testing and how do you analyze its results?",
                    answer: "A/B testing compares two versions by randomly assigning users to control/treatment groups. Analysis involves calculating statistical significance using t-tests or chi-square tests, determining effect size, calculating confidence intervals, and ensuring sufficient sample size and power."
                },
                {
                    id: 15,
                    question: "How do you ensure reproducibility in data science projects?",
                    answer: "Reproducibility practices include: version control for code and data, virtual environments for dependencies, random seed setting, documented preprocessing steps, automated pipelines, containerization (Docker), and comprehensive documentation of methodology and assumptions."
                }
            ],
            'Business Analyst': [
                {
                    id: 1,
                    question: "How do you gather and document business requirements?",
                    answer: "Requirements gathering involves stakeholder interviews, workshops, document analysis, observation, surveys, and prototyping. Documentation includes business requirements documents (BRD), functional specifications, use cases, user stories, process flows, and acceptance criteria. Key is to ensure completeness, clarity, and traceability."
                },
                {
                    id: 2,
                    question: "What is the difference between functional and non-functional requirements?",
                    answer: "Functional requirements define what the system should do - specific behaviors, features, and capabilities. Non-functional requirements define how the system should perform - quality attributes like performance, security, usability, reliability, scalability, and maintainability."
                },
                {
                    id: 3,
                    question: "Explain the concept of stakeholder analysis and why it's important.",
                    answer: "Stakeholder analysis identifies all parties affected by a project, assesses their influence, interest, and impact. It includes mapping stakeholders by power/interest grid, understanding their needs and concerns, and developing communication strategies. Critical for project success and change management."
                },
                {
                    id: 4,
                    question: "How do you prioritize requirements when resources are limited?",
                    answer: "Prioritization techniques include MoSCoW method (Must have, Should have, Could have, Won't have), Kano model, value vs effort matrix, business value scoring, and stakeholder voting. Consider business impact, dependencies, risk, cost, and timeline constraints."
                },
                {
                    id: 5,
                    question: "What is process mapping and how do you conduct it?",
                    answer: "Process mapping visually documents current (AS-IS) and future (TO-BE) business processes. Steps include defining scope, identifying process steps, documenting inputs/outputs, mapping decision points, identifying pain points, and creating flowcharts or swim lane diagrams using tools like Visio or Lucidchart."
                },
                {
                    id: 6,
                    question: "How do you handle conflicting requirements from different stakeholders?",
                    answer: "Address conflicts through stakeholder meetings, impact analysis, compromise solutions, escalation to project sponsors, clear communication of trade-offs, and documenting decisions. Focus on business objectives and find win-win solutions while maintaining relationships."
                },
                {
                    id: 7,
                    question: "What is gap analysis and when would you use it?",
                    answer: "Gap analysis compares current state vs desired future state to identify differences and improvement opportunities. Used in system implementations, process improvements, and strategic planning. Involves documenting current capabilities, defining target state, and creating action plans to bridge gaps."
                },
                {
                    id: 8,
                    question: "Explain different types of testing that business analysts are involved in.",
                    answer: "BAs participate in User Acceptance Testing (UAT), System Integration Testing (SIT), creating test scenarios and cases, defining acceptance criteria, reviewing test results, and ensuring requirements are met. Also involved in test planning and defect validation."
                }
            ],
            'Data Analyst': [
                {
                    id: 1,
                    question: "How do you approach data quality assessment?",
                    answer: "Data quality assessment involves checking completeness, accuracy, consistency, timeliness, and validity. Use profiling tools, statistical analysis, validation rules, and business rule verification. Document data lineage, identify anomalies, and establish quality metrics and monitoring processes."
                },
                {
                    id: 2,
                    question: "What's the difference between descriptive, diagnostic, predictive, and prescriptive analytics?",
                    answer: "Descriptive: What happened (reports, dashboards). Diagnostic: Why it happened (drill-down analysis). Predictive: What might happen (forecasting, machine learning). Prescriptive: What should be done (optimization, recommendations). Each builds on the previous level of analytical maturity."
                },
                {
                    id: 3,
                    question: "How do you handle missing data in your analysis?",
                    answer: "Strategies include deletion (listwise/pairwise), imputation (mean, median, mode, regression), using algorithms that handle missing values, and creating missing value indicators. Choice depends on missing data pattern (MCAR, MAR, MNAR), amount of missing data, and analysis requirements."
                },
                {
                    id: 4,
                    question: "Explain your process for creating effective data visualizations.",
                    answer: "Start with understanding audience and purpose, choose appropriate chart types for data patterns, follow design principles (simplicity, clarity, accuracy), use color effectively, provide context with titles and labels, and iterate based on feedback. Tools include Tableau, Power BI, Python/R visualizations."
                },
                {
                    id: 5,
                    question: "How do you ensure your analysis is statistically valid?",
                    answer: "Use appropriate statistical tests, check assumptions (normality, independence), determine adequate sample sizes, control for confounding variables, apply multiple testing corrections when needed, validate findings with cross-validation or holdout sets, and clearly communicate limitations and confidence levels."
                }
            ],
            'Financial Analyst': [
                {
                    id: 1,
                    question: "How do you perform financial statement analysis?",
                    answer: "Financial statement analysis involves horizontal analysis (year-over-year changes), vertical analysis (common-size statements), ratio analysis (liquidity, profitability, efficiency, leverage ratios), trend analysis, and benchmarking against industry standards. Key is to identify patterns, strengths, weaknesses, and areas for improvement."
                },
                {
                    id: 2,
                    question: "Explain the different valuation methods you would use.",
                    answer: "Valuation methods include DCF (Discounted Cash Flow), comparable company analysis (trading multiples), precedent transaction analysis, asset-based valuation, and dividend discount model. Choice depends on company stage, industry, available data, and purpose of valuation."
                },
                {
                    id: 3,
                    question: "How do you build a financial model?",
                    answer: "Financial modeling starts with historical data analysis, assumptions development, building income statement, balance sheet, and cash flow projections. Include sensitivity analysis, scenario planning, and validation checks. Use Excel best practices with clear structure, documentation, and error checking."
                }
            ],
            'DevOps Engineer': [
                {
                    id: 1,
                    question: "Explain the CI/CD pipeline and its benefits.",
                    answer: "CI/CD automates software delivery through Continuous Integration (automated testing of code changes) and Continuous Deployment (automated release to production). Benefits include faster delivery, reduced errors, improved quality, quick feedback, and better collaboration between teams."
                },
                {
                    id: 2,
                    question: "How do you implement infrastructure as code?",
                    answer: "Infrastructure as Code uses tools like Terraform, CloudFormation, or Ansible to define infrastructure in code. Benefits include version control, reproducibility, consistency, and automation. Best practices include modular design, state management, and automated testing of infrastructure changes."
                },
                {
                    id: 3,
                    question: "Describe your approach to monitoring and alerting.",
                    answer: "Monitoring strategy includes application metrics, infrastructure metrics, logs, and traces. Use tools like Prometheus, Grafana, ELK stack, or cloud-native solutions. Implement meaningful alerts based on SLIs/SLOs, reduce alert fatigue, and ensure proper escalation procedures."
                }
            ],
            'QA Engineer': [
                {
                    id: 1,
                    question: "What is your approach to test case design?",
                    answer: "Test case design involves requirement analysis, risk assessment, boundary value analysis, equivalence partitioning, and error guessing. Create test cases covering positive/negative scenarios, edge cases, and integration points. Prioritize based on business impact and risk."
                },
                {
                    id: 2,
                    question: "How do you implement test automation?",
                    answer: "Test automation strategy includes identifying suitable test cases (stable, repetitive, high-value), selecting appropriate tools (Selenium, Cypress, API testing tools), creating maintainable test scripts, implementing page object model, and integrating with CI/CD pipeline."
                },
                {
                    id: 3,
                    question: "Explain different types of testing you perform.",
                    answer: "Testing types include functional (unit, integration, system, acceptance), non-functional (performance, security, usability), and specialized testing (API, mobile, cross-browser). Each serves different purposes in ensuring software quality and meeting requirements."
                }
            ],
            'Machine Learning Engineer': [
                {
                    id: 1,
                    question: "What is the difference between supervised and unsupervised learning?",
                    answer: "Supervised learning uses labeled data to train models for prediction/classification. Unsupervised learning finds patterns in unlabeled data through clustering or dimensionality reduction."
                },
                {
                    id: 2,
                    question: "Explain what overfitting means in machine learning.",
                    answer: "Overfitting occurs when a model performs well on training data but poorly on new, unseen data. The model has memorized the training data rather than learning generalizable patterns."
                },
                {
                    id: 3,
                    question: "What are the main steps in a typical machine learning pipeline?",
                    answer: "Data collection → Data preprocessing → Feature engineering → Model selection → Training → Validation → Testing → Deployment → Monitoring"
                },
                {
                    id: 4,
                    question: "Explain the bias-variance tradeoff.",
                    answer: "Bias is error from overly simplistic assumptions. Variance is error from sensitivity to small fluctuations. High bias = underfitting, high variance = overfitting. Goal is to minimize both."
                },
                {
                    id: 5,
                    question: "What is cross-validation and why is it important?",
                    answer: "Cross-validation splits data into k folds, trains on k-1 folds and tests on remaining fold, repeating k times. It provides better estimate of model performance and reduces overfitting."
                }
            ]
        };

        // Return questions for the specific role only, or null if no match
        return questionSets[roleId] || null;
    }

    showCurrentLocalQuestion() {
        if (!this.currentQuestions || this.currentQuestions.length === 0) {
            return;
        }

        const question = this.currentQuestions[this.currentQuestionIndex];
        const totalQuestions = this.currentQuestions.length;
        const currentIndex = this.currentQuestionIndex;

        // Question number display removed
        document.getElementById('questionText').textContent = question.question;
        // Progress display removed - time-based interview

        // Timer will be started after recording in processRecording method

        // Hide answer section
        const answerContent = document.getElementById('answerContent');
        const showAnswerBtn = document.getElementById('showAnswerBtn');
        if (answerContent) answerContent.style.display = 'none';
        if (showAnswerBtn) showAnswerBtn.style.display = 'none';

        // Update navigation buttons
        this.updateLocalRecordingButtons();
    }

    showCurrentQuestion() {
        if (!this.currentSession || !this.currentSession.first_question) {
            return;
        }

        const question = this.currentSession.first_question;
        const totalQuestions = this.currentSession.total_questions;
        const currentIndex = this.currentQuestionIndex;

        // Get question element and update with smooth transition
        const questionElement = document.getElementById('questionText');
        if (questionElement) {
            // Update question text
            questionElement.textContent = question.question;
            // Ensure it's visible
            questionElement.style.opacity = '1';
            questionElement.style.transition = 'opacity 0.3s ease';
        }

        // Update navigation buttons based on interview type
        if (this.currentSession.backend_managed) {
            // Live interview - no recording button states
            this.setupLiveInterviewButtons();
        } else {
            // Local interview - with recording states
            this.updateRecordingButtons();
        }
    }

    updateRecordingButtons() {
        const nextBtn = document.getElementById('nextBtn');

        if (nextBtn) {
            if (this.isRecording) {
                nextBtn.textContent = 'Stop Recording';
                nextBtn.onclick = () => this.stopRecording();
                nextBtn.className = 'btn btn-danger';
            } else {
                if (this.currentQuestionIndex === this.currentSession.total_questions - 1) {
                    nextBtn.textContent = 'Finish Interview';
                    nextBtn.onclick = () => this.completeInterview();
                } else {
                    // Check if we have recorded a response for this question
                    const hasRecordedResponse = this.recordedResponses &&
                        this.recordedResponses.some(r => r.questionIndex === this.currentQuestionIndex);

                    if (hasRecordedResponse) {
                        // If timer is active, don't override the timer state
                        if (this.nextButtonTimer) {
                            console.log('⏰ Timer active, skipping button update to preserve timer state');
                            return; // Let the timer handle the button state
                        }

                        // Check if 5-second delay has passed
                        if (this.canProceedToNext()) {
                            nextBtn.textContent = 'Next Question';
                            nextBtn.onclick = () => this.nextQuestion();
                            nextBtn.disabled = false;
                        } else {
                            nextBtn.textContent = 'Wait 5 seconds...';
                            nextBtn.disabled = true;
                            nextBtn.onclick = null;
                        }
                    } else {
                        nextBtn.textContent = 'Start Recording';
                        nextBtn.onclick = () => this.startRecording();
                        nextBtn.disabled = false;
                    }
                }
                nextBtn.className = 'action-btn primary';
            }
        }
    }

    updateLocalRecordingButtons() {
        const prevBtn = document.getElementById('prevBtn');
        const nextBtn = document.getElementById('nextBtn');
        
        // Hide previous button (no going back)
        if (prevBtn) {
            prevBtn.style.display = 'none';
        }
        
        if (nextBtn) {
            if (this.currentQuestionIndex === this.currentQuestions.length - 1) {
                nextBtn.textContent = 'Finish Interview';
                nextBtn.onclick = () => this.completeLocalInterview();
                nextBtn.className = 'action-btn primary';
            } else {
                nextBtn.textContent = 'Next Question';
                nextBtn.onclick = () => this.nextLocalQuestion();
                nextBtn.className = 'action-btn primary';
            }
        }
    }

    async startContinuousRecording() {
        try {
            if (!this.videoStream) {
                throw new Error('Video stream not available');
            }

            // Setup MediaRecorder for continuous recording
            this.recordedChunks = [];
            this.mediaRecorder = new MediaRecorder(this.videoStream, {
                mimeType: 'video/webm;codecs=vp9,opus'
            });

            this.mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    this.recordedChunks.push(event.data);
                }
            };

            this.mediaRecorder.onstop = () => {
                this.processContinuousRecording();
            };

            // Start recording
            this.mediaRecorder.start();
            this.isRecording = true;
            this.recordingStartTime = new Date();
            
            // Show recording indicator
            this.showRecordingIndicator();
            
            // this.showNotification('Recording started! Answer all questions continuously.', 'success');

        } catch (error) {
            console.error('Error starting continuous recording:', error);
            this.showNotification('Failed to start recording', 'error');
        }
    }

    nextLocalQuestion() {
        if (this.currentQuestionIndex < this.currentQuestions.length - 1) {
            this.currentQuestionIndex++;
            this.showCurrentLocalQuestion();
            // this.showNotification(`Question ${this.currentQuestionIndex + 1} of ${this.currentQuestions.length}`, 'info');
        }
    }

    async completeLocalInterview() {
        try {
            // Track interview end time for duration calculation
            this.interviewEndTime = new Date();
            
            // IMPORTANT: Disable interview lock mode first
            this.disableInterviewMode();
            
            // Stop continuous recording
            if (this.mediaRecorder && this.isRecording) {
                this.mediaRecorder.stop();
                this.isRecording = false;
                this.hideRecordingIndicator();
            }
            
            this.showNotification('Interview completed! Processing recording...', 'success');
            
        } catch (error) {
            console.error('Error completing interview:', error);
            this.showNotification('Failed to complete interview', 'error');
            
            // Ensure lock mode is disabled even on error
            this.disableInterviewMode();
        }
    }

    async processContinuousRecording() {
        try {
            // Create blob from recorded chunks
            const recordedBlob = new Blob(this.recordedChunks, { type: 'video/webm' });
            
            // Show loading state while analyzing
            this.showLoadingState('Analyzing your interview with AI... This may take a few minutes.');
            
            // Send to backend for real AI analysis
            const analysisResults = await this.analyzeInterviewRecording(recordedBlob);

            // Hide loading state
            this.hideLoadingState();

            // Only show normal completion if not a Speed Racer case
            if (analysisResults && analysisResults.overall_performance?.overall_rating !== 'speed_racer') {
                this.showInterviewCompletionWithVideo(recordedBlob, analysisResults);
            }
            // Speed Racer case already handled in analyzeInterviewRecording
            
        } catch (error) {
            console.error('Error processing recording:', error);
            this.hideLoadingState();
            
            // No fallback - show error screen instead
            this.showAnalysisError(error.message);
        }
    }

    async analyzeInterviewRecording(recordedBlob, retryCount = 0) {
        const maxRetries = 5;
        const retryDelay = 3000; // 3 seconds

        try {
            console.log(`Attempting interview analysis (attempt ${retryCount + 1}/${maxRetries + 1})`);
            console.log('Current session:', this.currentSession);
            console.log('Current questions:', this.currentQuestions);

            // Check if total interview time is too short - skip AI analysis if so
            const actualInterviewDuration = this.interviewEndTime && this.interviewStartTime ?
                (this.interviewEndTime - this.interviewStartTime) : 0; // in milliseconds

            console.log('🕐 INTERVIEW DURATION CHECK:');
            console.log('📊 Actual interview duration:', actualInterviewDuration + 'ms', '(' + (actualInterviewDuration/1000).toFixed(1) + 's)');
            console.log('📊 Is duration too short (< 30s)?', actualInterviewDuration < 30000);

            if (actualInterviewDuration < 30000 && actualInterviewDuration > 0) {
                console.log('🚀 SHOWING SPEED RACER MESSAGE - INTERVIEW TOO SHORT');
                this.hideLoadingState();

                // Create a mock report with the Speed Racer message instead of scores
                const speedRacerReport = {
                    overall_performance: {
                        overall_score: 0,
                        overall_rating: 'speed_racer',
                        behavioral_score: 0,
                        communication_score: 0,
                        technical_score: 0,
                        content_accuracy_score: 0,
                        strengths: [],
                        improvement_areas: ['🚀 Whoa there, Speed Racer! Nobody can finish an interview question in 30 seconds! Even The Flash would need more time to give a proper answer! Take your time to think and provide comprehensive responses. 😂']
                    },
                    session_info: {
                        questions_answered: this.currentQuestions.length,
                        meaningful_responses: 0,
                        analysis_note: 'Interview completed too quickly for meaningful analysis'
                    }
                };

                try {
                    this.showSpeedRacerResultsOnly(speedRacerReport);
                } catch (error) {
                    console.log('Error showing Speed Racer message:', error);
                    // Still return the report to prevent retries
                }
                return speedRacerReport;
            }

            console.log('✅ Interview duration acceptable, proceeding with AI analysis');
            
            // Create FormData to send video file for analysis - match backend API expectations
            const formData = new FormData();
            formData.append('session_id', this.currentSession.session_id || `local_${Date.now()}`);
            formData.append('total_questions', this.currentQuestions.length.toString());
            
            // Use the already calculated actualInterviewDuration from above
            
            // Divide actual duration equally among questions
            const actualDurationPerQuestion = Math.floor(actualInterviewDuration / this.currentQuestions.length);
            
            console.log('=== ACTUAL INTERVIEW TIMING ===');
            console.log('Interview started:', this.interviewStartTime);
            console.log('Interview ended:', this.interviewEndTime);
            console.log('Total actual duration:', actualInterviewDuration, 'ms (', actualInterviewDuration/1000, 'seconds)');
            console.log('Actual duration per question:', actualDurationPerQuestion, 'ms (', actualDurationPerQuestion/1000, 'seconds)');
            
            // Add each recorded response with correct question index (using individual recordings)
            if (this.recordedResponses && this.recordedResponses.length > 0) {
                for (let i = 0; i < this.recordedResponses.length; i++) {
                    const response = this.recordedResponses[i];
                    const questionIndex = response.questionIndex || i; // Use recorded question index if available
                    formData.append(`response_${questionIndex}_question`, response.questionText);
                    formData.append(`response_${questionIndex}_video`, response.recordingBlob, `response_${questionIndex}.webm`);
                    formData.append(`response_${questionIndex}_duration`, response.duration.toString());
                }
                console.log('✅ Using individual recordings from recordedResponses array');
            } else {
                // Fallback to old system if recordedResponses is empty (shouldn't happen)
                console.log('⚠️ Fallback: Using single recording for all questions');
                this.currentQuestions.forEach((question, index) => {
                    formData.append(`response_${index}_question`, question.question);
                    formData.append(`response_${index}_video`, recordedBlob, `response_${index}.webm`);
                    formData.append(`response_${index}_duration`, actualDurationPerQuestion.toString());
                });
            }

            // Debug: Log what we're sending
            console.log('=== FRONTEND API CALL DEBUG ===');
            console.log('Sending FormData with keys:', Array.from(formData.keys()));
            console.log('Session ID:', this.currentSession.session_id);
            console.log('Total questions:', this.currentQuestions.length);
            
            // Log the actual duration values being sent
            console.log('=== DURATION VALUES BEING SENT ===');
            for (let i = 0; i < this.currentQuestions.length; i++) {
                const durationKey = `response_${i}_duration`;
                const duration = formData.get(durationKey);
                console.log(`Question ${i+1} duration: ${duration}ms (${duration/1000}s)`);
            }
            console.log('Total actual duration being sent:', actualInterviewDuration/1000, 'seconds');

            // Send to backend for AI analysis
            console.log('🌐 MAKING API REQUEST TO:', 'http://localhost:5002/api/live-interview/analyze-complete-interview');
            console.log('🌐 Request URL full:', window.location.origin + 'http://localhost:5002/api/live-interview/analyze-complete-interview');
            console.log('🌐 FormData contents:', Array.from(formData.entries()));

            const response = await fetch('http://localhost:5002/api/live-interview/analyze-complete-interview', {
                method: 'POST',
                body: formData
            });

            console.log('🌐 RESPONSE STATUS:', response.status);
            console.log('🌐 RESPONSE HEADERS:', Object.fromEntries(response.headers.entries()));

            if (!response.ok) {
                // Try to get the detailed error message from the response
                let errorMessage;
                try {
                    const errorData = await response.json();
                    errorMessage = errorData.error || errorData.message || `HTTP ${response.status}: ${response.statusText}`;
                } catch {
                    errorMessage = `HTTP ${response.status}: ${response.statusText}`;
                }
                throw new Error(errorMessage);
            }

            const data = await response.json();

            if (data.success && data.final_report) {
                console.log('Interview analysis successful');
                return data.final_report;
            } else {
                throw new Error(data.error || 'Analysis failed - no valid results returned');
            }
        } catch (error) {
            console.error(`Analysis attempt ${retryCount + 1} failed:`, error.message);
            
            if (retryCount < maxRetries) {
                // Update loading message with retry info
                this.showLoadingState(`Analysis failed. Retrying... (${retryCount + 1}/${maxRetries})`);
                
                // Wait before retrying
                await new Promise(resolve => setTimeout(resolve, retryDelay));
                
                // Retry
                return this.analyzeInterviewRecording(recordedBlob, retryCount + 1);
            } else {
                // All retries failed - throw error to be handled by caller
                throw new Error(`Analysis failed after ${maxRetries + 1} attempts. Please contact our technical team for assistance.`);
            }
        }
    }

    extractScoreFromAnalysis(analysis, category) {
        console.log(`🔍 Extracting ${category} score from analysis:`, analysis);

        if (!analysis) {
            throw new Error('Analysis data is missing. Please contact our technical team for assistance.');
        }

        // Extract real scores from analysis results - use backend's calculated scores
        const overallPerformance = analysis.overall_performance || {};
        const answerAnalysis = analysis.answer_analysis_summary || {};

        console.log(`📊 Overall performance object:`, overallPerformance);
        console.log(`📊 Answer analysis object:`, answerAnalysis);
        
        switch (category) {
            case 'overall':
                if (overallPerformance.overall_score == null) {
                    console.log('Overall score data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.overall_score);

            case 'confidence':
                if (overallPerformance.behavioral_score == null) {
                    console.log('Confidence analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.behavioral_score);

            case 'communication':
                if (overallPerformance.communication_score == null) {
                    console.log('Communication analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.communication_score);

            case 'technical':
                if (overallPerformance.technical_score == null) {
                    console.log('Technical analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.technical_score);
                
            case 'fluency':
                if (answerAnalysis.avg_grammar_score == null) {
                    console.log('Fluency analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(answerAnalysis.avg_grammar_score);
                
            case 'clarity':
                if (overallPerformance.communication_score == null) {
                    console.log('Speech clarity analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.communication_score);

            case 'grammar':
                if (answerAnalysis.avg_grammar_score == null) {
                    console.log('Grammar analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(answerAnalysis.avg_grammar_score);
                
            case 'engagement':
                if (overallPerformance.behavioral_score == null) {
                    console.log('Engagement analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.behavioral_score * 0.8); // Slightly lower than confidence

            case 'nervousness':
                // Inverse of behavioral score (higher behavioral = lower nervousness)
                if (overallPerformance.behavioral_score == null) {
                    console.log('Nervousness analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(100 - overallPerformance.behavioral_score);

            case 'eye_contact':
                if (overallPerformance.behavioral_score == null) {
                    console.log('Eye contact analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.behavioral_score * 0.9);

            case 'composure':
                if (overallPerformance.behavioral_score == null) {
                    console.log('Composure analysis data missing, using default value 0');
                    return 0;
                }
                return Math.round(overallPerformance.behavioral_score * 0.85); // Slightly lower than confidence

            default:
                console.log(`Unknown score category: ${category}, using default value 0`);
                return 0;
        }
    }

    generateScoreDisplay(scores) {
        return `
            <div style="background: rgba(255, 255, 255, 0.1); padding: 1.5rem; border-radius: 12px; margin: 1.5rem 0;">
                <h5 style="margin: 0 0 1.5rem 0; color: white; text-align: center;">Performance Analysis</h5>
                
                <!-- Overall Scores Row -->
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 1.5rem; margin-bottom: 2rem;">
                    <div style="text-align: center;">
                        <div style="font-size: 1.8rem; font-weight: bold; color: #4CAF50; margin-bottom: 0.5rem;">${scores.overall}%</div>
                        <div style="font-size: 0.9rem; opacity: 0.9; color: white;">Overall Score</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 1.8rem; font-weight: bold; color: #2196F3; margin-bottom: 0.5rem;">${scores.confidence}%</div>
                        <div style="font-size: 0.9rem; opacity: 0.9; color: white;">Confidence</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 1.8rem; font-weight: bold; color: #FF9800; margin-bottom: 0.5rem;">${scores.communication}%</div>
                        <div style="font-size: 0.9rem; opacity: 0.9; color: white;">Communication</div>
                    </div>
                    <div style="text-align: center;">
                        <div style="font-size: 1.8rem; font-weight: bold; color: #9C27B0; margin-bottom: 0.5rem;">${scores.technical}%</div>
                        <div style="font-size: 0.9rem; opacity: 0.9; color: white;">Technical Accuracy</div>
                    </div>
                </div>
                
                <!-- Audio Analysis Scores -->
                <div style="background: rgba(255, 255, 255, 0.05); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
                    <h6 style="margin: 0 0 1rem 0; color: white; font-size: 0.9rem; opacity: 0.8;">🎤 Speech Analysis</h6>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(100px, 1fr)); gap: 1rem;">
                        <div style="text-align: center;">
                            <div style="font-size: 1.2rem; font-weight: 600; color: white;">${scores.fluency}%</div>
                            <div style="font-size: 0.8rem; opacity: 0.8; color: white;">Fluency</div>
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 1.2rem; font-weight: 600; color: white;">${scores.clarity}%</div>
                            <div style="font-size: 0.8rem; opacity: 0.8; color: white;">Speech Clarity</div>
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 1.2rem; font-weight: 600; color: white;">${scores.grammar}%</div>
                            <div style="font-size: 0.8rem; opacity: 0.8; color: white;">Grammar</div>
                        </div>
                    </div>
                </div>
                
                <!-- Video Analysis Scores -->
                <div style="background: rgba(255, 255, 255, 0.05); padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
                    <h6 style="margin: 0 0 1rem 0; color: white; font-size: 0.9rem; opacity: 0.8;">📹 Behavioral Analysis</h6>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(100px, 1fr)); gap: 1rem;">
                        <div style="text-align: center;">
                            <div style="font-size: 1.2rem; font-weight: 600; color: white;">${scores.engagement}%</div>
                            <div style="font-size: 0.8rem; opacity: 0.8; color: white;">Engagement</div>
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 1.2rem; font-weight: 600; color: white;">${100 - scores.nervousness}%</div>
                            <div style="font-size: 0.8rem; opacity: 0.8; color: white;">Composure</div>
                        </div>
                        <div style="text-align: center;">
                            <div style="font-size: 1.2rem; font-weight: 600; color: white;">${scores.eye_contact}%</div>
                            <div style="font-size: 0.8rem; opacity: 0.8; color: white;">Eye Contact</div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    generateErrorDisplay(errorMessage) {
        return `
            <div style="background: rgba(244, 67, 54, 0.2); padding: 2rem; border-radius: 12px; margin: 1.5rem 0; border: 1px solid rgba(244, 67, 54, 0.5);">
                <div style="text-align: center;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">⚠️</div>
                    <h5 style="margin: 0 0 1rem 0; color: #f44336; font-size: 1.2rem;">Analysis Failed</h5>
                    <p style="margin: 0 0 1.5rem 0; color: white; font-size: 1rem; line-height: 1.5;">
                        ${errorMessage}
                    </p>
                    <div style="background: rgba(255, 255, 255, 0.1); padding: 1rem; border-radius: 8px; margin-top: 1rem;">
                        <p style="margin: 0; color: white; font-size: 0.9rem; opacity: 0.9;">
                            <strong>What to do next:</strong><br>
                            • Check your internet connection<br>
                            • Try again in a few minutes<br>
                            • Contact support if the problem persists
                        </p>
                    </div>
                </div>
            </div>
        `;
    }

    showAnalysisError(errorMessage) {
        // IMPORTANT: Disable interview lock mode first
        this.disableInterviewMode();
        
        // Stop and clean up video recording
        if (this.videoStream) {
            this.videoStream.getTracks().forEach(track => track.stop());
            this.videoStream = null;
        }
        
        const errorSection = document.createElement('div');
        errorSection.innerHTML = `
            <div style="margin: 2rem 0; padding: 3rem; background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%); border-radius: 20px; color: white; text-align: center; box-shadow: 0 15px 40px rgba(244, 67, 54, 0.3);">
                <div style="font-size: 4rem; margin-bottom: 1.5rem;">⚠️</div>
                <h2 style="margin: 0 0 1rem 0; font-size: 2rem; font-weight: 700;">Interview Analysis Failed</h2>
                <p style="margin: 0 0 2rem 0; font-size: 1.1rem; line-height: 1.6; opacity: 0.95;">
                    ${errorMessage}
                </p>
                
                <div style="background: rgba(255, 255, 255, 0.15); padding: 2rem; border-radius: 16px; margin: 2rem 0; backdrop-filter: blur(10px);">
                    <h4 style="margin: 0 0 1rem 0; font-size: 1.3rem;">What happened?</h4>
                    <p style="margin: 0 0 1.5rem 0; font-size: 1rem; line-height: 1.5;">
                        Our AI analysis system attempted to process your interview multiple times but encountered technical difficulties. 
                        This prevents us from providing accurate scores.
                    </p>
                    
                    <div style="text-align: left; max-width: 400px; margin: 0 auto;">
                        <h5 style="margin: 0 0 0.75rem 0; color: #ffeb3b;">Next Steps:</h5>
                        <ul style="margin: 0; padding-left: 1.5rem; line-height: 1.8;">
                            <li>Check your internet connection</li>
                            <li>Try the interview again in a few minutes</li>
                            <li>Contact our technical team if the issue persists</li>
                        </ul>
                    </div>
                </div>
                
                <div style="display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap; margin-top: 2rem;">
                    <button onclick="location.reload()" style="background: #4CAF50; color: white; border: none; padding: 0.75rem 2rem; border-radius: 25px; font-size: 1rem; font-weight: 600; cursor: pointer; transition: background 0.3s;">
                        Try Again
                    </button>
                    <button onclick="dashboard.startNewInterview()" style="background: rgba(255, 255, 255, 0.2); color: white; border: 1px solid white; padding: 0.75rem 2rem; border-radius: 25px; font-size: 1rem; font-weight: 600; cursor: pointer; transition: background 0.3s;">
                        Start New Interview
                    </button>
                </div>
            </div>
        `;
        
        const completeSection = document.getElementById('interviewComplete');
        completeSection.innerHTML = '';
        completeSection.appendChild(errorSection);
        
        // Hide interview session and show error
        document.getElementById('interviewSession').style.display = 'none';
        document.getElementById('interviewComplete').style.display = 'block';
    }

    showInterviewCompletionWithVideo(recordedBlob, analysisResults = null) {
        const timeSpent = new Date() - this.interviewStartTime;
        const minutes = Math.floor(timeSpent / 60000);
        const seconds = Math.floor((timeSpent % 60000) / 1000);
        const questionsCount = this.currentQuestions ? this.currentQuestions.length : 0;

        console.log('Completion stats:', { questionsCount, minutes, seconds, timeSpent, analysisResults }); // Debug log

        // IMPORTANT: Disable interview lock mode immediately when showing completion
        this.disableInterviewMode();

        // Generate both percentage scores AND detailed feedback
        let scoreDisplayContent;
        try {
            // First, try to extract real scores from analysis results
            let scores;

            // DEBUG: Log what analysisResults contains
            console.log('🔍 ANALYSIS RESULTS DEBUG:');
            console.log('analysisResults exists:', !!analysisResults);
            console.log('analysisResults content:', analysisResults);

            if (analysisResults) {
                console.log('✅ Analysis results found, attempting to extract scores...');
                try {
                    scores = {
                        overall: this.extractScoreFromAnalysis(analysisResults, 'overall'),
                        confidence: this.extractScoreFromAnalysis(analysisResults, 'confidence'),
                        communication: this.extractScoreFromAnalysis(analysisResults, 'communication'),
                        technical: this.extractScoreFromAnalysis(analysisResults, 'technical'),
                        fluency: this.extractScoreFromAnalysis(analysisResults, 'fluency'),
                        clarity: this.extractScoreFromAnalysis(analysisResults, 'clarity'),
                        grammar: this.extractScoreFromAnalysis(analysisResults, 'grammar'),
                        engagement: this.extractScoreFromAnalysis(analysisResults, 'engagement'),
                        composure: this.extractScoreFromAnalysis(analysisResults, 'composure'),
                        nervousness: this.extractScoreFromAnalysis(analysisResults, 'nervousness'),
                        eye_contact: this.extractScoreFromAnalysis(analysisResults, 'eye_contact')
                    };
                } catch (extractError) {
                    console.log('❌ Critical error: Could not extract scores from analysis:', extractError.message);
                    console.log('Error details:', extractError);
                    console.log('Backend analysis data:', analysisResults);

                    // Log error but continue with default results
                    console.log('Failed to process interview results, showing default results');
                    return;
                }
            }

            // Validate that we have proper scores (this should never fail with proper backend)
            if (!scores) {
                console.log('❌ Critical error: No scores extracted from backend analysis');
                console.log('Continuing with default empty scores');
                scores = { overall: 0, behavioral: 0, communication: 0, technical: 0 };
            }

            // Generate the original score display
            const originalScoreDisplay = this.generateScoreDisplay(scores);

            // Generate detailed feedback using real analysis results
            const detailedFeedback = this.generateDetailedFeedbackHTML(analysisResults);

            // Combine both: scores first, then detailed feedback
            scoreDisplayContent = originalScoreDisplay + detailedFeedback;

        } catch (error) {
            console.error('Score and feedback generation failed:', error);
            scoreDisplayContent = this.generateErrorDisplay(error.message);
        }

        // Create video element to show the recorded interview
        const videoElement = document.createElement('video');
        videoElement.controls = true;
        videoElement.style.cssText = `
            width: 100%;
            max-width: 600px;
            height: auto;
            border-radius: 12px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
            margin: 1.5rem 0;
        `;
        videoElement.src = URL.createObjectURL(recordedBlob);

        // Add completion info with video
        const completionInfo = document.createElement('div');
        
        // Calculate interview duration for display
        const interviewDuration = this.interviewEndTime ? (this.interviewEndTime - this.interviewStartTime) / 1000 : 0;
        
        completionInfo.innerHTML = `
            <div style="margin: 1rem 0; padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 16px; color: white; text-align: center;">
                <h4 style="margin: 0 0 1rem 0; font-size: 1.5rem;">🎉 Interview Completed Successfully!</h4>
                <p style="margin: 0 0 1.5rem 0; opacity: 0.9;">You've completed all ${questionsCount} questions in ${Math.round(interviewDuration)} seconds.</p>
                
                <div style="background: rgba(255, 255, 255, 0.1); padding: 1.5rem; border-radius: 12px; margin: 1.5rem 0; backdrop-filter: blur(10px);">
                    <h5 style="margin: 0 0 1rem 0; color: white;">Your Interview Recording</h5>
                    <div id="videoContainer"></div>
                    <p style="margin: 1rem 0 0 0; font-size: 0.9rem; opacity: 0.8;">
                        <i class="fas fa-download"></i> Right-click the video to download your interview recording
                    </p>
                </div>
                
                ${scoreDisplayContent}
                    
                    <!-- Session Stats -->
                    <div style="background: rgba(255, 255, 255, 0.05); padding: 1rem; border-radius: 8px;">
                        <h6 style="margin: 0 0 1rem 0; color: white; font-size: 0.9rem; opacity: 0.8;">📊 Session Statistics</h6>
                        <div style="display: flex; justify-content: center; gap: 3rem;">
                            <div style="text-align: center;">
                                <div style="font-size: 1.5rem; font-weight: bold; color: white; margin-bottom: 0.25rem;">${questionsCount}</div>
                                <div style="font-size: 0.9rem; opacity: 0.8; color: white;">Questions</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-size: 1.5rem; font-weight: bold; color: white; margin-bottom: 0.25rem;">${minutes}:${seconds.toString().padStart(2, '0')}</div>
                                <div style="font-size: 0.9rem; opacity: 0.8; color: white;">Duration</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-size: 1.5rem; font-weight: bold; color: white; margin-bottom: 0.25rem;">${Math.round(questionsCount / (minutes + seconds/60))}+</div>
                                <div style="font-size: 0.9rem; opacity: 0.8; color: white;">Avg/Min</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        const completeSection = document.getElementById('interviewComplete');
        
        // Clear existing content
        completeSection.innerHTML = '';
        
        // Add the completion card
        const completionCard = document.createElement('div');
        completionCard.className = 'completion-card';
        completionCard.appendChild(completionInfo);
        completeSection.appendChild(completionCard);
        
        // Add video to the container
        const videoContainer = completionInfo.querySelector('#videoContainer');
        videoContainer.appendChild(videoElement);
        
        // Add start new interview button
        const actionsDiv = document.createElement('div');
        actionsDiv.className = 'completion-actions';
        actionsDiv.style.cssText = 'text-align: center; margin-top: 2rem;';
        actionsDiv.innerHTML = `
            <button class="action-btn primary" onclick="dashboard.startNewInterview()" 
                    style="background: #667eea; padding: 1rem 2rem; font-size: 1.1rem; border-radius: 8px; border: none; color: white; cursor: pointer;">
                <i class="fas fa-redo"></i> Start New Interview
            </button>
        `;
        completeSection.appendChild(actionsDiv);

        // Hide interview session and show completion
        document.getElementById('interviewSession').style.display = 'none';
        document.getElementById('interviewComplete').style.display = 'block';
        
        // Cleanup video stream
        this.cleanupInterview();
        
        this.showNotification('Interview recording is ready for review!', 'success');
    }

    showAnswer() {
        document.getElementById('answerContent').style.display = 'block';
        document.getElementById('showAnswerBtn').style.display = 'none';
    }

    previousQuestion() {
        if (this.currentQuestionIndex > 0) {
            this.currentQuestionIndex--;
            this.showCurrentQuestion();
        }
    }

    async nextQuestion() {
        console.log('➡️ Next Question clicked');

        // Check if this is a live interview session
        if (this.currentSession && this.currentSession.session_id && this.currentSession.backend_managed) {
            // For live interviews, stop current recording and capture response
            console.log('✅ Live interview: proceeding without explicit recording check');
            
            // Disable the button temporarily to prevent double-clicks
            const nextBtn = document.getElementById('nextBtn');
            if (nextBtn) {
                nextBtn.disabled = true;
                nextBtn.style.opacity = '0.6';
                nextBtn.style.transition = 'opacity 0.2s ease';
                nextBtn.textContent = 'Loading...';
            }
            
            try {
                // Stop current question recording and capture the response
                const recordedResponse = await this.stopCurrentQuestionRecording();
                
                if (recordedResponse) {
                    // Send current response for immediate processing before moving to next question
                    // Don't await this - let it process in background
                    this.sendCurrentResponseForProcessing().catch(error => {
                        console.warn('Failed to process current response immediately:', error);
                    });
                }
                
                // For live interviews, use moveToNextQuestion which calls the API
                // This will also start recording for the next question after the question loads
                await this.moveToNextQuestion();
                
                // Re-enable button after question loads
                if (nextBtn) {
                    const isLastQuestion = this.currentQuestionIndex === this.currentSession.total_questions - 1;
                    nextBtn.textContent = isLastQuestion ? 'Finish Interview' : 'Next Question';
                    nextBtn.disabled = false;
                    nextBtn.style.opacity = '1';
                }
                
            } catch (error) {
                console.error('Error in nextQuestion for live interview:', error);
                this.showNotification('Error moving to next question', 'error');
                // Re-enable button on error
                if (nextBtn) {
                    nextBtn.disabled = false;
                    nextBtn.style.opacity = '1';
                    const isLastQuestion = this.currentQuestionIndex === this.currentSession.total_questions - 1;
                    nextBtn.textContent = isLastQuestion ? 'Finish Interview' : 'Next Question';
                }
            }
            return;
        }

        // For regular practice interviews, check if we have recorded a response
        const hasRecordedResponse = this.recordedResponses &&
            this.recordedResponses.some(r => r.questionIndex === this.currentQuestionIndex);

        if (!hasRecordedResponse) {
            console.log('❌ Cannot proceed: No recorded response for this question');
            this.showNotification('Please record your response before proceeding to the next question.', 'warning');
            return;
        }

        // Check if 5-second delay has passed
        if (!this.canProceedToNext()) {
            console.log('❌ Cannot proceed: 5-second delay not completed');
            return;
        }

        // For regular practice interviews
        if (this.currentQuestionIndex < this.currentQuestions.length - 1) {
            this.currentQuestionIndex++;
            this.showCurrentQuestion();
        } else {
            this.completeInterview();
        }
    }

    async startRecording() {
        console.log('🔴 Starting recording...');
        try {
            if (!this.videoStream) {
                throw new Error('Video stream not available');
            }

            // Setup MediaRecorder
            this.recordedChunks = [];
            this.recordingStartTime = Date.now(); // Track recording start time
            this.mediaRecorder = new MediaRecorder(this.videoStream, {
                mimeType: 'video/webm;codecs=vp9,opus'
            });

            this.mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    this.recordedChunks.push(event.data);
                }
            };

            this.mediaRecorder.onstop = () => {
                this.processRecording();
            };

            // Start recording
            this.mediaRecorder.start();
            this.isRecording = true;
            this.recordingStartTime = new Date();

            // Initialize silence detection
            this.initializeSilenceDetection();
            
            // Show recording indicator
            this.showRecordingIndicator();
            this.updateRecordingButtons();
            
            this.showNotification('Recording started! Answer the question now.', 'success');

        } catch (error) {
            console.error('Error starting recording:', error);
            this.showNotification('Failed to start recording', 'error');
        }
    }

    stopRecording() {
        console.log('⏹️ Stopping recording...');
        if (this.mediaRecorder && this.isRecording) {
            this.mediaRecorder.stop();
            this.isRecording = false;
            this.hideRecordingIndicator();

            // Stop silence detection
            this.stopSilenceDetection();

            // Update buttons (timer will be started after processing in processRecording)
            this.updateRecordingButtons();

            this.showNotification('Recording stopped. Processing response...', 'info');
        }
    }

    initializeSilenceDetection() {
        if (!this.videoStream) return;

        // Initialize speech recognition for console logging
        this.initializeSpeechRecognition();

        // Create audio context for silence detection
        this.audioContext = new (window.AudioContext || window.webkitAudioContext)();
        this.silenceDetectionNode = this.audioContext.createAnalyser();
        this.silenceDetectionNode.fftSize = 256;

        const source = this.audioContext.createMediaStreamSource(this.videoStream);
        source.connect(this.silenceDetectionNode);

        this.silenceStartTime = null;
        this.silenceWarningShown = false;
        this.lastSpeechTime = Date.now();

        // Start monitoring silence
        this.silenceDetectionInterval = setInterval(() => {
            this.checkSilenceLevel();
        }, 1000); // Check every second
    }

    initializeSpeechRecognition() {
        // Check if speech recognition is supported
        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
            console.log('Speech recognition not supported in this browser');
            return;
        }

        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        this.speechRecognition = new SpeechRecognition();

        this.speechRecognition.continuous = true;
        this.speechRecognition.interimResults = true;
        this.speechRecognition.lang = 'en-US';

        this.speechRecognition.onstart = () => {
            console.log('🎤 Speech recognition started');
        };

        this.speechRecognition.onresult = (event) => {
            let finalTranscript = '';
            let interimTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;

                if (event.results[i].isFinal) {
                    finalTranscript += transcript;
                } else {
                    interimTranscript += transcript;
                }
            }

            if (finalTranscript) {
                console.log('🗣️ FINAL SPEECH:', finalTranscript.trim());
            }

            if (interimTranscript) {
                console.log('💬 Interim:', interimTranscript.trim());
            }
        };

        this.speechRecognition.onerror = (event) => {
            console.error('Speech recognition error:', event.error);
        };

        this.speechRecognition.onend = () => {
            console.log('🎤 Speech recognition ended');
            // Restart if still recording
            if (this.isRecording && this.speechRecognition) {
                setTimeout(() => {
                    try {
                        this.speechRecognition.start();
                    } catch (e) {
                        console.log('Speech recognition restart failed:', e.message);
                    }
                }, 100);
            }
        };

        // Start speech recognition
        try {
            this.speechRecognition.start();
        } catch (e) {
            console.error('Failed to start speech recognition:', e);
        }
    }

    checkSilenceLevel() {
        if (!this.silenceDetectionNode) return;

        const bufferLength = this.silenceDetectionNode.frequencyBinCount;
        const dataArray = new Uint8Array(bufferLength);
        this.silenceDetectionNode.getByteFrequencyData(dataArray);

        // Calculate average volume
        const average = dataArray.reduce((sum, value) => sum + value, 0) / bufferLength;
        const silenceThreshold = 10; // Adjust this value as needed

        const currentTime = Date.now();

        if (average > silenceThreshold) {
            // Speech detected
            this.lastSpeechTime = currentTime;
            this.silenceStartTime = null;
            this.silenceWarningShown = false;
        } else {
            // Silence detected
            if (!this.silenceStartTime) {
                this.silenceStartTime = currentTime;
            }

            const silenceDuration = (currentTime - this.silenceStartTime) / 1000; // in seconds

            // Show warning after 60 seconds of silence
            if (silenceDuration >= 60 && !this.silenceWarningShown) {
                this.showSilenceWarning(silenceDuration);
                this.silenceWarningShown = true;
            }
        }
    }

    showSilenceWarning(silenceDuration) {
        let message;
        if (silenceDuration >= 120) {
            message = "You've been silent for over 2 minutes. Please continue with your answer or move to the next question.";
        } else {
            message = "You've been silent for over 1 minute. Please continue speaking to complete your response.";
        }

        // Create warning notification
        const warningDiv = document.createElement('div');
        warningDiv.className = 'silence-warning';
        warningDiv.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: #ff9800;
            color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            z-index: 10000;
            max-width: 400px;
            text-align: center;
            font-weight: bold;
        `;
        warningDiv.innerHTML = `
            <div style="margin-bottom: 10px;">⚠️ Silence Detected</div>
            <div>${message}</div>
            <button onclick="this.parentElement.remove()" style="
                margin-top: 10px;
                padding: 8px 16px;
                background: white;
                color: #ff9800;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                font-weight: bold;
            ">Got it</button>
        `;

        document.body.appendChild(warningDiv);

        // Auto-remove after 10 seconds
        setTimeout(() => {
            if (warningDiv.parentElement) {
                warningDiv.remove();
            }
        }, 10000);
    }

    stopSilenceDetection() {
        // Stop speech recognition
        if (this.speechRecognition) {
            this.speechRecognition.stop();
            this.speechRecognition = null;
            console.log('🎤 Speech recognition stopped');
        }

        if (this.silenceDetectionInterval) {
            clearInterval(this.silenceDetectionInterval);
            this.silenceDetectionInterval = null;
        }

        if (this.audioContext) {
            this.audioContext.close();
            this.audioContext = null;
        }

        this.silenceDetectionNode = null;
        this.silenceStartTime = null;
        this.silenceWarningShown = false;
    }

    showRecordingIndicator() {
        // Create or show recording indicator
        let indicator = document.getElementById('recordingIndicator');
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.id = 'recordingIndicator';
            indicator.style.cssText = `
                position: fixed;
                top: 20px;
                left: 50%;
                transform: translateX(-50%);
                background: #ff4444;
                color: white;
                padding: 10px 20px;
                border-radius: 20px;
                font-weight: bold;
                z-index: 10000;
                animation: pulse 1s infinite;
            `;
            indicator.innerHTML = '🔴 RECORDING';
            document.body.appendChild(indicator);
            
            // Add pulse animation
            const style = document.createElement('style');
            style.textContent = `
                @keyframes pulse {
                    0% { opacity: 1; }
                    50% { opacity: 0.5; }
                    100% { opacity: 1; }
                }
            `;
            document.head.appendChild(style);
        }
        indicator.style.display = 'block';
    }

    hideRecordingIndicator() {
        const indicator = document.getElementById('recordingIndicator');
        if (indicator) {
            indicator.style.display = 'none';
        }
    }

    async processRecording() {
        console.log('🎥 Processing recording...');
        console.log('📊 Current recorded responses:', this.recordedResponses?.length || 0);
        console.log('🔢 Current question index:', this.currentQuestionIndex);

        try {
            // Show loading indicator
            this.showLoadingState('Processing your response...');
            
            // Create blob from recorded chunks
            const recordedBlob = new Blob(this.recordedChunks, { type: 'video/webm' });
            
            // Store the recorded response for final analysis
            if (!this.recordedResponses) {
                this.recordedResponses = [];
            }
            
            const recordingDuration = this.recordingStartTime ? Date.now() - this.recordingStartTime : 0;

            this.recordedResponses.push({
                questionIndex: this.currentQuestionIndex,
                questionText: this.getCurrentQuestionText(),
                recordingBlob: recordedBlob,
                timestamp: new Date(),
                duration: recordingDuration
            });

            // Hide loading indicator
            this.hideLoadingState();

            this.showNotification('Response recorded successfully!', 'success');

            // Start 5-second timer for Next Question button
            console.log('🚀 About to start question timer...');
            console.log('📝 Recorded responses after adding:', this.recordedResponses?.length || 0);
            this.startQuestionTimer();
            console.log('✅ Question timer started');
            
        } catch (error) {
            console.error('Error processing recording:', error);
            this.hideLoadingState();
            this.showNotification('Failed to analyze recording', 'error');
        }
    }

    getCurrentQuestionText() {
        const questionElement = document.querySelector('#interviewQuestion h3');
        return questionElement ? questionElement.textContent : 'Unknown question';
    }

    showAnalysisResults(results) {
        // Create analysis popup
        const analysisPopup = document.createElement('div');
        analysisPopup.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.3);
            padding: 2rem;
            max-width: 600px;
            max-height: 80vh;
            overflow-y: auto;
            z-index: 10001;
        `;
        
        analysisPopup.innerHTML = `
            <h3 style="margin-top: 0; color: #667eea;">Response Analysis</h3>
            <div style="margin: 1rem 0;">
                <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
                    <span>Technical Score:</span>
                    <span style="font-weight: bold; color: #667eea;">${results.technical_score}%</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
                    <span>Behavioral Score:</span>
                    <span style="font-weight: bold; color: #667eea;">${results.behavioral_score}%</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
                    <span>Communication Score:</span>
                    <span style="font-weight: bold; color: #667eea;">${results.communication_score}%</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
                    <span>Confidence Level:</span>
                    <span style="font-weight: bold; color: #667eea;">${results.confidence_level}%</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
                    <span>Speech Clarity:</span>
                    <span style="font-weight: bold; color: #667eea; text-transform: capitalize;">${results.speech_clarity}</span>
                </div>
            </div>
            <div style="margin: 1.5rem 0;">
                <h4>Key Insights:</h4>
                <p style="font-size: 0.9rem; color: #666;">${results.key_insights.transcription}</p>
                <p style="font-size: 0.9rem;"><strong>Dominant Emotion:</strong> ${results.key_insights.dominant_emotion}</p>
                <p style="font-size: 0.9rem;"><strong>Nervousness Level:</strong> ${results.key_insights.nervousness_score}%</p>
            </div>
            <div style="text-align: center; margin-top: 2rem;">
                <button onclick="this.parentElement.parentElement.remove(); dashboard.moveToNextQuestion();" 
                        style="background: #667eea; color: white; border: none; padding: 0.75rem 1.5rem; border-radius: 6px; cursor: pointer;">
                    Continue to Next Question
                </button>
            </div>
        `;
        
        // Add backdrop
        const backdrop = document.createElement('div');
        backdrop.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 10000;
        `;
        backdrop.appendChild(analysisPopup);
        document.body.appendChild(backdrop);
    }

    async sendCurrentResponseForProcessing() {
        console.log('🚀 Sending current response for immediate processing...');

        try {
            // Find the current recorded response
            const currentResponse = this.recordedResponses.find(r => r.questionIndex === this.currentQuestionIndex);

            if (!currentResponse) {
                console.log('❌ No recorded response found for current question');
                return;
            }

            // Create FormData for single response processing
            const formData = new FormData();
            formData.append('session_id', this.currentSession.session_id);
            formData.append('question_index', this.currentQuestionIndex.toString());
            formData.append('question_text', currentResponse.questionText);
            formData.append('video', currentResponse.recordingBlob, `response_${this.currentQuestionIndex}.webm`);
            formData.append('duration', currentResponse.duration.toString());

            console.log(`📤 Sending response for question ${this.currentQuestionIndex + 1} for immediate processing`);
            console.log(`📊 Response duration: ${currentResponse.duration}ms (${(currentResponse.duration/1000).toFixed(1)}s)`);

            // Send to new endpoint for immediate processing
            const response = await fetch('http://localhost:5002/api/live-interview/process-response', {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                const result = await response.json();
                console.log('✅ Response processed successfully:', result);

                // Store the processed result for later use in final analysis
                if (!this.processedResponses) {
                    this.processedResponses = {};
                }
                this.processedResponses[this.currentQuestionIndex] = result;

            } else {
                console.warn('⚠️ Failed to process response:', response.status, response.statusText);
            }

        } catch (error) {
            console.warn('⚠️ Error processing current response:', error);
            // Don't throw - we want to continue to next question even if processing fails
        }
    }

    async moveToNextQuestion() {
        try {
            // Show subtle loading indicator on the question area instead of full-screen
            const questionElement = document.getElementById('questionText');
            if (questionElement) {
                questionElement.style.opacity = '0.5';
                questionElement.style.transition = 'opacity 0.2s ease';
            }
            
            // Call API to move to next question
            const response = await fetch('/api/live-interview/next-question', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    session_id: this.currentSession.session_id
                })
            });

            const data = await response.json();

            if (data.success && !data.interview_complete) {
                this.currentQuestionIndex = data.next_question_index;
                this.currentSession.first_question = data.next_question;
                this.currentQuestionStartTime = new Date(); // Update question start time
                
                // Smoothly transition to the new question
                if (questionElement) {
                    questionElement.style.opacity = '0';
                    // Wait for fade out, then update and fade in
                    setTimeout(() => {
                        this.showCurrentQuestion();
                        questionElement.style.opacity = '1';
                    }, 150);
                } else {
                    this.showCurrentQuestion();
                }
                
                // Wait a moment for the UI to update, then start recording for the new question
                setTimeout(async () => {
                    await this.startLiveInterviewRecording();
                }, 200);
                
                // this.showNotification(`Question ${this.currentQuestionIndex + 1} of ${this.currentSession.total_questions}`, 'info');
            } else if (data.interview_complete) {
                this.completeInterview();
            } else {
                // Restore question visibility on error
                if (questionElement) {
                    questionElement.style.opacity = '1';
                }
                this.showNotification(data.error || 'Failed to move to next question', 'error');
            }

        } catch (error) {
            console.error('Error moving to next question:', error);
            // Restore question visibility on error
            const questionElement = document.getElementById('questionText');
            if (questionElement) {
                questionElement.style.opacity = '1';
            }
            this.showNotification('Failed to move to next question', 'error');
        }
    }

    async completeInterview() {
        try {
            // Immediately disable interview monitoring to prevent race conditions
            console.log('🛑 Completing interview - disabling monitoring immediately');
            this.interviewActive = false;

            // Stop interview monitoring (both systems)
            this.stopInterviewMonitoring();
            this.disableInterviewMode();

            // Stop camera and cleanup video streams
            this.stopCameraAndCleanup();

            // Track interview end time for duration calculation
            this.interviewEndTime = new Date();

            // Stop current question recording if it's a live interview
            if (this.currentSession && this.currentSession.backend_managed && this.isRecording) {
                console.log('🛑 Stopping final question recording before completion...');
                await this.stopCurrentQuestionRecording();
            }

            // Check if total interview time is too short - show Speed Racer message
            const actualInterviewDuration = this.interviewEndTime && this.interviewStartTime ?
                (this.interviewEndTime - this.interviewStartTime) : 0; // in milliseconds

            console.log('🕐 INTERVIEW DURATION CHECK:');
            console.log('📊 Actual interview duration:', actualInterviewDuration + 'ms', '(' + (actualInterviewDuration/1000).toFixed(1) + 's)');
            console.log('📊 Is duration too short (< 30s)?', actualInterviewDuration < 30000);

            if (actualInterviewDuration < 30000 && actualInterviewDuration > 0) {
                console.log('🚀 SHOWING SPEED RACER MESSAGE - INTERVIEW TOO SHORT');
                this.hideLoadingState();

                // Create a mock report with the Speed Racer message instead of scores
                const speedRacerReport = {
                    overall_performance: {
                        overall_score: 0,
                        overall_rating: 'speed_racer',
                        behavioral_score: 0,
                        communication_score: 0,
                        technical_score: 0,
                        content_accuracy_score: 0,
                        strengths: [],
                        improvement_areas: ['🚀 Whoa there, Speed Racer! Nobody can finish an interview question in 30 seconds! Even The Flash would need more time to give a proper answer! Take your time to think and provide comprehensive responses. 😂']
                    },
                    session_info: {
                        questions_answered: this.currentSession?.total_questions || 0,
                        meaningful_responses: 0,
                        analysis_note: 'Interview completed too quickly for meaningful analysis'
                    }
                };

                try {
                    this.showSpeedRacerResultsOnly(speedRacerReport);
                } catch (error) {
                    console.log('Error showing Speed Racer message:', error);
                }
                return;
            }

            // FIRST: Process the final question if it hasn't been processed yet
            console.log('🔄 Processing final question before completing interview...');
            await this.sendCurrentResponseForProcessing();

            this.showLoadingState('Generating final report from processed responses...');

            // Check if we have real-time processed responses
            const hasProcessedResponses = this.processedResponses && Object.keys(this.processedResponses).length > 0;

            console.log('🔍 DEBUG: Checking processed responses...');
            console.log('🔍 this.processedResponses:', this.processedResponses);
            console.log('🔍 hasProcessedResponses:', hasProcessedResponses);
            if (this.processedResponses) {
                console.log('🔍 Keys in processedResponses:', Object.keys(this.processedResponses));
                console.log('🔍 Number of processed responses:', Object.keys(this.processedResponses).length);
            }

            if (hasProcessedResponses) {
                console.log('✅ Using real-time processed responses for faster completion');
                console.log('📊 Processed responses available:', Object.keys(this.processedResponses).length);

                // Generate final report from already processed responses
                await this.generateFinalReportFromProcessedResponses();
                return;
            }

            // Fallback to batch processing if real-time processing failed
            console.log('⚠️ No real-time responses found, falling back to batch processing');

            // Use fallback batch processing
            await this.fallbackToBatchProcessing();

            // Cleanup
            this.cleanupInterview();

        } catch (error) {
            this.hideLoadingState();
            console.error('Error completing interview:', error);
            this.showNotification('Failed to complete interview', 'error');
            this.showBasicCompletion();
            this.cleanupInterview();
        }
    }

    async generateFinalReportFromProcessedResponses() {
        try {
            console.log('🎯 Generating final report from real-time processed responses');

            // Check if total interview time is too short - show Speed Racer message
            const actualInterviewDuration = this.interviewEndTime && this.interviewStartTime ?
                (this.interviewEndTime - this.interviewStartTime) : 0; // in milliseconds

            console.log('🕐 INTERVIEW DURATION CHECK (generateFinalReport):');
            console.log('📊 Actual interview duration:', actualInterviewDuration + 'ms', '(' + (actualInterviewDuration/1000).toFixed(1) + 's)');
            console.log('📊 Is duration too short (< 30s)?', actualInterviewDuration < 30000);

            if (actualInterviewDuration < 30000 && actualInterviewDuration > 0) {
                console.log('🚀 SHOWING SPEED RACER MESSAGE - INTERVIEW TOO SHORT');
                this.hideLoadingState();

                // Create a mock report with the Speed Racer message instead of scores
                const speedRacerReport = {
                    overall_performance: {
                        overall_score: 0,
                        overall_rating: 'speed_racer',
                        behavioral_score: 0,
                        communication_score: 0,
                        technical_score: 0,
                        content_accuracy_score: 0,
                        strengths: [],
                        improvement_areas: ['🚀 Whoa there, Speed Racer! Nobody can finish an interview question in 30 seconds! Even The Flash would need more time to give a proper answer! Take your time to think and provide comprehensive responses. 😂']
                    },
                    session_info: {
                        questions_answered: this.currentSession?.total_questions || 0,
                        meaningful_responses: 0,
                        analysis_note: 'Interview completed too quickly for meaningful analysis'
                    }
                };

                try {
                    this.showSpeedRacerResultsOnly(speedRacerReport);
                } catch (error) {
                    console.log('Error showing Speed Racer message:', error);
                }
                return;
            }

            // Send processed responses to backend for aggregation
            const formData = new FormData();
            formData.append('session_id', this.currentSession.session_id);
            formData.append('processed_responses', JSON.stringify(this.processedResponses));
            formData.append('total_questions', this.currentSession.total_questions.toString());

            // Calculate total duration from recorded responses
            const totalTime = this.recordedResponses ? this.recordedResponses.reduce((sum, response) => sum + response.duration, 0) : 0;
            formData.append('total_duration', totalTime.toString());

            console.log('📊 Sending processed data to backend for final aggregation');
            console.log('📊 Processed responses count:', Object.keys(this.processedResponses).length);

            // Create new endpoint for processing already-analyzed responses
            const response = await fetch('http://localhost:5002/api/live-interview/generate-final-report', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            // Hide loading indicator
            this.hideLoadingState();

            if (data.success) {
                console.log('✅ Final report generated successfully from processed responses');
                this.showFinalResults(data.final_report);
            } else {
                console.error('❌ Final report generation failed:', data.error);
                // Fallback to batch processing
                console.log('🔄 Falling back to batch processing');
                await this.fallbackToBatchProcessing();
            }

        } catch (error) {
            console.error('❌ Error generating final report from processed responses:', error);
            // Fallback to batch processing
            console.log('🔄 Falling back to batch processing due to error');
            await this.fallbackToBatchProcessing();
        }
    }

    async fallbackToBatchProcessing() {
        try {
            this.showLoadingState('Processing responses with batch analysis...');

            // Check if total time for all questions is under 30 seconds - skip AI analysis if so
            if (!this.recordedResponses || this.recordedResponses.length === 0) {
                this.hideLoadingState();
                this.showNotification('No responses were recorded', 'warning');
                this.showBasicCompletion();
                return;
            }

            // Use actual interview duration (more accurate than summing response durations)
            const actualInterviewDuration = this.interviewEndTime && this.interviewStartTime ?
                (this.interviewEndTime - this.interviewStartTime) : 0; // in milliseconds

            // Fallback to summing response durations if actual duration not available
            const totalTime = actualInterviewDuration > 0 ? actualInterviewDuration : 
                this.recordedResponses.reduce((sum, response) => sum + response.duration, 0);
            
            const isTotalTimeShort = totalTime < 30000; // Less than 30 seconds total

            console.log('🕐 INTERVIEW DURATION CHECK (fallbackToBatch):');
            console.log('📊 Actual interview duration:', actualInterviewDuration + 'ms', '(' + (actualInterviewDuration/1000).toFixed(1) + 's)');
            console.log('📊 Total time (calculated):', totalTime + 'ms', '(' + (totalTime/1000).toFixed(1) + 's)');
            console.log('📊 Is duration too short (< 30s)?', isTotalTimeShort);

            if (isTotalTimeShort) {
                console.log('🚀 Showing speed racer message - total time too short');
                this.hideLoadingState();

                const speedRacerReport = {
                    overall_performance: {
                        overall_score: 0,
                        overall_rating: 'speed_racer',
                        behavioral_score: 0,
                        communication_score: 0,
                        technical_score: 0,
                        content_accuracy_score: 0,
                        strengths: [],
                        improvement_areas: ['🚀 Whoa there, Speed Racer! Nobody can finish an interview question in 30 seconds! Even The Flash would need more time to give a proper answer! Take your time to think and provide comprehensive responses. 😂']
                    },
                    session_info: {
                        questions_answered: this.recordedResponses.length,
                        meaningful_responses: 0,
                        analysis_note: 'Interview completed too quickly for meaningful analysis'
                    }
                };

                this.showFinalResults(speedRacerReport);
                return;
            }

            // Continue with original batch processing logic...
            const formData = new FormData();
            formData.append('session_id', this.currentSession.session_id);
            formData.append('total_questions', this.currentSession.total_questions.toString());

            // Add each recorded response with correct question index
            for (let i = 0; i < this.recordedResponses.length; i++) {
                const response = this.recordedResponses[i];
                const questionIndex = response.questionIndex || i;
                formData.append(`response_${questionIndex}_question`, response.questionText);
                formData.append(`response_${questionIndex}_video`, response.recordingBlob, `response_${questionIndex}.webm`);
                formData.append(`response_${questionIndex}_duration`, response.duration.toString());
            }

            // Send to backend for AI analysis
            const response = await fetch('http://localhost:5002/api/live-interview/analyze-complete-interview', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            this.hideLoadingState();

            if (data.success) {
                this.showFinalResults(data.final_report);
            } else {
                console.error('AI analysis failed:', data.error);
                this.showNotification(`Analysis failed: ${data.error}`, 'error');
                this.showBasicCompletion();
            }

        } catch (error) {
            this.hideLoadingState();
            console.error('Error in batch processing fallback:', error);
            this.showNotification('Failed to complete interview analysis', 'error');
            this.showBasicCompletion();
        }
    }

    async showFinalResults(report) {
        const timeSpent = new Date() - this.interviewStartTime;
        const minutes = Math.floor(timeSpent / 60000);
        const seconds = Math.floor((timeSpent % 60000) / 1000);

        // Update time spent
        document.getElementById('timeSpent').textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;

        // Check if this is a Speed Racer case - show simplified message instead of scores
        if (report.overall_performance?.overall_rating === 'speed_racer') {
            this.showSpeedRacerResultsOnly(report);
            return;
        }

        // Check if overall interview was too short (not individual responses)
        let hasShortResponses = false;
        const totalInterviewTime = new Date() - this.interviewStartTime;
        if (totalInterviewTime < 30000) { // Only flag if entire interview < 30 seconds
            hasShortResponses = true;
        }

        // Combine all recorded responses into a single video blob for display
        let combinedVideoBlob = null;
        if (this.recordedResponses && this.recordedResponses.length > 0) {
            try {
                console.log(`📹 Preparing video display from ${this.recordedResponses.length} recorded responses`);
                
                // For live interviews, we have individual recordings per question
                // We'll use the first response's video for now (or combine all if needed)
                // In a full implementation, you might want to concatenate all videos
                if (this.recordedResponses.length === 1) {
                    combinedVideoBlob = this.recordedResponses[0].recordingBlob;
                } else {
                    // If multiple responses, use the first one (or you could combine them)
                    // For now, we'll show the first response's video
                    combinedVideoBlob = this.recordedResponses[0].recordingBlob;
                    console.log(`📹 Using first response video (${this.recordedResponses.length} total responses available)`);
                }
                
                if (combinedVideoBlob) {
                    console.log(`✅ Video blob prepared: ${(combinedVideoBlob.size / 1024 / 1024).toFixed(2)} MB`);
                }
            } catch (error) {
                console.error('Error preparing video blob:', error);
            }
        } else {
            console.warn('⚠️ No recorded responses available for video display');
        }

        // Populate detailed feedback sections
        this.populateDetailedFeedback(report, hasShortResponses);

        // Store the report and video blob for download functionality
        this.lastInterviewReport = report;
        this.lastInterviewVideoBlob = combinedVideoBlob;

        // Add video display and download button if video is available
        if (combinedVideoBlob) {
            this.addVideoDisplayToCompletion(combinedVideoBlob);
        }

        // Show completion section
        document.getElementById('interviewSession').style.display = 'none';
        document.getElementById('interviewComplete').style.display = 'block';

        // Wait a moment for elements to be rendered before populating feedback
        setTimeout(() => {
            console.log('🔄 Re-running feedback population after DOM update...');
            this.populateDetailedFeedback(report, hasShortResponses);
        }, 100);

        this.showNotification('Interview completed successfully!', 'success');
    }
    
    addVideoDisplayToCompletion(videoBlob) {
        // Use the existing video container in the gradient section instead of creating a new one
        const videoContainer = document.getElementById('videoContainer');
        if (!videoContainer) {
            console.warn('Video container not found, cannot add video display');
            return;
        }

        // Clear any existing content
        videoContainer.innerHTML = '';

        // Add video container styling and content
        videoContainer.style.cssText = `
            background: rgba(255, 255, 255, 0.1);
            padding: 1.5rem;
            border-radius: 12px;
            margin: 1.5rem 0;
            backdrop-filter: blur(10px);
            text-align: center;
        `;

        // Create header
        const header = document.createElement('h5');
        header.style.cssText = `
            margin: 0 0 1rem 0;
            color: white;
            font-size: 1.1rem;
        `;
        header.innerHTML = 'Your Interview Recording';
        videoContainer.appendChild(header);

        // Create video element
        const video = document.createElement('video');
        video.controls = true;
        video.src = URL.createObjectURL(videoBlob);
        video.style.cssText = `
            width: 100%;
            max-width: 600px;
            height: auto;
            border-radius: 12px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
            margin: 1rem 0;
        `;
        videoContainer.appendChild(video);

        // Create download instruction
        const instruction = document.createElement('p');
        instruction.style.cssText = `
            margin: 1rem 0 0 0;
            font-size: 0.9rem;
            opacity: 0.8;
            color: white;
        `;
        instruction.innerHTML = '<i class="fas fa-download"></i> Right-click the video to download your interview recording';
        videoContainer.appendChild(instruction);
    }
    
    downloadInterviewVideo(videoBlob) {
        try {
            const url = URL.createObjectURL(videoBlob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `Interview_Recording_${this.currentUser?.username || 'User'}_${new Date().toISOString().split('T')[0]}.webm`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            this.showNotification('Video download started!', 'success');
        } catch (error) {
            console.error('Error downloading video:', error);
            this.showNotification('Failed to download video', 'error');
        }
    }

    showSpeedRacerResultsOnly(report) {
        // Stop video recording and cleanup
        this.stopRecording();
        this.disableInterviewMode();
        this.cleanupInterview();

        // Show completion section
        document.getElementById('interviewSession').style.display = 'none';
        document.getElementById('interviewComplete').style.display = 'block';

        // Get the main results container and replace with Speed Racer message
        const resultsContainer = document.querySelector('.completion-content') || document.getElementById('interviewComplete');

        if (resultsContainer) {
            resultsContainer.innerHTML = `
                <div style="text-align: center; padding: 3rem; max-width: 800px; margin: 0 auto;">
                    <div style="font-size: 3rem; margin-bottom: 2rem;">🚀</div>
                    <h2 style="color: #ff6b6b; font-size: 2rem; margin-bottom: 2rem; font-weight: bold;">
                        Whoa there, Speed Racer!
                    </h2>
                    <p style="font-size: 1.3rem; line-height: 1.6; margin-bottom: 3rem; color: #2d3748;">
                        Nobody can finish an interview question in 30 seconds! Even The Flash would need more time to give a proper answer! Take your time to think and provide comprehensive responses. 😂
                    </p>
                    <button onclick="window.dashboard ? dashboard.restartToInterviewSection() : window.location.reload()" style="
                        background: linear-gradient(135deg, #667eea, #764ba2);
                        color: white;
                        border: none;
                        padding: 1rem 2rem;
                        font-size: 1.2rem;
                        border-radius: 8px;
                        cursor: pointer;
                        font-weight: bold;
                        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
                        transition: all 0.3s ease;
                    " onmouseover="this.style.transform='translateY(-2px)'" onmouseout="this.style.transform='translateY(0)'">
                        Start New Interview
                    </button>
                </div>
            `;
        }

        // Store the report for download functionality
        this.lastInterviewReport = report;

        this.showNotification('Interview completed!', 'info');
    }

    restartToInterviewSection() {
        // Reset interview state
        this.currentSession = null;
        this.currentQuestionIndex = 0;
        this.recordedResponses = [];
        this.interviewStartTime = null;

        // Hide all sections
        document.getElementById('interviewComplete').style.display = 'none';
        document.getElementById('interviewSession').style.display = 'none';

        // Show interview section
        document.getElementById('interview-section').style.display = 'block';
        document.getElementById('interviewSetup').style.display = 'block';

        // Scroll to interview section
        document.getElementById('interview-section').scrollIntoView({ behavior: 'smooth' });
    }


    populateDetailedFeedback(report, hasShortResponses = false) {
        console.log('📊 Populating detailed feedback:', report);
        console.log('📊 Checking if feedback elements exist...');

        // Check if elements exist
        const elements = {
            overallScore: document.getElementById('overallScore'),
            performanceLevel: document.getElementById('performanceLevel'),
            performanceSummary: document.getElementById('performanceSummary'),
            strengthsList: document.getElementById('strengthsList'),
            improvementsList: document.getElementById('improvementsList'),
            detailedInsights: document.getElementById('detailedInsights'),
            nextStepsList: document.getElementById('nextStepsList')
        };

        console.log('📊 Elements found:', elements);

        try {
            // Overall Performance Score and Level
            const overallScore = report.overall_performance?.overall_score ?? 0;
            console.log('📊 DEBUG: Extracting overall score:', overallScore, 'from report:', report.overall_performance);
            const performanceLevel = this.getPerformanceLevel(overallScore);
            const performanceSummary = this.getPerformanceSummary(overallScore, performanceLevel, report);

            // Update the correct overall score element
            const overallScoreElement = document.getElementById('overallScore');
            if (overallScoreElement) {
                const roundedScore = Math.round(overallScore);
                console.log('📊 DEBUG: Updating overallScore element with:', `${roundedScore}%`);
                overallScoreElement.textContent = `${roundedScore}%`;
                console.log('📊 DEBUG: Overall score element updated, current value:', overallScoreElement.textContent);
            } else {
                console.error('📊 ERROR: overallScore element not found!');
            }

            // Also update the performance percent in the detailed analysis section (if it exists)
            const performancePercentElement = document.getElementById('performancePercent');
            if (performancePercentElement) {
                const roundedScore = Math.round(overallScore);
                console.log('📊 DEBUG: Updating performancePercent element with:', `${roundedScore}%`);
                performancePercentElement.textContent = `${roundedScore}%`;
                console.log('📊 DEBUG: Performance percent element updated, current value:', performancePercentElement.textContent);
            }

            const performanceLevelElement = document.getElementById('performanceLevel');
            if (performanceLevelElement) {
                performanceLevelElement.textContent = performanceLevel;
            }

            const performanceSummaryElement = document.getElementById('performanceSummary');
            if (performanceSummaryElement) {
                performanceSummaryElement.textContent = performanceSummary;
                // Change summary text color to orange
                performanceSummaryElement.style.color = '#ff9800 !important';
            }

            // Update score circle gradient based on score
            const scoreCircle = document.querySelector('.score-circle');
            const scoreAngle = (overallScore / 100) * 360;
            const color = overallScore >= 80 ? '#4caf50' : overallScore >= 60 ? '#ff9800' : '#f44336';
            scoreCircle.style.background = `conic-gradient(${color} 0deg ${scoreAngle}deg, #e0e0e0 ${scoreAngle}deg 360deg)`;

            // Individual Category Scores
            const confidenceScore = report.overall_performance?.behavioral_score || report.overall_performance?.category_scores?.behavioral || 0;
            const communicationScore = report.overall_performance?.communication_score || report.overall_performance?.category_scores?.communication || 0;
            const technicalScore = report.overall_performance?.technical_score || report.overall_performance?.category_scores?.technical || 0;

            const confidenceElement = document.getElementById('confidenceScore');
            const communicationElement = document.getElementById('communicationScore');
            const technicalElement = document.getElementById('technicalScore');

            if (confidenceElement) confidenceElement.textContent = `${Math.round(confidenceScore)}%`;
            if (communicationElement) communicationElement.textContent = `${Math.round(communicationScore)}%`;
            if (technicalElement) technicalElement.textContent = `${Math.round(technicalScore)}%`;

            // Update Speech Analysis scores
            const fluencyScore = this.extractSpeechScore(report, 'fluency') || 0;
            const clarityScore = this.extractSpeechScore(report, 'clarity') || 0;
            const grammarScore = this.extractSpeechScore(report, 'grammar') || 0;

            const fluencyElement = document.getElementById('fluencyScore');
            const clarityElement = document.getElementById('clarityScore');
            const grammarElement = document.getElementById('grammarScore');

            if (fluencyElement) fluencyElement.textContent = `${Math.round(fluencyScore)}%`;
            if (clarityElement) clarityElement.textContent = `${Math.round(clarityScore)}%`;
            if (grammarElement) grammarElement.textContent = `${Math.round(grammarScore)}%`;

            // Update Behavioral Analysis scores
            const engagementScore = this.extractBehavioralScore(report, 'engagement') || 0;
            const composureScore = this.extractBehavioralScore(report, 'composure') || 0;
            const eyeContactScore = this.extractBehavioralScore(report, 'eyeContact') || 0;

            const engagementElement = document.getElementById('engagementScore');
            const composureElement = document.getElementById('composureScore');
            const eyeContactElement = document.getElementById('eyeContactScore');

            if (engagementElement) engagementElement.textContent = `${Math.round(engagementScore)}%`;
            if (composureElement) composureElement.textContent = `${Math.round(composureScore)}%`;
            if (eyeContactElement) eyeContactElement.textContent = `${Math.round(eyeContactScore)}%`;

            console.log('📊 Individual scores populated:', {
                confidence: confidenceScore,
                communication: communicationScore,
                technical: technicalScore,
                fluency: fluencyScore,
                clarity: clarityScore,
                grammar: grammarScore,
                engagement: engagementScore,
                composure: composureScore,
                eyeContact: eyeContactScore
            });

            // Areas of Strength
            const strengthsList = document.getElementById('strengthsList');
            const strengths = report.overall_performance?.strengths || [
                'Clear and confident communication',
                'Good technical knowledge demonstration',
                'Appropriate response timing'
            ];
            strengthsList.innerHTML = strengths.map(strength => `<li>${strength}</li>`).join('');

            // Areas for Improvement
            const improvementsList = document.getElementById('improvementsList');
            let improvements = report.overall_performance?.improvement_areas || [
                'Provide more specific examples in responses',
                'Practice explaining complex concepts more clearly',
                'Consider adding more detail to technical answers'
            ];

            // Add funny message for short responses
            if (hasShortResponses) {
                improvements.unshift('🚀 Whoa there, Speed Racer! Nobody can finish an interview question in 30 seconds! Even The Flash would need more time to give a proper answer! Take your time to think and provide comprehensive responses. 😂');
            }

            improvementsList.innerHTML = improvements.map(improvement => `<li style="${improvement.includes('Speed Racer') ? 'color: #f44336; font-weight: bold;' : ''}">${improvement}</li>`).join('');

            // Detailed Insights
            const detailedInsights = document.getElementById('detailedInsights');
            const insights = this.generateDetailedInsights(report);
            detailedInsights.innerHTML = insights;

            // Next Steps
            const nextStepsList = document.getElementById('nextStepsList');
            const nextSteps = this.generateNextSteps(report, overallScore);
            nextStepsList.innerHTML = nextSteps.map((step, index) => `<li>${step}</li>`).join('');

        } catch (error) {
            console.error('Error populating feedback:', error);
            // Show default feedback if report parsing fails
            this.showDefaultFeedback();
        }
    }

    getPerformanceLevel(score) {
        if (score >= 90) return 'Excellent Performance';
        if (score >= 80) return 'Great Performance';
        if (score >= 70) return 'Good Performance';
        if (score >= 60) return 'Fair Performance';
        return 'Needs Improvement';
    }

    getPerformanceSummary(score, level, report = null) {
        // If we have AI analysis data, generate dynamic summary
        if (report && report.overall_performance) {
            const analysis_type = report.overall_performance.analysis_type || 'unknown';
            const technical_score = report.overall_performance.technical_score || 0;
            const behavioral_score = report.overall_performance.behavioral_score || 0;
            const communication_score = report.overall_performance.communication_score || 0;
            const content_accuracy = report.overall_performance.content_accuracy_score || 0;

            console.log(`📊 Generating dynamic summary - Analysis type: ${analysis_type}`);
            console.log(`📊 Scores: Technical=${technical_score}, Behavioral=${behavioral_score}, Communication=${communication_score}, Content=${content_accuracy}`);

            // Check if this is real AI analysis
            if (['full_ai_analysis', 'automated', 'ai_enhanced', 'lightweight_ai'].includes(analysis_type)) {
                return this.generateAIBasedSummary(technical_score, behavioral_score, communication_score, content_accuracy, analysis_type);
            }
        }

        // Fallback to static summaries
        const summaries = {
            'Excellent Performance': 'Outstanding demonstration of skills and knowledge. You\'re well-prepared for interviews.',
            'Great Performance': 'Strong performance with minor areas for refinement. You\'re on the right track.',
            'Good Performance': 'Solid understanding and communication skills with room for improvement.',
            'Fair Performance': 'Basic competency demonstrated, but significant improvement needed.',
            'Needs Improvement': 'Focus on building fundamental skills and practice more extensively.'
        };
        return summaries[level] || 'Keep practicing to improve your interview skills.';
    }

    generateAIBasedSummary(technical, behavioral, communication, content, analysisType) {
        let summary = '';

        // Determine strongest area
        const scores = {
            'technical skills': technical,
            'confidence and composure': behavioral,
            'communication clarity': communication,
            'content accuracy': content
        };

        const bestArea = Object.keys(scores).reduce((a, b) => scores[a] > scores[b] ? a : b);
        const bestScore = scores[bestArea];

        // Generate opening based on best performance
        if (bestScore >= 80) {
            summary += `Strong performance in ${bestArea} (${bestScore.toFixed(1)}%). `;
        } else if (bestScore >= 60) {
            summary += `Good showing in ${bestArea} with room for growth. `;
        } else {
            summary += `Developing performance with focus needed across areas. `;
        }

        // Add specific insights based on analysis type
        if (analysisType === 'full_ai_analysis') {
            summary += 'Deep AI analysis detected patterns in speech, facial expressions, and content quality. ';
        } else if (analysisType === 'automated') {
            summary += 'Comprehensive video and audio analysis provided detailed behavioral insights. ';
        } else if (analysisType === 'ai_enhanced') {
            summary += 'Advanced content analysis evaluated answer accuracy and technical knowledge. ';
        } else {
            summary += 'Automated analysis provided key performance insights. ';
        }

        // Add improvement guidance
        const lowestArea = Object.keys(scores).reduce((a, b) => scores[a] < scores[b] ? a : b);
        const lowestScore = scores[lowestArea];

        if (lowestScore < 50) {
            summary += `Focus on improving ${lowestArea} for better results.`;
        } else if (lowestScore < 70) {
            summary += `Consider strengthening ${lowestArea} skills.`;
        } else {
            summary += 'Continue practicing to maintain consistency.';
        }

        return summary;
    }

    extractSpeechScore(report, scoreType) {
        try {
            console.log(`📊 DEBUG: Extracting ${scoreType} score from report:`, report);

            // First check overall performance for aggregated speech scores
            const overall = report.overall_performance || {};

            // The backend logs show "Avg Speech Quality: 60.4%" so let's try different mappings
            let score = 0;
            switch(scoreType) {
                case 'fluency':
                    // Try multiple possible locations for fluency data
                    score = overall.fluency_score ||
                           overall.communication_score ||
                           overall.speech_quality_score || 0;
                    break;
                case 'clarity':
                    // Speech clarity often maps to speech quality or communication
                    score = overall.clarity_score ||
                           overall.speech_quality_score ||
                           overall.communication_score || 0;
                    break;
                case 'grammar':
                    // Grammar often correlates with content accuracy or communication
                    score = overall.grammar_score ||
                           overall.content_accuracy_score ||
                           overall.communication_score || 0;
                    break;
            }

            console.log(`📊 DEBUG: Found ${scoreType} score:`, score, 'from overall performance');

            if (score > 0) {
                return Math.round(score);
            }

            // Fallback: check if we have detailed analysis with speech data
            const sessionInfo = report.session_info || {};
            const detailedResponses = sessionInfo.detailed_responses || [];

            if (detailedResponses.length > 0) {
                console.log(`📊 DEBUG: Checking detailed responses for ${scoreType}:`, detailedResponses.length, 'responses');

                // Calculate average from all responses with audio analysis
                let totalScore = 0;
                let validResponses = 0;

                detailedResponses.forEach((response, index) => {
                    const audioAnalysis = response.audio_analysis || {};
                    const speechQuality = audioAnalysis.speech_quality || {};

                    let responseScore = 0;
                    switch(scoreType) {
                        case 'fluency':
                            responseScore = speechQuality.fluency_score || audioAnalysis.fluency_score || 0;
                            break;
                        case 'clarity':
                            responseScore = speechQuality.clarity_score || audioAnalysis.clarity_score || 0;
                            break;
                        case 'grammar':
                            responseScore = speechQuality.grammar_score || audioAnalysis.grammar_score || 0;
                            break;
                    }

                    console.log(`📊 DEBUG: Response ${index} ${scoreType} score:`, responseScore);

                    if (responseScore > 0) {
                        totalScore += responseScore;
                        validResponses++;
                    }
                });

                const avgScore = validResponses > 0 ? Math.round(totalScore / validResponses) : 0;
                console.log(`📊 DEBUG: Calculated average ${scoreType} from ${validResponses} responses:`, avgScore);
                return avgScore;
            }

            console.log(`📊 DEBUG: No ${scoreType} data found, returning 0`);
            return 0;
        } catch (error) {
            console.error(`Error extracting speech score for ${scoreType}:`, error);
            return 0;
        }
    }

    extractBehavioralScore(report, scoreType) {
        try {
            // First check if we have detailed analysis with video data
            const sessionInfo = report.session_info || {};
            const detailedResponses = sessionInfo.detailed_responses || [];

            if (detailedResponses.length > 0) {
                // Calculate average from all responses with video analysis
                let totalScore = 0;
                let validResponses = 0;

                detailedResponses.forEach(response => {
                    const videoAnalysis = response.video_analysis || {};
                    const overallMetrics = videoAnalysis.overall_metrics || {};
                    const behavioralAnalysis = videoAnalysis.behavioral_analysis || {};
                    const engagementMetrics = videoAnalysis.engagement_metrics || {};

                    let score = 0;
                    switch(scoreType) {
                        case 'engagement':
                            score = engagementMetrics.overall_engagement ||
                                   overallMetrics.engagement_score ||
                                   engagementMetrics.attention_score || 0;
                            break;
                        case 'composure':
                            score = behavioralAnalysis.posture_score ||
                                   overallMetrics.professionalism_score ||
                                   (100 - (overallMetrics.nervousness_level || 0)) || 0;
                            break;
                        case 'eyeContact':
                            score = behavioralAnalysis.eye_contact_score ||
                                   overallMetrics.confidence_score || 0;
                            break;
                    }

                    if (score > 0) {
                        totalScore += score;
                        validResponses++;
                    }
                });

                return validResponses > 0 ? Math.round(totalScore / validResponses) : 0;
            }

            // Fallback to overall performance scores
            const overall = report.overall_performance || {};
            switch(scoreType) {
                case 'engagement':
                    return overall.engagement_score || overall.behavioral_score || 0;
                case 'composure':
                    return overall.professionalism_score || (100 - (overall.nervousness_level || 0)) || 0;
                case 'eyeContact':
                    return overall.confidence_score || overall.behavioral_score || 0;
                default:
                    return 0;
            }
        } catch (error) {
            console.error(`Error extracting behavioral score for ${scoreType}:`, error);
            return 0;
        }
    }

    generateDetailedInsights(report) {
        const insights = [];

        // Get actual AI analysis scores from the report
        const overall_performance = report.overall_performance || {};
        const analysis_type = overall_performance.analysis_type || 'unknown';

        console.log(`🔍 Generating detailed insights - Analysis type: ${analysis_type}`);

        // Check if we have real AI analysis
        if (['full_ai_analysis', 'automated', 'ai_enhanced', 'lightweight_ai'].includes(analysis_type)) {

            // Communication analysis from actual AI scores
            const communicationScore = overall_performance.communication_score || 0;
            const behavioralScore = overall_performance.behavioral_score || 0;
            insights.push(`<p><strong>Communication & Presence:</strong> ${this.getCommunicationInsight(communicationScore, behavioralScore)}</p>`);

            // Technical knowledge from AI content analysis
            const technicalScore = overall_performance.technical_score || 0;
            const contentScore = overall_performance.content_accuracy_score || 0;
            insights.push(`<p><strong>Technical Knowledge:</strong> ${this.getTechnicalInsight(technicalScore, contentScore)}</p>`);

            // AI Analysis Type insight
            insights.push(`<p><strong>Analysis Method:</strong> ${this.getAnalysisTypeInsight(analysis_type)}</p>`);

            // Answer quality insight (if available)
            if (report.answer_analysis_summary) {
                const answerData = report.answer_analysis_summary;
                if (answerData.analysis_enabled) {
                    insights.push(`<p><strong>Answer Quality:</strong> ${this.getAnswerQualityInsight(answerData)}</p>`);
                }
            }

        } else {
            // Fallback for non-AI analysis
            insights.push(`<p><strong>Analysis Status:</strong> Basic scoring used - complete longer responses for detailed AI analysis.</p>`);
            insights.push(`<p><strong>Recommendation:</strong> Take more time with your answers to enable comprehensive AI evaluation.</p>`);
        }

        return insights.join('');
    }

    getCommunicationInsight(commScore, behavioralScore) {
        const avgScore = (commScore + behavioralScore) / 2;

        if (avgScore >= 80) {
            return `Excellent communication (${commScore.toFixed(1)}%) and confident presence (${behavioralScore.toFixed(1)}%). Clear articulation and strong professional demeanor.`;
        } else if (avgScore >= 70) {
            return `Good communication skills with ${commScore < behavioralScore ? 'room to improve clarity' : 'good confidence'}. Consider ${commScore < 70 ? 'speaking more clearly' : 'building more confidence'}.`;
        } else if (avgScore >= 60) {
            return `Adequate communication, focus on ${commScore < 60 ? 'speaking clarity' : 'confidence building'}. Practice improves both areas.`;
        } else {
            return `Communication needs development. Focus on clear speech, confident body language, and organized thinking.`;
        }
    }

    getTechnicalInsight(techScore, contentScore) {
        const avgScore = (techScore + contentScore) / 2;

        if (avgScore >= 80) {
            return `Strong technical performance (${avgScore.toFixed(1)}%). Good knowledge depth with accurate content delivery.`;
        } else if (avgScore >= 70) {
            return `Solid technical foundation. ${contentScore < techScore ? 'Focus on answer accuracy' : 'Improve technical depth'} for better results.`;
        } else if (avgScore >= 60) {
            return `Basic technical knowledge shown. Study core concepts and practice explaining them clearly.`;
        } else {
            return `Technical skills need significant development. Review fundamentals and practice regularly.`;
        }
    }

    getAnalysisTypeInsight(analysisType) {
        const analysisDescriptions = {
            'full_ai_analysis': 'Complete AI evaluation using DeepFace facial analysis, Whisper speech recognition, Librosa audio analysis, and OpenAI content assessment.',
            'automated': 'Comprehensive AI analysis with video facial recognition and audio speech evaluation.',
            'ai_enhanced': 'Enhanced analysis including advanced content evaluation and accuracy scoring.',
            'lightweight_ai': 'Automated analysis with basic AI components for behavioral and speech assessment.'
        };

        return analysisDescriptions[analysisType] || 'Basic automated scoring applied.';
    }

    getAnswerQualityInsight(answerData) {
        const accuracy = answerData.avg_answer_accuracy || 0;
        const technical = answerData.avg_technical_accuracy || 0;
        const completeness = answerData.avg_completeness || 0;

        if (accuracy >= 80) {
            return `Excellent answer quality with ${accuracy.toFixed(1)}% accuracy. Strong technical understanding demonstrated.`;
        } else if (accuracy >= 60) {
            return `Good content quality (${accuracy.toFixed(1)}% accuracy). ${completeness < 60 ? 'Provide more complete answers.' : 'Technical accuracy is solid.'}`;
        } else {
            return `Answer accuracy needs improvement (${accuracy.toFixed(1)}%). Focus on technical correctness and completeness.`;
        }
    }


    generateNextSteps(report, overallScore) {
        // Use dynamic recommendations from backend if available
        if (report.overall_performance?.improvement_areas && report.overall_performance.improvement_areas.length > 0) {
            return report.overall_performance.improvement_areas;
        }

        // Fallback to generic recommendations if backend doesn't provide any
        const steps = [];
        if (overallScore < 70) {
            steps.push('Focus on fundamental interview skills and practice basic questions');
            steps.push('Review core technical concepts for your role');
        }
        if (overallScore < 80) {
            steps.push('Practice more technical deep-dive questions for your role');
            steps.push('Prepare specific examples using the STAR method');
        }
        steps.push('Review common behavioral interview questions');
        steps.push('Practice explaining your projects in more detail');

        return steps;
    }

    showDefaultFeedback() {
        console.log('📊 Showing default feedback...');

        // Check if elements exist
        const overallScore = document.getElementById('overallScore');
        const performanceLevel = document.getElementById('performanceLevel');
        const performanceSummary = document.getElementById('performanceSummary');

        console.log('📊 Default feedback elements:', { overallScore, performanceLevel, performanceSummary });

        // Only set defaults if elements don't already have real values
        if (overallScore && (overallScore.textContent === '0%' || overallScore.textContent.trim() === '')) {
            overallScore.textContent = '0%';
            console.log('📊 Set default overall score to 0%');
        } else if (overallScore) {
            console.log('📊 Keeping existing overall score:', overallScore.textContent);
        }

        if (performanceLevel && (performanceLevel.textContent === 'Needs Improvement' || performanceLevel.textContent.trim() === '')) {
            performanceLevel.textContent = 'Poor Performance';
            console.log('📊 Set default performance level');
        } else if (performanceLevel) {
            console.log('📊 Keeping existing performance level:', performanceLevel.textContent);
        }

        if (performanceSummary && (performanceSummary.textContent.includes('Complete your responses') || performanceSummary.textContent.trim() === '')) {
            performanceSummary.textContent = 'Interview completed too quickly without proper responses.';
            console.log('📊 Set default summary');
        } else if (performanceSummary) {
            console.log('📊 Keeping existing summary');
        }

        // Default insights
        const detailedInsights = document.getElementById('detailedInsights');
        if (detailedInsights) {
            detailedInsights.innerHTML = `
                <p><strong>Communication Style:</strong> You maintained good eye contact and spoke clearly throughout the interview.</p>
                <p><strong>Technical Knowledge:</strong> Demonstrated understanding of core concepts with room for deeper explanations.</p>
                <p><strong>Response Structure:</strong> Most answers were well-organized, consider using the STAR method for behavioral questions.</p>
            `;
        } else {
            console.error('📊 detailedInsights element not found!');
        }
    }

    showBasicCompletion() {
        // Show basic completion without AI analysis
        const timeSpent = new Date() - this.interviewStartTime;
        const minutes = Math.floor(timeSpent / 60000);
        const seconds = Math.floor((timeSpent % 60000) / 1000);

        // Update time spent
        document.getElementById('timeSpent').textContent = `${minutes}:${seconds.toString().padStart(2, '0')}`;

        // Show default feedback when AI analysis fails
        this.showDefaultFeedback();

        // Show completion section
        document.getElementById('interviewSession').style.display = 'none';
        document.getElementById('interviewComplete').style.display = 'block';

        // Wait a moment for elements to be rendered before showing default feedback
        setTimeout(() => {
            console.log('🔄 Re-running default feedback after DOM update...');
            this.showDefaultFeedback();
        }, 100);

        this.showNotification('Interview completed! Basic analysis provided.', 'info');
    }

    downloadFeedback() {
        try {
            const report = this.lastInterviewReport || {};
            const currentDate = new Date().toLocaleDateString();
            const userName = this.currentUser?.username || 'Candidate';

            // Get current feedback values from DOM
            const overallScore = document.getElementById('overallScore')?.textContent || 'N/A';
            const performanceLevel = document.getElementById('performanceLevel')?.textContent || 'Not Available';
            const performanceSummary = document.getElementById('performanceSummary')?.textContent || 'Analysis not available';

            // Collect strengths and improvements
            const strengthsElements = document.querySelectorAll('#strengthsList li');
            const strengths = Array.from(strengthsElements).map(li => li.textContent).join('\n• ');

            const improvementsElements = document.querySelectorAll('#improvementsList li');
            const improvements = Array.from(improvementsElements).map(li => li.textContent).join('\n• ');

            const nextStepsElements = document.querySelectorAll('#nextStepsList li');
            const nextSteps = Array.from(nextStepsElements).map((li, index) => `${index + 1}. ${li.textContent}`).join('\n');

            // Create comprehensive feedback text
            const feedbackText = `
INTERVIEW PERFORMANCE REPORT
Generated: ${currentDate}
Candidate: ${userName}

═════════════════════════════════════════════════════════════════

OVERALL PERFORMANCE
═════════════════════════════════════════════════════════════════
Performance Level: ${performanceLevel}
Overall Score: ${overallScore}
Summary: ${performanceSummary}

AREAS OF STRENGTH
═════════════════════════════════════════════════════════════════
• ${strengths}

AREAS FOR IMPROVEMENT
═════════════════════════════════════════════════════════════════
• ${improvements}

DETAILED INSIGHTS
═════════════════════════════════════════════════════════════════
${document.getElementById('detailedInsights').textContent.replace(/\s+/g, ' ').trim()}

RECOMMENDED NEXT STEPS
═════════════════════════════════════════════════════════════════
${nextSteps}

═════════════════════════════════════════════════════════════════
This report was generated by the Interview Practice Tool.
Use this feedback to improve your interview performance.
            `.trim();

            // Create and download the file
            const blob = new Blob([feedbackText], { type: 'text/plain' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `Interview_Feedback_${userName}_${new Date().toISOString().split('T')[0]}.txt`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);

            this.showNotification('Feedback report downloaded successfully!', 'success');

        } catch (error) {
            console.error('Error downloading feedback:', error);
            this.showNotification('Failed to download feedback report', 'error');
        }
    }

    generateDetailedFeedbackHTML(report) {
        const overallScore = report.overall_performance?.overall_score ?? 0;
        const performanceLevel = this.getPerformanceLevel(overallScore);
        const strengths = report.overall_performance?.strengths || [];
        const improvements = report.overall_performance?.improvement_areas || [];

        return `
            <div style="background: rgba(255, 255, 255, 0.1); padding: 2rem; border-radius: 12px; margin: 1.5rem 0; backdrop-filter: blur(10px); color: white;">
                <h5 style="margin: 0 0 1.5rem 0; color: white; text-align: center;">
                    <i class="fas fa-chart-bar" style="margin-right: 0.5rem;"></i>
                    Performance Analysis
                </h5>

                <!-- Overall Performance -->
                <div style="background: rgba(255, 255, 255, 0.1); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem;">
                    <h6 style="color: white; margin: 0 0 1rem 0; display: flex; align-items: center;">
                        <i class="fas fa-star" style="margin-right: 0.5rem;"></i>
                        Overall Performance
                    </h6>
                    <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                        <div style="width: 50px; height: 50px; border-radius: 50%; background: conic-gradient(#4caf50 0deg ${(overallScore/100)*360}deg, rgba(255,255,255,0.3) ${(overallScore/100)*360}deg 360deg); display: flex; align-items: center; justify-content: center; margin-right: 1rem;">
                            <div style="width: 35px; height: 35px; background: rgba(255,255,255,0.2); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; color: white; font-size: 0.8rem;">
                                ${overallScore}%
                            </div>
                        </div>
                        <div>
                            <div style="font-weight: 600; color: white; margin-bottom: 0.25rem;">${performanceLevel}</div>
                            <div style="color: rgba(255,255,255,0.8); font-size: 0.9rem;">You demonstrated solid understanding and communication skills.</div>
                        </div>
                    </div>
                </div>

                <!-- Areas of Strength -->
                <div style="background: rgba(76, 175, 80, 0.1); border: 1px solid rgba(76, 175, 80, 0.3); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem;">
                    <h6 style="color: #4caf50; margin: 0 0 1rem 0; display: flex; align-items: center;">
                        <i class="fas fa-thumbs-up" style="margin-right: 0.5rem;"></i>
                        Areas of Strength
                    </h6>
                    <ul style="margin: 0; padding-left: 1.2rem; color: white;">
                        ${strengths.map(strength => `<li style="margin-bottom: 0.5rem;">${strength}</li>`).join('')}
                    </ul>
                </div>

                <!-- Areas for Improvement -->
                <div style="background: rgba(255, 152, 0, 0.1); border: 1px solid rgba(255, 152, 0, 0.3); border-radius: 8px; padding: 1.5rem; margin-bottom: 1.5rem;">
                    <h4 style="color: #ff9800; margin: 0 0 1rem 0; display: flex; align-items: center;">
                        <i class="fas fa-lightbulb" style="margin-right: 0.5rem;"></i>
                        Areas for Improvement
                    </h4>
                    <ul style="margin: 0; padding-left: 1.2rem; color: white;">
                        ${improvements.map(improvement => `<li style="margin-bottom: 0.5rem;">${improvement}</li>`).join('')}
                    </ul>
                </div>

                <!-- Next Steps -->
                <div style="background: rgba(226, 232, 240, 0.1); border: 1px solid rgba(226, 232, 240, 0.3); border-radius: 8px; padding: 1.5rem;">
                    <h4 style="color: #e2e8f0; margin: 0 0 1rem 0; display: flex; align-items: center;">
                        <i class="fas fa-arrow-right" style="margin-right: 0.5rem;"></i>
                        Recommended Next Steps
                    </h4>
                    <ol style="margin: 0; padding-left: 1.2rem; color: white;">
                        ${(report.overall_performance?.improvement_areas || [
                            'Practice more technical deep-dive questions for your role',
                            'Prepare specific examples using the STAR method',
                            'Review common behavioral interview questions',
                            'Practice explaining your projects in more detail'
                        ]).map(area => `<li style="margin-bottom: 0.5rem;">${area}</li>`).join('')}
                    </ol>
                </div>
            </div>
        `;
    }

    enableInterviewMode() {
        this.isInterviewActive = true;
        
        // Enable fullscreen mode for interview
        this.enterFullscreenMode();
        
        // Block tab switching and navigation
        this.blockTabSwitching();
        
        // Block keyboard shortcuts
        this.blockKeyboardShortcuts();
        
        // Add visibility change listener to force focus back
        this.visibilityChangeHandler = () => this.handleVisibilityChange();
        document.addEventListener('visibilitychange', this.visibilityChangeHandler);
        
        // Prevent browser navigation
        this.beforeUnloadHandler = (e) => {
            if (this.isInterviewActive) {
                e.preventDefault();
                e.returnValue = '';
                return '';
            }
        };
        window.addEventListener('beforeunload', this.beforeUnloadHandler);
        
        // Force focus back when window loses focus
        this.blurHandler = () => this.forceFocusBack();
        window.addEventListener('blur', this.blurHandler);
        
        // Show lock mode notification
        this.showLockModeNotification();
    }

    disableInterviewMode() {
        this.isInterviewActive = false;
        this.interviewActive = false;
        
        // Exit fullscreen mode
        this.exitFullscreenMode();
        
        // Remove all event listeners
        if (this.visibilityChangeHandler) {
            document.removeEventListener('visibilitychange', this.visibilityChangeHandler);
            this.visibilityChangeHandler = null;
        }
        if (this.beforeUnloadHandler) {
            window.removeEventListener('beforeunload', this.beforeUnloadHandler);
            this.beforeUnloadHandler = null;
        }
        if (this.blurHandler) {
            window.removeEventListener('blur', this.blurHandler);
            this.blurHandler = null;
        }
        if (this.keydownHandler) {
            document.removeEventListener('keydown', this.keydownHandler);
            this.keydownHandler = null;
        }
        
        // Clear focus restoration interval
        if (this.focusInterval) {
            clearInterval(this.focusInterval);
            this.focusInterval = null;
        }
        
        // Clean up any remaining UI elements
        const lockElements = ['lockModeNotification', 'returnFocusOverlay', 'analysisLoading'];
        lockElements.forEach(id => {
            const element = document.getElementById(id);
            if (element) element.remove();
        });

        // Remove any blocked action notifications that might still be showing
        const blockedNotifications = document.querySelectorAll('div[style*="rgba(255, 107, 107"]');
        blockedNotifications.forEach(notification => {
            if (notification.textContent && notification.textContent.includes('blocked')) {
                notification.remove();
            }
        });
        
        // Force enable normal browser behavior
        document.body.style.userSelect = 'auto';
        document.body.style.pointerEvents = 'auto';
        
        console.log('Interview lock mode fully disabled');
    }

    enterFullscreenMode() {
        try {
            // Request fullscreen on the document element
            const element = document.documentElement;
            if (element.requestFullscreen) {
                element.requestFullscreen();
            } else if (element.webkitRequestFullscreen) {
                element.webkitRequestFullscreen();
            } else if (element.msRequestFullscreen) {
                element.msRequestFullscreen();
            } else if (element.mozRequestFullScreen) {
                element.mozRequestFullScreen();
            }
        } catch (error) {
            console.log('Fullscreen not supported, using alternative lock methods');
        }
    }

    exitFullscreenMode() {
        try {
            // Check if we're actually in fullscreen mode before trying to exit
            if (document.fullscreenElement || document.webkitFullscreenElement || 
                document.msFullscreenElement || document.mozFullScreenElement) {
                
                if (document.exitFullscreen) {
                    document.exitFullscreen();
                } else if (document.webkitExitFullscreen) {
                    document.webkitExitFullscreen();
                } else if (document.msExitFullscreen) {
                    document.msExitFullscreen();
                } else if (document.mozCancelFullScreen) {
                    document.mozCancelFullScreen();
                }
            }
        } catch (error) {
            console.log('Error exiting fullscreen');
        }
    }

    blockTabSwitching() {
        // Override common tab switching methods
        this.keydownHandler = (e) => {
            // Only block shortcuts if interview is actually active
            if (!this.interviewActive && !this.isInterviewActive) {
                return;
            }

            // Block Ctrl+Tab, Ctrl+Shift+Tab, Alt+Tab, Cmd+Tab
            if ((e.ctrlKey && e.key === 'Tab') ||
                (e.altKey && e.key === 'Tab') ||
                (e.metaKey && e.key === 'Tab')) {
                e.preventDefault();
                e.stopPropagation();
                this.showBlockedActionNotification('Tab switching is disabled during interview');
                return false;
            }

            // Block F11 (fullscreen toggle)
            if (e.key === 'F11') {
                e.preventDefault();
                e.stopPropagation();
                return false;
            }

            // Block common shortcuts
            this.blockCommonShortcuts(e);
        };
        
        document.addEventListener('keydown', this.keydownHandler, true);
    }

    blockKeyboardShortcuts() {
        // Additional keyboard blocking is handled in blockTabSwitching
    }

    blockCommonShortcuts(e) {
        // Only block shortcuts if interview is actually active
        if (!this.interviewActive && !this.isInterviewActive) {
            return;
        }

        const blockedShortcuts = [
            // Developer tools
            { key: 'F12' },
            { ctrl: true, shift: true, key: 'I' },
            { ctrl: true, shift: true, key: 'J' },
            { ctrl: true, shift: true, key: 'C' },
            { ctrl: true, key: 'U' },
            
            // Navigation
            { ctrl: true, key: 'L' }, // Address bar
            { ctrl: true, key: 'T' }, // New tab
            { ctrl: true, key: 'N' }, // New window
            { ctrl: true, shift: true, key: 'N' }, // Incognito
            { ctrl: true, key: 'W' }, // Close tab
            { ctrl: true, shift: true, key: 'T' }, // Reopen tab
            { ctrl: true, key: 'R' }, // Refresh
            { ctrl: true, shift: true, key: 'R' }, // Hard refresh
            { key: 'F5' }, // Refresh
            
            // Window switching
            { alt: true, key: 'Tab' },
            { alt: true, shift: true, key: 'Tab' },
            { meta: true, key: 'Tab' }, // Mac
            
            // System shortcuts
            { ctrl: true, alt: true, key: 'Delete' }, // Task manager
            { meta: true, key: 'Space' }, // Spotlight (Mac)
            { key: 'Meta' }, // Windows key
        ];

        for (const shortcut of blockedShortcuts) {
            let matches = true;
            
            if (shortcut.ctrl && !e.ctrlKey) matches = false;
            if (shortcut.alt && !e.altKey) matches = false;
            if (shortcut.shift && !e.shiftKey) matches = false;
            if (shortcut.meta && !e.metaKey) matches = false;
            if (shortcut.key && e.key !== shortcut.key) matches = false;
            
            if (matches) {
                e.preventDefault();
                e.stopPropagation();
                this.showBlockedActionNotification(`Keyboard shortcut "${e.key}" is blocked during interview`);
                return false;
            }
        }
    }

    handleVisibilityChange() {
        if (!this.isInterviewActive) return;
        
        if (document.hidden) {
            // Force focus back immediately
            setTimeout(() => {
                window.focus();
                document.body.focus();
            }, 100);
        }
    }

    forceFocusBack() {
        if (!this.isInterviewActive) return;
        
        // Continuously try to regain focus
        this.focusInterval = setInterval(() => {
            if (document.hidden || !document.hasFocus()) {
                window.focus();
                document.body.focus();
                
                // Show overlay to guide user back
                this.showReturnFocusOverlay();
            } else {
                // Focus regained, clear interval
                if (this.focusInterval) {
                    clearInterval(this.focusInterval);
                    this.focusInterval = null;
                }
                this.hideReturnFocusOverlay();
            }
        }, 500);
    }

    showLockModeNotification() {
        const lockDiv = document.createElement('div');
        lockDiv.id = 'lockModeNotification';
        lockDiv.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 1rem;
            text-align: center;
            z-index: 10000;
            font-weight: 600;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
        `;
        lockDiv.innerHTML = `
            <div style="display: flex; align-items: center; justify-content: center; gap: 0.5rem;">
                <i class="fas fa-lock"></i>
                <span>INTERVIEW LOCK MODE ACTIVE - Navigation blocked for interview integrity</span>
                <i class="fas fa-shield-alt"></i>
            </div>
        `;
        document.body.appendChild(lockDiv);
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            const notification = document.getElementById('lockModeNotification');
            if (notification) {
                notification.style.transform = 'translateY(-100%)';
                setTimeout(() => notification.remove(), 300);
            }
        }, 5000);
    }

    showBlockedActionNotification(message) {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(255, 107, 107, 0.9);
            color: white;
            padding: 1rem;
            border-radius: 8px;
            z-index: 10001;
            font-weight: 500;
            max-width: 300px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        `;
        notification.innerHTML = `
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <i class="fas fa-ban"></i>
                <span>${message}</span>
            </div>
        `;
        document.body.appendChild(notification);
        
        // Auto-remove after 3 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 3000);
    }

    showReturnFocusOverlay() {
        if (document.getElementById('returnFocusOverlay')) return;
        
        const overlay = document.createElement('div');
        overlay.id = 'returnFocusOverlay';
        overlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.9);
            color: white;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            z-index: 10002;
            text-align: center;
            animation: pulse 2s infinite;
        `;
        overlay.innerHTML = `
            <i class="fas fa-eye" style="font-size: 4rem; margin-bottom: 2rem; color: #667eea;"></i>
            <h2 style="margin-bottom: 1rem;">Return to Interview</h2>
            <p style="font-size: 1.2rem; max-width: 500px;">
                Please click on this window to return to your interview. 
                Navigation is locked for interview integrity.
            </p>
            <div style="margin-top: 2rem; padding: 1rem; background: rgba(255,255,255,0.1); border-radius: 8px;">
                <i class="fas fa-lock" style="margin-right: 0.5rem;"></i>
                Interview Lock Mode Active
            </div>
        `;
        
        // Click to return focus
        overlay.onclick = () => {
            window.focus();
            document.body.focus();
        };
        
        document.body.appendChild(overlay);
    }

    hideReturnFocusOverlay() {
        const overlay = document.getElementById('returnFocusOverlay');
        if (overlay) {
            overlay.remove();
        }
    }

    cleanupInterview() {
        // Disable interview mode security
        this.disableInterviewMode();
        
        // Stop video stream
        if (this.videoStream) {
            this.videoStream.getTracks().forEach(track => track.stop());
            this.videoStream = null;
        }
        
        // Remove video element
        const videoElement = document.getElementById('interviewVideo');
        if (videoElement) {
            videoElement.remove();
        }
        
        // Hide recording indicator
        this.hideRecordingIndicator();
        
        // Clean up lock mode and video elements
        const lockElements = ['lockModeNotification', 'returnFocusOverlay', 'analysisLoading', 'videoControls'];
        lockElements.forEach(id => {
            const element = document.getElementById(id);
            if (element) element.remove();
        });
        
        // Reset session data
        this.currentSession = null;
        this.isRecording = false;
        this.currentQuestionIndex = 0;
    }

    showLoadingState(message) {
        const loadingDiv = document.createElement('div');
        loadingDiv.id = 'analysisLoading';
        loadingDiv.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.8);
            color: white;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            z-index: 10000;
            text-align: center;
        `;
        loadingDiv.innerHTML = `
            <div class="loading-spinner" style="margin-bottom: 2rem;">
                <i class="fas fa-brain fa-3x" style="animation: pulse 2s infinite; color: #667eea;"></i>
            </div>
            <h3 style="margin-bottom: 1rem;">${message}</h3>
            <p style="max-width: 500px; opacity: 0.8;">
                Our AI is analyzing your video and audio using advanced machine learning models 
                (Whisper, DeepFace, Librosa) to provide comprehensive feedback.
            </p>
            <div style="margin-top: 2rem; font-size: 0.9rem; opacity: 0.6;">
                This process typically takes 2-5 minutes depending on interview length...
            </div>
        `;
        document.body.appendChild(loadingDiv);
        
        // Add CSS animation
        const style = document.createElement('style');
        style.textContent = `
            @keyframes pulse {
                0% { transform: scale(1); opacity: 1; }
                50% { transform: scale(1.1); opacity: 0.7; }
                100% { transform: scale(1); opacity: 1; }
            }
        `;
        document.head.appendChild(style);
    }

    hideLoadingState() {
        const loading = document.getElementById('analysisLoading');
        if (loading) {
            loading.remove();
        }
    }

    createVideoControlsOverlay() {
        const controlsDiv = document.createElement('div');
        controlsDiv.id = 'videoControls';
        controlsDiv.style.cssText = `
            position: fixed;
            top: 205px;
            right: 20px;
            width: 240px;
            background: rgba(0,0,0,0.8);
            color: white;
            padding: 0.5rem;
            border-radius: 0 0 12px 12px;
            z-index: 1001;
            display: flex;
            justify-content: center;
            gap: 1rem;
            opacity: 0;
            transition: opacity 0.3s ease;
        `;
        
        controlsDiv.innerHTML = `
            <button onclick="dashboard.toggleVideoMute()" style="background: transparent; border: none; color: white; cursor: pointer; padding: 0.25rem;">
                <i class="fas fa-microphone" id="micIcon"></i>
            </button>
            <button onclick="dashboard.toggleVideoCamera()" style="background: transparent; border: none; color: white; cursor: pointer; padding: 0.25rem;">
                <i class="fas fa-video" id="cameraIcon"></i>
            </button>
            <button onclick="dashboard.toggleVideoSize()" style="background: transparent; border: none; color: white; cursor: pointer; padding: 0.25rem;">
                <i class="fas fa-expand-alt" id="sizeIcon"></i>
            </button>
        `;
        
        document.body.appendChild(controlsDiv);
        
        // Show/hide controls on video hover
        const videoElement = document.getElementById('interviewVideo');
        videoElement.addEventListener('mouseenter', () => {
            controlsDiv.style.opacity = '1';
        });
        
        videoElement.addEventListener('mouseleave', () => {
            controlsDiv.style.opacity = '0';
        });
        
        controlsDiv.addEventListener('mouseenter', () => {
            controlsDiv.style.opacity = '1';
        });
        
        controlsDiv.addEventListener('mouseleave', () => {
            controlsDiv.style.opacity = '0';
        });
    }

    toggleVideoSize() {
        const videoElement = document.getElementById('interviewVideo');
        const controlsDiv = document.getElementById('videoControls');
        const sizeIcon = document.getElementById('sizeIcon');
        
        if (!videoElement) return;
        
        const isLarge = videoElement.style.width === '400px';
        
        if (isLarge) {
            // Make small
            videoElement.style.width = '240px';
            videoElement.style.height = '180px';
            videoElement.style.top = '20px';
            videoElement.style.right = '20px';
            controlsDiv.style.top = '205px';
            controlsDiv.style.width = '240px';
            sizeIcon.className = 'fas fa-expand-alt';
        } else {
            // Make large
            videoElement.style.width = '400px';
            videoElement.style.height = '300px';
            videoElement.style.top = '20px';
            videoElement.style.right = '20px';
            controlsDiv.style.top = '325px';
            controlsDiv.style.width = '400px';
            sizeIcon.className = 'fas fa-compress-alt';
        }
    }

    toggleVideoMute() {
        const micIcon = document.getElementById('micIcon');
        if (!this.videoStream) return;
        
        const audioTracks = this.videoStream.getAudioTracks();
        if (audioTracks.length > 0) {
            const currentState = audioTracks[0].enabled;
            audioTracks[0].enabled = !currentState;
            
            if (currentState) {
                micIcon.className = 'fas fa-microphone-slash';
                micIcon.style.color = '#ff6b6b';
                // this.showNotification('Microphone muted', 'info', 2000);
            } else {
                micIcon.className = 'fas fa-microphone';
                micIcon.style.color = 'white';
                // this.showNotification('Microphone unmuted', 'info', 2000);
            }
        }
    }

    toggleVideoCamera() {
        const cameraIcon = document.getElementById('cameraIcon');
        const videoElement = document.getElementById('interviewVideo');
        if (!this.videoStream) return;
        
        const videoTracks = this.videoStream.getVideoTracks();
        if (videoTracks.length > 0) {
            const currentState = videoTracks[0].enabled;
            videoTracks[0].enabled = !currentState;
            
            if (currentState) {
                cameraIcon.className = 'fas fa-video-slash';
                cameraIcon.style.color = '#ff6b6b';
                videoElement.style.background = '#333';
                // this.showNotification('Camera disabled', 'info', 2000);
            } else {
                cameraIcon.className = 'fas fa-video';
                cameraIcon.style.color = 'white';
                videoElement.style.background = '#000';
                // this.showNotification('Camera enabled', 'info', 2000);
            }
        }
    }

    startNewInterview() {
        // Ensure lock mode is completely disabled when starting new interview
        this.disableInterviewMode();
        
        document.getElementById('interviewComplete').style.display = 'none';
        document.getElementById('interviewSetup').style.display = 'block';
        this.currentQuestions = [];
        this.currentQuestionIndex = 0;
    }



    // Loading State Functions
    showLoadingState(message = 'Processing...') {
        // Remove existing loading indicator if any
        this.hideLoadingState();
        
        // Create loading overlay
        const loadingOverlay = document.createElement('div');
        loadingOverlay.id = 'loadingOverlay';
        loadingOverlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            z-index: 10001;
            color: white;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        `;
        
        loadingOverlay.innerHTML = `
            <div style="text-align: center;">
                <div class="loading-spinner" style="margin-bottom: 1rem;">
                    <div style="
                        width: 60px;
                        height: 60px;
                        border: 4px solid #667eea;
                        border-top: 4px solid transparent;
                        border-radius: 50%;
                        animation: spin 1s linear infinite;
                        margin: 0 auto;
                    "></div>
                </div>
                <h3 style="margin: 0 0 0.5rem 0; font-size: 1.2rem;">${message}</h3>
                <p style="margin: 0; opacity: 0.8; font-size: 0.9rem;">Please wait while we process your request...</p>
            </div>
        `;
        
        // Add CSS animation for spinner
        if (!document.getElementById('loadingStyles')) {
            const style = document.createElement('style');
            style.id = 'loadingStyles';
            style.textContent = `
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            `;
            document.head.appendChild(style);
        }
        
        document.body.appendChild(loadingOverlay);
        
        // Disable main content interaction
        const mainContent = document.querySelector('.main-content');
        if (mainContent) {
            mainContent.style.pointerEvents = 'none';
            mainContent.style.opacity = '0.5';
        }
    }
    
    hideLoadingState() {
        const loadingOverlay = document.getElementById('loadingOverlay');
        if (loadingOverlay) {
            loadingOverlay.remove();
        }
        
        // Re-enable main content interaction
        const mainContent = document.querySelector('.main-content');
        if (mainContent) {
            mainContent.style.pointerEvents = 'auto';
            mainContent.style.opacity = '1';
        }
    }

    // Utility Functions
    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
                <span>${message}</span>
            </div>
        `;

        // Add styles
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'success' ? '#d4edda' : type === 'error' ? '#f8d7da' : '#d1ecf1'};
            color: ${type === 'success' ? '#155724' : type === 'error' ? '#721c24' : '#0c5460'};
            padding: 1rem 1.5rem;
            border-radius: 8px;
            border: 1px solid ${type === 'success' ? '#c3e6cb' : type === 'error' ? '#f5c6cb' : '#bee5eb'};
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            z-index: 10000;
            opacity: 0;
            transform: translateX(100%);
            transition: all 0.3s ease;
        `;

        document.body.appendChild(notification);

        // Animate in
        setTimeout(() => {
            notification.style.opacity = '1';
            notification.style.transform = 'translateX(0)';
        }, 100);

        // Remove after 4 seconds
        setTimeout(() => {
            notification.style.opacity = '0';
            notification.style.transform = 'translateX(100%)';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, 4000);
    }

    // Logout function
    async logout() {
        try {
            const response = await fetch('/api/auth/logout', {
                method: 'POST'
            });
            
            if (response.ok) {
                window.location.href = '/';
            }
        } catch (error) {
            console.error('Logout error:', error);
        }
    }

    // 5-second delay timer methods
    startQuestionTimer() {
        console.log('🕐 Starting 5-second timer for Next Question button');
        this.questionStartTime = Date.now();

        // Clear any existing timer
        if (this.nextButtonTimer) {
            clearInterval(this.nextButtonTimer);
        }

        // Update button every second for countdown
        this.nextButtonTimer = setInterval(() => {
            this.updateNextButtonState();
        }, 1000);

        // Initial update
        this.updateNextButtonState();
    }

    canProceedToNext() {
        if (!this.questionStartTime) return true;
        const elapsed = Date.now() - this.questionStartTime;
        return elapsed >= 5000; // 5 seconds
    }

    updateNextButtonState() {
        const nextBtn = document.getElementById('nextBtn');
        if (!nextBtn) {
            console.log('❌ Next button not found');
            return;
        }

        if (!this.questionStartTime) {
            console.log('❌ No question start time');
            return;
        }

        const elapsed = Date.now() - this.questionStartTime;
        const remainingSeconds = Math.max(0, Math.ceil((5000 - elapsed) / 1000));

        // Check if we have recorded a response for this question
        const hasRecordedResponse = this.recordedResponses &&
            this.recordedResponses.some(r => r.questionIndex === this.currentQuestionIndex);

        console.log(`⏱️ Timer update: elapsed=${elapsed}ms, remaining=${remainingSeconds}s, hasResponse=${hasRecordedResponse}`);

        if (hasRecordedResponse) {
            if (remainingSeconds > 0) {
                nextBtn.textContent = `Wait ${remainingSeconds} seconds...`;
                nextBtn.disabled = true;
                nextBtn.style.opacity = '0.6';
                nextBtn.onclick = null;
                console.log(`🔒 Button disabled: "${nextBtn.textContent}"`);
            } else {
                nextBtn.textContent = 'Next Question';
                nextBtn.disabled = false;
                nextBtn.style.opacity = '1';
                nextBtn.onclick = () => this.nextQuestion();
                console.log('✅ Button enabled: Next Question');

                // Clear timer once we can proceed
                if (this.nextButtonTimer) {
                    clearInterval(this.nextButtonTimer);
                    this.nextButtonTimer = null;
                }
            }
        }
    }

    // Interview monitoring methods
    startInterviewMonitoring() {
        console.log('🔍 Starting interview monitoring...');
        this.interviewActive = true;

        // Store bound functions for proper removal later
        this.boundVisibilityChange = this.handleVisibilityChange.bind(this);
        this.boundWindowFocus = this.handleWindowFocus.bind(this);
        this.boundWindowBlur = this.handleWindowBlur.bind(this);
        this.boundKeyDown = this.handleKeyDown.bind(this);

        // Detect tab/window switching
        document.addEventListener('visibilitychange', this.boundVisibilityChange);

        // Detect window focus/blur
        window.addEventListener('focus', this.boundWindowFocus);
        window.addEventListener('blur', this.boundWindowBlur);

        // Prevent common keyboard shortcuts
        document.addEventListener('keydown', this.boundKeyDown);

        // Warn user about strict monitoring
        this.showNotification('⚠️ STRICT MODE: Tab switching will TERMINATE the interview immediately!', 'warning');
    }

    stopInterviewMonitoring() {
        console.log('🔍 Stopping interview monitoring...');
        this.interviewActive = false;

        // Remove event listeners using the stored bound functions
        if (this.boundVisibilityChange) {
            document.removeEventListener('visibilitychange', this.boundVisibilityChange);
            this.boundVisibilityChange = null;
        }
        if (this.boundWindowFocus) {
            window.removeEventListener('focus', this.boundWindowFocus);
            this.boundWindowFocus = null;
        }
        if (this.boundWindowBlur) {
            window.removeEventListener('blur', this.boundWindowBlur);
            this.boundWindowBlur = null;
        }
        if (this.boundKeyDown) {
            document.removeEventListener('keydown', this.boundKeyDown);
            this.boundKeyDown = null;
        }

        console.log('✅ All interview monitoring event listeners removed');

        // Also stop camera when monitoring stops (safety measure)
        this.stopCameraAndCleanup();
    }

    stopCameraAndCleanup() {
        console.log('📹 Stopping camera and cleaning up...');

        // Stop video stream
        if (this.videoStream) {
            this.videoStream.getTracks().forEach(track => {
                track.stop();
                console.log(`🔴 Stopped track: ${track.kind}`);
            });
            this.videoStream = null;
        }

        // Stop recording if still active
        if (this.mediaRecorder && this.isRecording) {
            this.mediaRecorder.stop();
            this.isRecording = false;
        }

        // Clear video preview
        const videoPreview = document.getElementById('videoPreview');
        if (videoPreview) {
            videoPreview.srcObject = null;
        }

        // Remove floating interview video element and controls
        const videoElement = document.getElementById('interviewVideo');
        if (videoElement) {
            videoElement.srcObject = null;
            videoElement.remove();
            console.log('🗑️ Removed floating video element');
        }

        const videoControls = document.getElementById('videoControls');
        if (videoControls) {
            videoControls.remove();
            console.log('🗑️ Removed video controls');
        }

        // Stop audio context
        if (this.audioContext) {
            this.audioContext.close();
            this.audioContext = null;
        }

        console.log('✅ Camera stopped and cleanup completed');
    }

    handleVisibilityChange() {
        if (!this.interviewActive) return;

        if (document.hidden) {
            console.log('🚨 VIOLATION: Tab switched away from interview!');
            this.tabSwitchCount++;
            this.forceInterviewExit('Tab switching detected - interview integrity compromised');
        } else {
            console.log('👁️ User returned to interview tab');
        }
    }

    handleWindowFocus() {
        if (!this.interviewActive || !this.isInterviewActive) return;
        console.log('👁️ Window focused');
    }

    handleWindowBlur() {
        if (!this.interviewActive || !this.isInterviewActive) return;
        console.log('🚨 VIOLATION: Window lost focus!');
        this.tabSwitchCount++;
        this.forceInterviewExit('Window focus lost - interview integrity compromised');
    }

    handleKeyDown(event) {
        if (!this.interviewActive || !this.isInterviewActive) return;

        // Completely block tab switching and other dangerous shortcuts
        if (
            (event.ctrlKey && event.key === 'Tab') ||           // Ctrl+Tab
            (event.ctrlKey && event.shiftKey && event.key === 'Tab') || // Ctrl+Shift+Tab
            (event.altKey && event.key === 'Tab') ||            // Alt+Tab
            (event.metaKey && event.key === 'Tab') ||           // Cmd+Tab (Mac)
            (event.ctrlKey && /^[0-9]$/.test(event.key)) ||     // Ctrl+1-9
            event.key === 'F11' ||                              // F11 (fullscreen)
            (event.ctrlKey && event.key === 'w') ||             // Ctrl+W (close tab)
            (event.ctrlKey && event.key === 'n') ||             // Ctrl+N (new window)
            (event.ctrlKey && event.key === 't') ||             // Ctrl+T (new tab)
            (event.ctrlKey && event.key === 'r') ||             // Ctrl+R (refresh)
            (event.ctrlKey && event.key === 'F5') ||            // F5 (refresh)
            (event.altKey && event.key === 'F4') ||             // Alt+F4 (close window)
            event.key === 'F12' ||                              // F12 (dev tools)
            (event.ctrlKey && event.shiftKey && event.key === 'I') || // Ctrl+Shift+I (dev tools)
            (event.ctrlKey && event.shiftKey && event.key === 'J') || // Ctrl+Shift+J (console)
            (event.ctrlKey && event.key === 'u')                // Ctrl+U (view source)
        ) {
            event.preventDefault();
            event.stopPropagation();
            event.stopImmediatePropagation();

            console.log('🚫 BLOCKED keyboard shortcut:', event.key);
            this.forceInterviewExit('Attempted to use blocked keyboard shortcut: ' + event.key);
            return false;
        }
    }

    forceInterviewExit(reason) {
        // Safety check - don't force exit if interview is already completing
        if (!this.interviewActive || !this.isInterviewActive) {
            console.log('⚠️ Ignoring forceInterviewExit - interview already inactive:', reason);
            return;
        }

        console.log('🚫 FORCING INTERVIEW EXIT:', reason);

        // Stop monitoring immediately
        this.stopInterviewMonitoring();

        // Create blocking overlay
        const exitDiv = document.createElement('div');
        exitDiv.className = 'interview-exit-forced';
        exitDiv.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.95);
            color: white;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            z-index: 999999;
            font-size: 24px;
            text-align: center;
            font-family: Arial, sans-serif;
        `;

        exitDiv.innerHTML = `
            <div style="margin-bottom: 30px; font-size: 48px;">🚫</div>
            <div style="margin-bottom: 20px; font-weight: bold; color: #ff4444;">
                INTERVIEW TERMINATED
            </div>
            <div style="font-size: 18px; margin-bottom: 20px; max-width: 600px; line-height: 1.5;">
                Reason: ${reason}<br><br>
                The interview has been automatically terminated due to a security violation.<br>
                Your progress has been saved.
            </div>
            <div style="font-size: 16px; margin-bottom: 30px; color: #ffaa44;">
                Violations detected: ${this.tabSwitchCount}
            </div>
            <button onclick="window.location.reload()" style="
                padding: 15px 30px;
                font-size: 18px;
                background: #ff4444;
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-weight: bold;
                box-shadow: 0 4px 8px rgba(0,0,0,0.3);
            ">Return to Dashboard</button>
        `;

        document.body.appendChild(exitDiv);

        // Disable all other interactions
        document.body.style.overflow = 'hidden';

        // Save violation data
        this.saveViolationData(reason);
    }

    saveViolationData(reason) {
        const violationData = {
            reason: reason,
            timestamp: new Date().toISOString(),
            tabSwitchCount: this.tabSwitchCount,
            currentQuestionIndex: this.currentQuestionIndex,
            sessionId: this.currentSession?.session_id || 'unknown'
        };

        console.log('💾 Saving violation data:', violationData);

        // Store in localStorage for now (could be sent to server)
        const existingViolations = JSON.parse(localStorage.getItem('interviewViolations') || '[]');
        existingViolations.push(violationData);
        localStorage.setItem('interviewViolations', JSON.stringify(existingViolations));
    }

    async saveInterviewResults(report) {
        try {
            const interviewDuration = this.interviewEndTime - this.interviewStartTime;
            const durationSeconds = Math.floor(interviewDuration / 1000);

            const interviewData = {
                role: this.currentSession.role,
                duration_seconds: durationSeconds,
                questions_answered: this.recordedResponses ? this.recordedResponses.length : 0,
                scores: {
                    overall_score: report.overall_performance?.overall_score || 0,
                    technical_score: report.overall_performance?.technical_score || 0,
                    behavioral_score: report.overall_performance?.behavioral_score || 0,
                    communication_score: report.overall_performance?.communication_score || 0,
                    content_accuracy_score: report.overall_performance?.content_accuracy_score || 0,
                    overall_rating: report.overall_performance?.overall_rating || 'unrated',
                    analysis_type: report.overall_performance?.analysis_type || 'simplified_scoring'
                },
                performance_data: {
                    questions_asked: this.currentQuestions ? this.currentQuestions.length : 0,
                    interview_start_time: this.interviewStartTime.toISOString(),
                    interview_end_time: this.interviewEndTime.toISOString(),
                    user_agent: navigator.userAgent,
                    strengths: report.overall_performance?.strengths || [],
                    improvement_areas: report.overall_performance?.improvement_areas || [],
                    answer_analysis: report.answer_analysis_summary || {}
                }
            };

            const response = await fetch('/api/performance/save-interview', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(interviewData)
            });

            if (response.ok) {
                const result = await response.json();
                console.log('✅ Interview results saved successfully:', result);
            } else {
                console.error('❌ Failed to save interview results:', response.statusText);
            }

        } catch (error) {
            console.error('Error saving interview results:', error);
        }
    }

    async loadPerformanceAnalysis() {
        try {
            console.log('🔄 Loading performance analysis with real-time data...');
            // Load performance statistics
            const statsResponse = await fetch('/api/performance/statistics');
            if (statsResponse.ok) {
                const stats = await statsResponse.json();
                console.log('📊 Performance statistics received:', stats);
                this.populatePerformanceOverview(stats.overall_stats);
                this.populateRecentInterviews(stats.recent_interviews);
                this.populateImprovementSuggestions(stats.recent_interviews);

                // Create charts
                this.createPerformanceTrendChart(stats.performance_trend);
                this.createScoreDistributionChart(stats.score_distribution);
                this.createRolePerformanceChart(stats.role_performance);

                // Load detailed scores for skills chart
                const detailedResponse = await fetch('/api/performance/detailed-scores');
                if (detailedResponse.ok) {
                    const detailedData = await detailedResponse.json();
                    this.createSkillsBreakdownChart(detailedData.detailed_scores);
                }
            }
        } catch (error) {
            console.error('Error loading performance analysis:', error);
        }
    }

    populatePerformanceOverview(stats) {
        if (!stats) return;

        document.getElementById('totalInterviews').textContent = stats.total_interviews || 0;
        document.getElementById('averageScore').textContent = stats.avg_overall_score ? `${Math.round(stats.avg_overall_score)}%` : '0%';
        document.getElementById('bestScore').textContent = stats.best_score ? `${Math.round(stats.best_score)}%` : '0%';

        // Calculate average duration (assuming it's in seconds, convert to minutes)
        const avgDurationMins = stats.avg_duration ? Math.round(stats.avg_duration / 60) : 0;
        document.getElementById('avgDuration').textContent = `${avgDurationMins}m`;
    }

    populateRecentInterviews(interviews) {
        const tbody = document.querySelector('#recentInterviewsTable tbody');
        tbody.innerHTML = '';

        if (!interviews || interviews.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; color: #718096;">No interview data available</td></tr>';
            return;
        }

        interviews.forEach(interview => {
            const row = document.createElement('tr');
            const date = new Date(interview.completed_at).toLocaleDateString();
            const duration = interview.duration_seconds ? `${Math.round(interview.duration_seconds / 60)}m` : 'N/A';
            const score = interview.overall_score ? Math.round(interview.overall_score) : 0;

            let scoreClass = 'score-poor';
            if (score >= 90) scoreClass = 'score-excellent';
            else if (score >= 80) scoreClass = 'score-good';
            else if (score >= 70) scoreClass = 'score-average';

            row.innerHTML = `
                <td>${date}</td>
                <td>${interview.role_name}</td>
                <td><span class="score-badge ${scoreClass}">${score}%</span></td>
                <td>${interview.overall_rating || 'N/A'}</td>
                <td>${duration}</td>
                <td>${interview.questions_answered || 0}</td>
            `;
            tbody.appendChild(row);
        });
    }

    populateImprovementSuggestions(interviews) {
        const container = document.getElementById('suggestionsContainer');

        if (!interviews || interviews.length === 0) {
            container.innerHTML = '<p style="color: #718096; text-align: center;">Complete some interviews to get personalized recommendations!</p>';
            return;
        }

        // Generate suggestions based on recent performance
        const suggestions = [
            {
                category: 'Practice Regularly',
                priority: 'medium',
                suggestion: 'Try to practice at least 2-3 interviews per week to maintain your skills.'
            },
            {
                category: 'Focus on Weak Areas',
                priority: 'high',
                suggestion: 'Review questions where you scored lower and practice similar topics.'
            },
            {
                category: 'Time Management',
                priority: 'medium',
                suggestion: 'Work on providing comprehensive answers within reasonable time limits.'
            }
        ];

        container.innerHTML = suggestions.map(suggestion => `
            <div class="suggestion-item suggestion-priority-${suggestion.priority}">
                <div class="suggestion-category">${suggestion.category}</div>
                <div class="suggestion-text">${suggestion.suggestion}</div>
            </div>
        `).join('');
    }

    createPerformanceTrendChart(trendData) {
        const ctx = document.getElementById('performanceTrendChart').getContext('2d');

        const labels = trendData?.map(d => new Date(d.date).toLocaleDateString()) || [];
        const scores = trendData?.map(d => d.avg_score) || [];

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Average Score',
                    data: scores,
                    borderColor: '#667eea',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
    }

    createScoreDistributionChart(distributionData) {
        const ctx = document.getElementById('scoreDistributionChart').getContext('2d');

        const labels = distributionData?.map(d => d.score_range) || ['No Data'];
        const counts = distributionData?.map(d => d.count) || [0];

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: counts,
                    backgroundColor: [
                        '#38a169',
                        '#667eea',
                        '#d69e2e',
                        '#e53e3e',
                        '#764ba2'
                    ],
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }

    createSkillsBreakdownChart(detailedScores) {
        const ctx = document.getElementById('skillsBreakdownChart').getContext('2d');

        if (!detailedScores || detailedScores.length === 0) {
            ctx.fillText('No skills data available', 200, 150);
            return;
        }

        // Calculate average scores for each skill
        const avgTechnical = detailedScores.reduce((sum, s) => sum + (s.technical_score || 0), 0) / detailedScores.length;
        const avgBehavioral = detailedScores.reduce((sum, s) => sum + (s.behavioral_score || 0), 0) / detailedScores.length;
        const avgCommunication = detailedScores.reduce((sum, s) => sum + (s.communication_score || 0), 0) / detailedScores.length;
        const avgContent = detailedScores.reduce((sum, s) => sum + (s.content_accuracy_score || 0), 0) / detailedScores.length;

        new Chart(ctx, {
            type: 'radar',
            data: {
                labels: ['Technical', 'Behavioral', 'Communication', 'Content Accuracy'],
                datasets: [{
                    label: 'Your Performance',
                    data: [avgTechnical, avgBehavioral, avgCommunication, avgContent],
                    backgroundColor: 'rgba(102, 126, 234, 0.2)',
                    borderColor: '#667eea',
                    borderWidth: 2,
                    pointBackgroundColor: '#667eea',
                    pointBorderColor: '#fff',
                    pointHoverBackgroundColor: '#fff',
                    pointHoverBorderColor: '#667eea'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    r: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
    }

    createRolePerformanceChart(roleData) {
        const ctx = document.getElementById('rolePerformanceChart').getContext('2d');

        const labels = roleData?.map(d => d.role_name) || ['No Data'];
        const scores = roleData?.map(d => d.avg_score) || [0];
        const colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b', '#38f9d7'];

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Average Score',
                    data: scores,
                    backgroundColor: colors.slice(0, labels.length),
                    borderColor: colors.slice(0, labels.length),
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
    }
}

// Global functions for onclick handlers
function switchSection(section) {
    dashboard.switchSection(section);
}

function logout() {
    dashboard.logout();
}

function startInterview() {
    dashboard.startInterview();
}

function showAnswer() {
    dashboard.showAnswer();
}

function previousQuestion() {
    dashboard.previousQuestion();
}

function nextQuestion() {
    dashboard.nextQuestion();
}

function startNewInterview() {
    dashboard.startNewInterview();
}

function downloadFeedback() {
    dashboard.downloadFeedback();
}

function filterRoles() {
    dashboard.filterRoles();
}

// Test function to manually trigger feedback display
function testFeedback() {
    console.log('🧪 Testing feedback display...');

    // Show interview complete section
    const interviewSession = document.getElementById('interviewSession');
    const interviewComplete = document.getElementById('interviewComplete');

    console.log('🧪 Elements found:', { interviewSession, interviewComplete });

    if (interviewSession) interviewSession.style.display = 'none';
    if (interviewComplete) {
        interviewComplete.style.display = 'block';
        console.log('🧪 Interview complete section shown');
    } else {
        console.error('🧪 interviewComplete element not found!');
        return;
    }

    // Wait and then show default feedback
    setTimeout(() => {
        console.log('🧪 Calling showDefaultFeedback...');
        dashboard.showDefaultFeedback();
    }, 100);
}

// Simpler test function that just shows the completion section
function showCompletionTest() {
    console.log('🔍 Simple completion test...');
    const complete = document.getElementById('interviewComplete');
    if (complete) {
        complete.style.display = 'block';
        console.log('✅ Completion section should now be visible');
    } else {
        console.error('❌ interviewComplete element not found');
    }
}

// Initialize dashboard when DOM is loaded
let dashboard;
document.addEventListener('DOMContentLoaded', function() {
    dashboard = new InterviewDashboard();
});