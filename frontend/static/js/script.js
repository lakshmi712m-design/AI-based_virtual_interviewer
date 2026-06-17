// Form validation and login functionality
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');

    // Add forgot password click handler
    const forgotPasswordLink = document.querySelector('.forgot-password');
    if (forgotPasswordLink) {
        forgotPasswordLink.addEventListener('click', function(e) {
            e.preventDefault();
            showForgotPasswordModal(emailInput.value || '');
        });
    }

    // Form submission handler
    loginForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        if (validateForm()) {
            // Show loading state
            const submitBtn = loginForm.querySelector('.login-btn');
            const originalText = submitBtn.textContent;
            submitBtn.textContent = 'Signing In...';
            submitBtn.disabled = true;
            
            // Prepare form data
            const formData = {
                email: emailInput.value.trim(),
                password: passwordInput.value
            };
            
            // Send login request
            fetch('/api/auth/login', {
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
                    showMessage('Login successful! Redirecting...', 'success');
                    // Redirect to dashboard
                    setTimeout(() => {
                        window.location.href = '/dashboard';
                    }, 1500);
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
    emailInput.addEventListener('blur', validateEmail);
    passwordInput.addEventListener('blur', validatePassword);

    function validateForm() {
        const isEmailValid = validateEmail();
        const isPasswordValid = validatePassword();
        
        return isEmailValid && isPasswordValid;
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

});

// Global showMessage function (moved outside DOMContentLoaded scope)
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

    // Try to find login form, fallback to body
    const loginForm = document.getElementById('loginForm');
    const targetContainer = loginForm ? loginForm.parentNode : document.body;

    if (loginForm) {
        targetContainer.insertBefore(messageDiv, loginForm);
    } else {
        // For modals or other contexts
        const container = document.querySelector('.modal-content, .form-container, body');
        container.insertBefore(messageDiv, container.firstChild);
    }

    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (messageDiv.parentNode) {
            messageDiv.remove();
        }
    }, 5000);
}

// Support and contact functionality
function openSupport(type) {
    const supportMessages = {
        help: 'Help Center: Find answers to common questions and troubleshooting guides.',
        faq: 'Frequently Asked Questions: Quick answers to the most common questions.',
        tutorial: 'Getting Started: Step-by-step guide to using Interview Tool effectively.',
        feedback: 'Send Feedback: We value your input! Help us improve Interview Tool.',
        privacy: 'Privacy Policy: Learn how we protect and handle your personal information.',
        terms: 'Terms of Service: Our terms and conditions for using Interview Tool.',
        about: 'About Us: Learn more about Interview Tool and our mission.'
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

// Smooth scrolling for internal links (if any)
document.addEventListener('click', function(e) {
    if (e.target.matches('a[href^="#"]')) {
        e.preventDefault();
        const href = e.target.getAttribute('href');
        // Only try to select if href is more than just "#"
        if (href && href.length > 1) {
            const target = document.querySelector(href);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        }
    }
});

// Add some interactive effects
document.addEventListener('DOMContentLoaded', function() {
    // Add hover effects to form inputs
    const inputs = document.querySelectorAll('input[type="email"], input[type="password"]');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentNode.style.transform = 'translateY(-2px)';
            this.parentNode.style.transition = 'transform 0.2s ease';
        });
        
        input.addEventListener('blur', function() {
            this.parentNode.style.transform = 'translateY(0)';
        });
    });

    // Add loading animation for support links
    const supportLinks = document.querySelectorAll('.support-section a, .quick-links a');
    supportLinks.forEach(link => {
        link.addEventListener('click', function() {
            this.style.opacity = '0.7';
            setTimeout(() => {
                this.style.opacity = '1';
            }, 200);
        });
    });

    // Forgot password functionality
    const forgotPasswordLink = document.querySelector('.forgot-password');
    if (forgotPasswordLink) {
        forgotPasswordLink.addEventListener('click', function(e) {
            e.preventDefault();
            showForgotPasswordModal();
        });
    }
});

