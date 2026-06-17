// Signup form validation and functionality
document.addEventListener('DOMContentLoaded', function() {
    const signupForm = document.getElementById('signupForm');
    const usernameInput = document.getElementById('username');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    const termsCheckbox = document.getElementById('terms');

    // Form submission handler
    signupForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        if (validateForm()) {
            // Show loading state
            const submitBtn = signupForm.querySelector('.login-btn');
            const originalText = submitBtn.textContent;
            submitBtn.textContent = 'Creating Account...';
            submitBtn.disabled = true;
            
            // Prepare form data
            const formData = {
                username: usernameInput.value.trim(),
                email: emailInput.value.trim(),
                password: passwordInput.value
            };
            
            // Send signup request
            fetch('/api/auth/signup', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            })
            .then(response => response.json())
            .then(data => {
                // Reset button state
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
                
                if (data.error) {
                    showMessage(data.error, 'error');
                } else {
                    showMessage('Account created successfully! You can now sign in.', 'success');
                    // Redirect to login page after 2 seconds
                    setTimeout(() => {
                        window.location.href = '/';
                    }, 2000);
                }
            })
            .catch(error => {
                // Reset button state
                submitBtn.textContent = originalText;
                submitBtn.disabled = false;
                showMessage('Network error. Please try again.', 'error');
                console.error('Error:', error);
            });
        }
    });

    // Real-time validation
    usernameInput.addEventListener('blur', validateUsername);
    emailInput.addEventListener('blur', validateEmail);
    passwordInput.addEventListener('blur', validatePassword);
    confirmPasswordInput.addEventListener('blur', validateConfirmPassword);
    termsCheckbox.addEventListener('change', validateTerms);

    function validateForm() {
        const isUsernameValid = validateUsername();
        const isEmailValid = validateEmail();
        const isPasswordValid = validatePassword();
        const isConfirmPasswordValid = validateConfirmPassword();
        const isTermsValid = validateTerms();
        
        return isUsernameValid && isEmailValid && isPasswordValid && isConfirmPasswordValid && isTermsValid;
    }

    function validateUsername() {
        const username = usernameInput.value.trim();
        
        clearFieldError(usernameInput);
        
        if (!username) {
            showFieldError(usernameInput, 'Username is required');
            return false;
        }
        
        if (username.length < 3) {
            showFieldError(usernameInput, 'Username must be at least 3 characters');
            return false;
        }
        
        if (username.length > 50) {
            showFieldError(usernameInput, 'Username must be less than 50 characters');
            return false;
        }
        
        // Check for valid characters (letters, numbers, underscores, hyphens)
        if (!/^[a-zA-Z0-9_-]+$/.test(username)) {
            showFieldError(usernameInput, 'Username can only contain letters, numbers, underscores, and hyphens');
            return false;
        }
        
        return true;
    }

    function validateEmail() {
        const email = emailInput.value.trim();
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        
        clearFieldError(emailInput);
        
        if (!email) {
            showFieldError(emailInput, 'Email is required');
            return false;
        }
        
        if (!emailRegex.test(email)) {
            showFieldError(emailInput, 'Please enter a valid email address');
            return false;
        }
        
        return true;
    }

    function validatePassword() {
        const password = passwordInput.value;
        
        clearFieldError(passwordInput);
        
        if (!password) {
            showFieldError(passwordInput, 'Password is required');
            return false;
        }
        
        if (password.length < 6) {
            showFieldError(passwordInput, 'Password must be at least 6 characters');
            return false;
        }
        
        // Check for at least one letter
        if (!/[a-zA-Z]/.test(password)) {
            showFieldError(passwordInput, 'Password must contain at least one letter');
            return false;
        }
        
        // Check for at least one number
        if (!/\d/.test(password)) {
            showFieldError(passwordInput, 'Password must contain at least one number');
            return false;
        }
        
        return true;
    }

    function validateConfirmPassword() {
        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;
        
        clearFieldError(confirmPasswordInput);
        
        if (!confirmPassword) {
            showFieldError(confirmPasswordInput, 'Please confirm your password');
            return false;
        }
        
        if (password !== confirmPassword) {
            showFieldError(confirmPasswordInput, 'Passwords do not match');
            return false;
        }
        
        return true;
    }

    function validateTerms() {
        clearFieldError(termsCheckbox);
        
        if (!termsCheckbox.checked) {
            showFieldError(termsCheckbox, 'You must agree to the Terms of Service');
            return false;
        }
        
        return true;
    }

    function showFieldError(field, message) {
        field.style.borderColor = '#e74c3c';
        
        // Remove existing error message
        const existingError = field.parentNode.querySelector('.error-message');
        if (existingError) {
            existingError.remove();
        }
        
        // Add new error message
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.style.color = '#e74c3c';
        errorDiv.style.fontSize = '0.8rem';
        errorDiv.style.marginTop = '5px';
        errorDiv.textContent = message;
        
        field.parentNode.appendChild(errorDiv);
    }

    function clearFieldError(field) {
        field.style.borderColor = '#e1e5e9';
        
        const errorMessage = field.parentNode.querySelector('.error-message');
        if (errorMessage) {
            errorMessage.remove();
        }
    }

    function showMessage(message, type) {
        // Remove existing messages
        const existingMessage = document.querySelector('.form-message');
        if (existingMessage) {
            existingMessage.remove();
        }
        
        // Create new message
        const messageDiv = document.createElement('div');
        messageDiv.className = 'form-message';
        messageDiv.style.padding = '12px';
        messageDiv.style.borderRadius = '5px';
        messageDiv.style.marginBottom = '20px';
        messageDiv.style.textAlign = 'center';
        messageDiv.style.fontWeight = '500';
        
        if (type === 'success') {
            messageDiv.style.backgroundColor = '#d4edda';
            messageDiv.style.color = '#155724';
            messageDiv.style.border = '1px solid #c3e6cb';
        } else if (type === 'error') {
            messageDiv.style.backgroundColor = '#f8d7da';
            messageDiv.style.color = '#721c24';
            messageDiv.style.border = '1px solid #f5c6cb';
        }
        
        messageDiv.textContent = message;
        
        // Insert message before the form
        signupForm.parentNode.insertBefore(messageDiv, signupForm);
        
        // Auto-remove after 5 seconds for error messages
        if (type === 'error') {
            setTimeout(() => {
                if (messageDiv.parentNode) {
                    messageDiv.remove();
                }
            }, 5000);
        }
    }

    // Add interactive effects
    const inputs = document.querySelectorAll('input[type="text"], input[type="email"], input[type="password"]');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentNode.style.transform = 'translateY(-2px)';
            this.parentNode.style.transition = 'transform 0.2s ease';
        });
        
        input.addEventListener('blur', function() {
            this.parentNode.style.transform = 'translateY(0)';
        });
    });
});

