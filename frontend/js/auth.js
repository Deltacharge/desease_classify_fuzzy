/**
 * Authentication Module
 * =====================
 * Handles login, registration, and guest access.
 */

// Check if already logged in
document.addEventListener('DOMContentLoaded', () => {
    const token = getToken();
    if (token) {
        window.location.href = '/dashboard';
    }
});

// ─── Tab Switching ─────────────────────────────────────────────
function switchTab(tab) {
    document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.auth-form').forEach(f => f.classList.remove('active'));

    document.getElementById(`${tab}-tab`).classList.add('active');
    document.getElementById(`${tab}-form`).classList.add('active');
}

// ─── Login ─────────────────────────────────────────────────────
async function handleLogin(event) {
    event.preventDefault();
    const btn = document.getElementById('login-btn');
    const btnText = btn.querySelector('.btn-text');

    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value;

    if (!username || !password) {
        showToast('Please fill in all fields', 'error');
        return;
    }

    // Loading state
    btnText.textContent = '';
    const spinner = document.createElement('span');
    spinner.className = 'spinner';
    btn.prepend(spinner);
    btn.disabled = true;

    try {
        const data = await apiRequest('/api/auth/login', {
            method: 'POST',
            body: JSON.stringify({ username, password }),
        });

        setToken(data.access_token);
        setUser({ username: data.username, user_id: data.user_id });

        showToast('Login successful!', 'success');
        setTimeout(() => {
            window.location.href = '/dashboard';
        }, 500);

    } catch (err) {
        showToast(err.message || 'Login failed', 'error');
        spinner.remove();
        btnText.textContent = 'Sign In';
        btn.disabled = false;
    }
}

// ─── Register ──────────────────────────────────────────────────
async function handleRegister(event) {
    event.preventDefault();
    const btn = document.getElementById('register-btn');
    const btnText = btn.querySelector('.btn-text');

    const fullName = document.getElementById('register-fullname').value.trim();
    const username = document.getElementById('register-username').value.trim();
    const email = document.getElementById('register-email').value.trim();
    const password = document.getElementById('register-password').value;

    if (!username || !email || !password) {
        showToast('Please fill in all required fields', 'error');
        return;
    }

    // Loading state
    btnText.textContent = '';
    const spinner = document.createElement('span');
    spinner.className = 'spinner';
    btn.prepend(spinner);
    btn.disabled = true;

    try {
        await apiRequest('/api/auth/register', {
            method: 'POST',
            body: JSON.stringify({
                username,
                email,
                password,
                full_name: fullName || null,
            }),
        });

        showToast('Account created! Please sign in.', 'success');
        spinner.remove();
        btnText.textContent = 'Create Account';
        btn.disabled = false;

        // Switch to login tab
        switchTab('login');
        document.getElementById('login-username').value = username;

    } catch (err) {
        showToast(err.message || 'Registration failed', 'error');
        spinner.remove();
        btnText.textContent = 'Create Account';
        btn.disabled = false;
    }
}

// ─── Guest Mode ────────────────────────────────────────────────
function skipLogin() {
    setUser({ username: 'Guest', user_id: null });
    window.location.href = '/dashboard';
}