// Forgot password modal functionality
function showForgotPasswordModal(prefillEmail = '') {
    const modal = document.createElement('div');
    modal.id = 'forgotPasswordModal';
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(0, 0, 0, 0.5); display: flex; justify-content: center;
        align-items: center; z-index: 1000;
    `;

    modal.innerHTML = `
        <div style="background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1); max-width: 400px; width: 90%; position: relative;">
            <h3 style="margin: 0 0 1rem 0; color: #333; text-align: center;">Reset Password</h3>
            <p style="color: #666; font-size: 0.9rem; margin-bottom: 1.5rem; text-align: center;">Enter your email address and we'll send you instructions to reset your password.</p>
            <form id="forgotPasswordForm">
                <div style="margin-bottom: 1rem;">
                    <input type="email" id="resetEmail" placeholder="Enter your email" required value="${prefillEmail}" style="width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 6px; font-size: 1rem; box-sizing: border-box;">
                </div>
                <div style="display: flex; gap: 0.5rem; justify-content: flex-end;">
                    <button type="button" onclick="closeForgotPasswordModal()" style="padding: 0.75rem 1rem; border: 1px solid #ddd; background: white; border-radius: 6px; cursor: pointer;">Cancel</button>
                    <button type="submit" style="padding: 0.75rem 1rem; background: #667eea; color: white; border: none; border-radius: 6px; cursor: pointer;">Send Reset Link</button>
                </div>
            </form>
            <button onclick="closeForgotPasswordModal()" style="position: absolute; top: 10px; right: 15px; background: none; border: none; font-size: 1.5rem; cursor: pointer; color: #999;">×</button>
        </div>
    `;

    document.body.appendChild(modal);

    const form = modal.querySelector('#forgotPasswordForm');
    form.addEventListener('submit', function(e) {
        e.preventDefault();
        handleForgotPassword();
    });

    const emailInput = modal.querySelector('#resetEmail');
    emailInput.focus();
    // If prefilled, place cursor at end (only works on text inputs, not email)
    if (prefillEmail) {
        // For email inputs, just focus and select all
        setTimeout(() => {
            emailInput.select();
        }, 10);
    }
}

function closeForgotPasswordModal() {
    const modal = document.getElementById('forgotPasswordModal');
    if (modal) {
        modal.remove();
    }
}

function handleForgotPassword() {
    const emailInput = document.getElementById('resetEmail');
    const email = emailInput.value.trim();
    
    if (!email) {
        showMessage('Please enter your email address', 'error');
        return;
    }
    
    const submitBtn = document.querySelector('#forgotPasswordForm button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Sending...';
    submitBtn.disabled = true;
    
    fetch('/api/auth/forgot-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email })
    })
    .then(response => response.json())
    .then(data => {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            showMessage(data.message, 'success');
            closeForgotPasswordModal();
            
            if (data.demo_note) {
                setTimeout(() => {
                    if (confirm('Would you like to directly reset your password?')) {
                        showResetPasswordModal(email);
                    }
                }, 2000);
            }
        }
    })
    .catch(error => {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
        showMessage('Failed to send reset instructions. Please try again.', 'error');
    });
}

function showResetPasswordModal(email = '') {
    const modal = document.createElement('div');
    modal.id = 'resetPasswordModal';
    modal.style.cssText = `position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0, 0, 0, 0.5); display: flex; justify-content: center; align-items: center; z-index: 1000;`;
    
    modal.innerHTML = `
        <div style="background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1); max-width: 400px; width: 90%; position: relative;">
            <h3 style="margin: 0 0 1rem 0; color: #333; text-align: center;">Reset Password</h3>
            <p style="color: #666; font-size: 0.9rem; margin-bottom: 1.5rem; text-align: center;">Enter your email and new password to reset your account password.</p>
            <form id="resetPasswordForm">
                <input type="email" id="resetPasswordEmail" placeholder="Enter your email" value="${email}" required style="width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 6px; font-size: 1rem; margin-bottom: 1rem; box-sizing: border-box;">
                <input type="password" id="newPassword" placeholder="Enter new password" required style="width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 6px; font-size: 1rem; margin-bottom: 1rem; box-sizing: border-box;">
                <input type="password" id="confirmPassword" placeholder="Confirm new password" required style="width: 100%; padding: 0.75rem; border: 1px solid #ddd; border-radius: 6px; font-size: 1rem; margin-bottom: 1.5rem; box-sizing: border-box;">
                <div style="display: flex; gap: 0.5rem; justify-content: flex-end;">
                    <button type="button" onclick="closeResetPasswordModal()" style="padding: 0.75rem 1rem; border: 1px solid #ddd; background: white; border-radius: 6px; cursor: pointer;">Cancel</button>
                    <button type="submit" style="padding: 0.75rem 1rem; background: #667eea; color: white; border: none; border-radius: 6px; cursor: pointer;">Reset Password</button>
                </div>
            </form>
            <button onclick="closeResetPasswordModal()" style="position: absolute; top: 10px; right: 15px; background: none; border: none; font-size: 1.5rem; cursor: pointer; color: #999;">×</button>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    modal.querySelector('#resetPasswordForm').addEventListener('submit', function(e) {
        e.preventDefault();
        handleResetPassword();
    });
}

function closeResetPasswordModal() {
    const modal = document.getElementById('resetPasswordModal');
    if (modal) {
        modal.remove();
    }
}

function handleResetPassword() {
    const email = document.getElementById('resetPasswordEmail').value.trim();
    const newPassword = document.getElementById('newPassword').value;
    const confirmPassword = document.getElementById('confirmPassword').value;
    
    if (!email || !newPassword || !confirmPassword) {
        showMessage('Please fill in all fields', 'error');
        return;
    }
    
    if (newPassword !== confirmPassword) {
        showMessage('Passwords do not match', 'error');
        return;
    }
    
    if (newPassword.length < 6) {
        showMessage('Password must be at least 6 characters long', 'error');
        return;
    }
    
    const submitBtn = document.querySelector('#resetPasswordForm button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Resetting...';
    submitBtn.disabled = true;
    
    fetch('/api/auth/reset-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email, new_password: newPassword })
    })
    .then(response => response.json())
    .then(data => {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            showMessage(data.message, 'success');
            closeResetPasswordModal();
        }
    })
    .catch(error => {
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
        showMessage('Failed to reset password. Please try again.', 'error');
    });
}