// Support and contact functionality (reuse from login.js)
function openSupport(type) {
    const supportMessages = {
        help: 'Help Center: Find answers to common questions and troubleshooting guides.',
        faq: 'Frequently Asked Questions: Quick answers to the most common questions.',
        tutorial: 'Getting Started: Step-by-step guide to using Interview Tool effectively.',
        feedback: 'Send Feedback: We value your input! Help us improve Interview Tool.',
        privacy: 'Privacy Policy: Learn how we protect and handle your personal information.',
        terms: 'Terms of Service: By creating an account, you agree to our terms and conditions for using Interview Tool. This includes responsible use of the platform and respect for intellectual property.',
        about: 'About Us: Learn more about Interview Tool and our mission to help people succeed in interviews.'
    };

    const message = supportMessages[type] || 'Support information not available.';
    
    // Create modal overlay
    const overlay = document.createElement('div');
    overlay.className = 'support-modal-overlay';
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 1000;
    `;

    // Create modal content
    const modal = document.createElement('div');
    modal.className = 'support-modal';
    modal.style.cssText = `
        background: white;
        padding: 30px;
        border-radius: 10px;
        max-width: 500px;
        width: 90%;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    `;

    modal.innerHTML = `
        <h3 style="color: #667eea; margin-bottom: 15px; text-transform: capitalize;">${type.replace(/([A-Z])/g, ' $1').trim()}</h3>
        <p style="margin-bottom: 20px; line-height: 1.6; color: #555;">${message}</p>
        <div style="text-align: center;">
            <button onclick="closeSupportModal()" style="
                background: #667eea;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 1rem;
            ">Close</button>
        </div>
    `;

    overlay.appendChild(modal);
    document.body.appendChild(overlay);

    // Close modal when clicking overlay
    overlay.addEventListener('click', function(e) {
        if (e.target === overlay) {
            closeSupportModal();
        }
    });
}

function closeSupportModal() {
    const overlay = document.querySelector('.support-modal-overlay');
    if (overlay) {
        overlay.remove();
    }
}

// Close modal with Escape key
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeSupportModal();
    }
});