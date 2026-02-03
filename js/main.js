// ========================================
// Hurry Bloom - Main JavaScript
// ========================================

// API Base URL
const API_URL = 'http://localhost:5000/api';

// DOM Elements
const navbar = document.getElementById('navbar');
const mobileMenuBtn = document.getElementById('mobileMenuBtn');
const mobileMenu = document.getElementById('mobileMenu');
const authButtons = document.getElementById('authButtons');
const userMenu = document.getElementById('userMenu');
const userName = document.getElementById('userName');
const logoutBtn = document.getElementById('logoutBtn');

// ========================================
// Utility Functions
// ========================================

// Check if user is logged in
function isLoggedIn() {
    return localStorage.getItem('token') !== null;
}

// Get current user
function getCurrentUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

// Show notification
function showNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'times-circle' : 'info-circle'}"></i>
        <span>${message}</span>
    `;
    document.body.appendChild(notification);

    setTimeout(() => {
        notification.classList.add('show');
    }, 100);

    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Format salary
function formatSalary(salary) {
    if (salary >= 100000) {
        return `₹${(salary / 100000).toFixed(1)} LPA`;
    }
    return `₹${salary.toLocaleString()}`;
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (days === 0) return 'Today';
    if (days === 1) return 'Yesterday';
    if (days < 7) return `${days} days ago`;
    if (days < 30) return `${Math.floor(days / 7)} weeks ago`;
    return date.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

// ========================================
// Navigation
// ========================================

// Navbar scroll effect
window.addEventListener('scroll', () => {
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
    } else {
        navbar.classList.remove('scrolled');
    }
});

// Mobile menu toggle
if (mobileMenuBtn) {
    mobileMenuBtn.addEventListener('click', () => {
        mobileMenuBtn.classList.toggle('active');
        mobileMenu.classList.toggle('active');
        document.body.style.overflow = mobileMenu.classList.contains('active') ? 'hidden' : '';
    });
}

// Update UI based on auth state
function updateAuthUI() {
    if (isLoggedIn()) {
        const user = getCurrentUser();
        if (authButtons) authButtons.style.display = 'none';
        if (userMenu) {
            userMenu.style.display = 'block';
            if (userName && user) {
                userName.textContent = user.name || 'User';
            }
        }
    } else {
        if (authButtons) authButtons.style.display = 'flex';
        if (userMenu) userMenu.style.display = 'none';
    }
}

// Logout
if (logoutBtn) {
    logoutBtn.addEventListener('click', (e) => {
        e.preventDefault();
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        showNotification('Logged out successfully!');
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 1000);
    });
}

// ========================================
// Featured Jobs
// ========================================

// Sample jobs data (will be replaced with API data)
const sampleJobs = [
    {
        id: 1,
        title: 'Senior Software Engineer',
        company: 'Google India',
        logo: 'G',
        location: 'Bangalore',
        salary: '2500000',
        type: 'Full-time',
        experience: 'Senior',
        postedDate: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
    },
    {
        id: 2,
        title: 'Product Manager',
        company: 'Amazon',
        logo: 'A',
        location: 'Hyderabad',
        salary: '1800000',
        type: 'Full-time',
        experience: 'Mid-Level',
        postedDate: new Date(Date.now() - 5 * 24 * 60 * 60 * 1000)
    },
    {
        id: 3,
        title: 'Data Analyst',
        company: 'Flipkart',
        logo: 'F',
        location: 'Mumbai',
        salary: '1200000',
        type: 'Full-time',
        experience: 'Fresher',
        postedDate: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000)
    },
    {
        id: 4,
        title: 'UI/UX Designer',
        company: 'Razorpay',
        logo: 'R',
        location: 'Bangalore',
        salary: '1500000',
        type: 'Remote',
        experience: 'Mid-Level',
        postedDate: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000)
    },
    {
        id: 5,
        title: 'DevOps Engineer',
        company: 'Swiggy',
        logo: 'S',
        location: 'Bangalore',
        salary: '2000000',
        type: 'Full-time',
        experience: 'Senior',
        postedDate: new Date(Date.now() - 4 * 24 * 60 * 60 * 1000)
    },
    {
        id: 6,
        title: 'Marketing Executive',
        company: 'Zomato',
        logo: 'Z',
        location: 'Delhi',
        salary: '800000',
        type: 'Full-time',
        experience: 'Fresher',
        postedDate: new Date()
    }
];

// Render featured jobs
function renderFeaturedJobs() {
    const grid = document.getElementById('featuredJobsGrid');
    if (!grid) return;

    grid.innerHTML = sampleJobs.map(job => `
        <div class="job-card glass-card">
            <div class="job-header">
                <div class="company-logo">${job.logo}</div>
                <div class="job-info">
                    <h3>${job.title}</h3>
                    <span class="company">${job.company}</span>
                </div>
            </div>
            <div class="job-tags">
                <span class="tag">${job.type}</span>
                <span class="tag">${job.experience}</span>
                <span class="tag">${job.location}</span>
            </div>
            <div class="job-meta">
                <span><i class="fas fa-rupee-sign"></i> ${formatSalary(parseInt(job.salary))}</span>
                <span><i class="fas fa-clock"></i> ${formatDate(job.postedDate)}</span>
            </div>
        </div>
    `).join('');
}

// ========================================
// Search Functionality
// ========================================

const searchBtn = document.getElementById('searchBtn');
if (searchBtn) {
    searchBtn.addEventListener('click', () => {
        const keyword = document.getElementById('searchKeyword')?.value || '';
        const location = document.getElementById('searchLocation')?.value || '';
        const salary = document.getElementById('searchSalary')?.value || '';

        const params = new URLSearchParams();
        if (keyword) params.set('keyword', keyword);
        if (location) params.set('location', location);
        if (salary) params.set('salary', salary);

        window.location.href = `jobs.html?${params.toString()}`;
    });
}

// ========================================
// API Functions
// ========================================

// API Request wrapper
async function apiRequest(endpoint, options = {}) {
    const token = localStorage.getItem('token');

    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
            ...(token && { 'Authorization': `Bearer ${token}` })
        }
    };

    try {
        const response = await fetch(`${API_URL}${endpoint}`, {
            ...defaultOptions,
            ...options,
            headers: {
                ...defaultOptions.headers,
                ...options.headers
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.message || 'Something went wrong');
        }

        return data;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// Auth APIs
const authAPI = {
    register: (userData) => apiRequest('/auth/register', {
        method: 'POST',
        body: JSON.stringify(userData)
    }),

    login: (credentials) => apiRequest('/auth/login', {
        method: 'POST',
        body: JSON.stringify(credentials)
    }),

    getProfile: () => apiRequest('/auth/profile'),

    updateProfile: (data) => apiRequest('/auth/profile', {
        method: 'PUT',
        body: JSON.stringify(data)
    })
};

// Jobs APIs
const jobsAPI = {
    getAll: (params = {}) => {
        const queryString = new URLSearchParams(params).toString();
        return apiRequest(`/jobs?${queryString}`);
    },

    getById: (id) => apiRequest(`/jobs/${id}`),

    apply: (jobId, data) => apiRequest(`/jobs/${jobId}/apply`, {
        method: 'POST',
        body: JSON.stringify(data)
    }),

    getApplications: () => apiRequest('/jobs/applications')
};

// Resume APIs
const resumeAPI = {
    upload: (formData) => fetch(`${API_URL}/resume/upload`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: formData
    }).then(res => res.json()),

    get: () => apiRequest('/resume'),

    delete: () => apiRequest('/resume', { method: 'DELETE' })
};

// ========================================
// Initialize
// ========================================

document.addEventListener('DOMContentLoaded', () => {
    updateAuthUI();
    renderFeaturedJobs();
    initSearchSuggestions();

    // Add notification styles if not present
    if (!document.getElementById('notification-styles')) {
        const style = document.createElement('style');
        style.id = 'notification-styles';
        style.textContent = `
            .notification {
                position: fixed;
                top: 100px;
                right: 20px;
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 16px 24px;
                background: var(--bg-dark);
                border: 1px solid var(--border-color);
                border-radius: var(--radius-md);
                box-shadow: var(--shadow);
                z-index: 9999;
                transform: translateX(120%);
                transition: transform 0.3s ease;
            }
            .notification.show {
                transform: translateX(0);
            }
            .notification-success {
                border-color: var(--success);
            }
            .notification-success i {
                color: var(--success);
            }
            .notification-error {
                border-color: var(--danger);
            }
            .notification-error i {
                color: var(--danger);
            }
            
            /* Search Suggestion Styles */
            .search-suggestions {
                position: absolute;
                top: 100%;
                left: 0;
                right: 0;
                background: var(--bg-card);
                border: 1px solid var(--border-color);
                border-radius: var(--radius-md);
                box-shadow: var(--shadow-lg);
                max-height: 250px;
                overflow-y: auto;
                z-index: 1000;
                display: none;
            }
            .search-suggestions.active {
                display: block;
            }
            .suggestion-item {
                padding: 12px 16px;
                cursor: pointer;
                display: flex;
                align-items: center;
                gap: 10px;
                transition: background 0.2s ease;
            }
            .suggestion-item:hover, .suggestion-item.selected {
                background: var(--bg-hover);
            }
            .suggestion-item i {
                color: var(--primary);
                font-size: 14px;
            }
            .suggestion-item span {
                color: var(--text-primary);
            }
            .search-field {
                position: relative;
            }
        `;
        document.head.appendChild(style);
    }
});

// ========================================
// Search Suggestions
// ========================================

let suggestionTimeout = null;

function initSearchSuggestions() {
    // Initialize suggestions for keyword input
    const keywordInputs = document.querySelectorAll('#searchKeyword, #filterKeyword');
    keywordInputs.forEach(input => {
        if (input) {
            setupSuggestions(input, 'keywords');
        }
    });

    // Initialize suggestions for location input
    const locationInputs = document.querySelectorAll('#searchLocation, #filterLocation');
    locationInputs.forEach(input => {
        if (input) {
            setupSuggestions(input, 'locations');
        }
    });
}

function setupSuggestions(input, type) {
    // Create suggestion container
    const container = document.createElement('div');
    container.className = 'search-suggestions';
    container.id = `${input.id}-suggestions`;
    input.parentElement.style.position = 'relative';
    input.parentElement.appendChild(container);

    let selectedIndex = -1;

    // Input event with debounce
    input.addEventListener('input', (e) => {
        clearTimeout(suggestionTimeout);
        selectedIndex = -1;

        suggestionTimeout = setTimeout(() => {
            fetchSuggestions(e.target.value, type, container);
        }, 300);
    });

    // Focus event - show suggestions
    input.addEventListener('focus', () => {
        if (container.children.length > 0) {
            container.classList.add('active');
        } else {
            fetchSuggestions(input.value, type, container);
        }
    });

    // Blur event - hide suggestions after delay
    input.addEventListener('blur', () => {
        setTimeout(() => {
            container.classList.remove('active');
        }, 200);
    });

    // Keyboard navigation
    input.addEventListener('keydown', (e) => {
        const items = container.querySelectorAll('.suggestion-item');

        if (e.key === 'ArrowDown') {
            e.preventDefault();
            selectedIndex = Math.min(selectedIndex + 1, items.length - 1);
            updateSelection(items, selectedIndex);
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            selectedIndex = Math.max(selectedIndex - 1, 0);
            updateSelection(items, selectedIndex);
        } else if (e.key === 'Enter' && selectedIndex >= 0) {
            e.preventDefault();
            const selectedItem = items[selectedIndex];
            if (selectedItem) {
                input.value = selectedItem.querySelector('span').textContent;
                container.classList.remove('active');
            }
        } else if (e.key === 'Escape') {
            container.classList.remove('active');
        }
    });
}

function updateSelection(items, index) {
    items.forEach((item, i) => {
        item.classList.toggle('selected', i === index);
    });
    if (items[index]) {
        items[index].scrollIntoView({ block: 'nearest' });
    }
}

async function fetchSuggestions(query, type, container) {
    try {
        const response = await fetch(`${API_URL}/suggestions/${type}?q=${encodeURIComponent(query)}`);

        if (!response.ok) {
            throw new Error('Failed to fetch suggestions');
        }

        const suggestions = await response.json();
        renderSuggestions(suggestions, type, container);
    } catch (error) {
        console.error('Error fetching suggestions:', error);
        // Show default suggestions on error
        const defaults = type === 'keywords'
            ? ['Software Engineer', 'Data Analyst', 'Product Manager', 'Frontend Developer', 'Backend Developer']
            : ['Remote', 'Berlin', 'Mumbai', 'Bangalore', 'Delhi'];
        renderSuggestions(defaults, type, container);
    }
}

function renderSuggestions(suggestions, type, container) {
    if (!suggestions || suggestions.length === 0) {
        container.classList.remove('active');
        return;
    }

    const icon = type === 'keywords' ? 'fa-search' : 'fa-map-marker-alt';

    container.innerHTML = suggestions.map(suggestion => `
        <div class="suggestion-item">
            <i class="fas ${icon}"></i>
            <span>${suggestion}</span>
        </div>
    `).join('');

    // Add click handlers
    container.querySelectorAll('.suggestion-item').forEach(item => {
        item.addEventListener('click', () => {
            const input = container.previousElementSibling || container.parentElement.querySelector('input');
            if (input) {
                input.value = item.querySelector('span').textContent;
            }
            container.classList.remove('active');
        });
    });

    container.classList.add('active');
}

// ========================================
// Arbeitnow API Functions
// ========================================

const arbeitnowAPI = {
    // Fetch real jobs from Arbeitnow
    getJobs: async (params = {}) => {
        try {
            const queryString = new URLSearchParams(params).toString();
            const response = await fetch(`${API_URL}/arbeitnow/jobs?${queryString}`);

            if (!response.ok) {
                throw new Error('Failed to fetch jobs');
            }

            return await response.json();
        } catch (error) {
            console.error('Arbeitnow API Error:', error);
            throw error;
        }
    },

    // Get job details
    getJob: async (slug) => {
        try {
            const response = await fetch(`${API_URL}/arbeitnow/job/${slug}`);

            if (!response.ok) {
                throw new Error('Failed to fetch job details');
            }

            return await response.json();
        } catch (error) {
            console.error('Arbeitnow API Error:', error);
            throw error;
        }
    }
};

// ========================================
// Render Featured Jobs (with Arbeitnow integration)
// ========================================

async function renderFeaturedJobs() {
    const grid = document.getElementById('featuredJobsGrid');
    if (!grid) return;

    // Show loading state
    grid.innerHTML = `
        <div class="job-card glass-card loading-card" style="grid-column: 1 / -1; text-align: center; padding: 60px;">
            <i class="fas fa-spinner fa-spin" style="font-size: 32px; color: var(--primary); margin-bottom: 16px;"></i>
            <p>Loading real jobs...</p>
        </div>
    `;

    try {
        // Try to fetch real jobs from Arbeitnow
        const data = await arbeitnowAPI.getJobs();
        const jobs = data.jobs || [];

        if (jobs.length === 0) {
            throw new Error('No jobs found');
        }

        // Render first 6 jobs
        const displayJobs = jobs.slice(0, 6);

        grid.innerHTML = displayJobs.map(job => `
            <div class="job-card glass-card" onclick="window.open('${job.url}', '_blank')">
                <div class="job-header">
                    <div class="company-logo">${(job.company_name || 'C').charAt(0).toUpperCase()}</div>
                    <div class="job-info">
                        <h3>${job.title || 'Job Title'}</h3>
                        <span class="company">${job.company_name || 'Company'}</span>
                    </div>
                </div>
                <div class="job-tags">
                    ${job.remote ? '<span class="tag">Remote</span>' : ''}
                    <span class="tag">${job.job_types && job.job_types[0] ? job.job_types[0] : 'Full-time'}</span>
                    <span class="tag">${job.location || 'Location N/A'}</span>
                </div>
                <div class="job-meta">
                    <span><i class="fas fa-building"></i> ${job.company_name || 'Company'}</span>
                    <span><i class="fas fa-clock"></i> ${formatArbeitnowDate(job.created_at)}</span>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('Failed to load Arbeitnow jobs, using sample data:', error);
        // Fallback to sample jobs
        grid.innerHTML = sampleJobs.map(job => `
            <div class="job-card glass-card">
                <div class="job-header">
                    <div class="company-logo">${job.logo}</div>
                    <div class="job-info">
                        <h3>${job.title}</h3>
                        <span class="company">${job.company}</span>
                    </div>
                </div>
                <div class="job-tags">
                    <span class="tag">${job.type}</span>
                    <span class="tag">${job.experience}</span>
                    <span class="tag">${job.location}</span>
                </div>
                <div class="job-meta">
                    <span><i class="fas fa-rupee-sign"></i> ${formatSalary(parseInt(job.salary))}</span>
                    <span><i class="fas fa-clock"></i> ${formatDate(job.postedDate)}</span>
                </div>
            </div>
        `).join('');
    }
}

// Format Arbeitnow date
function formatArbeitnowDate(timestamp) {
    if (!timestamp) return 'Recently';
    const date = new Date(timestamp * 1000);
    const now = new Date();
    const diff = now - date;
    const days = Math.floor(diff / (1000 * 60 * 60 * 24));

    if (days === 0) return 'Today';
    if (days === 1) return 'Yesterday';
    if (days < 7) return `${days} days ago`;
    if (days < 30) return `${Math.floor(days / 7)} weeks ago`;
    return date.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

// Export for use in other files
window.HurryBloom = {
    isLoggedIn,
    getCurrentUser,
    showNotification,
    formatSalary,
    formatDate,
    formatArbeitnowDate,
    authAPI,
    jobsAPI,
    resumeAPI,
    arbeitnowAPI
};

