// ═══ ElectroMart - Main JavaScript ═══

document.addEventListener('DOMContentLoaded', function() {
    
    // ─── Dark Mode Toggle ───────────────────────────────────────────
    const themeToggle = document.getElementById('themeToggle');
    const html = document.documentElement;
    const body = document.body;
    
    // Check for saved theme preference or default to light mode
    const savedTheme = localStorage.getItem('theme');
    const prefersDarkScheme = window.matchMedia('(prefers-color-scheme: dark)');
    
    // Apply saved theme or system preference on page load
    function applyTheme(theme) {
        if (theme === 'dark') {
            html.setAttribute('data-theme', 'dark');
            body.classList.add('dark-mode');
            body.classList.add('dark-theme');
        } else {
            html.removeAttribute('data-theme');
            body.classList.remove('dark-mode');
            body.classList.remove('dark-theme');
        }
        
        // Update toggle button icon
        updateToggleIcon(theme);
    }
    
    // Update toggle button icon based on theme
    function updateToggleIcon(theme) {
        const moonIcon = document.querySelector('.theme-toggle .fa-moon');
        const sunIcon = document.querySelector('.theme-toggle .fa-sun');
        
        if (moonIcon && sunIcon) {
            if (theme === 'dark') {
                moonIcon.style.display = 'block';
                sunIcon.style.display = 'none';
            } else {
                moonIcon.style.display = 'none';
                sunIcon.style.display = 'block';
            }
        }
    }
    
    // Initialize theme
    function initTheme() {
        let theme = 'light';
        
        if (savedTheme) {
            theme = savedTheme;
        } else if (prefersDarkScheme.matches) {
            theme = 'dark';
        }
        
        applyTheme(theme);
    }
    
    initTheme();
    
    // Toggle theme on button click
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            
            applyTheme(newTheme);
            localStorage.setItem('theme', newTheme);
        });
    }
    
    // Listen for system theme changes
    prefersDarkScheme.addEventListener('change', function(e) {
        if (!localStorage.getItem('theme')) {
            applyTheme(e.matches ? 'dark' : 'light');
        }
    });

    // Payment option selection - handled below with payment method
    const backToTopBtn = document.getElementById('backToTop');
    
    if (backToTopBtn) {
        window.addEventListener('scroll', function() {
            if (window.pageYOffset > 300) {
                backToTopBtn.classList.add('show');
            } else {
                backToTopBtn.classList.remove('show');
            }
        });
        
        backToTopBtn.addEventListener('click', function() {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // ─── Navbar Scroll Effect ───────────────────────────────────
    const navbar = document.getElementById('mainNavbar');
    
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.pageYOffset > 50) {
                navbar.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.1)';
            } else {
                navbar.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.08)';
            }
        });
    }

    // ─── Toggle Password Visibility ──────────────────────────────
    const togglePasswordBtns = document.querySelectorAll('.toggle-password');
    
    togglePasswordBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const input = this.parentElement.querySelector('input');
            const icon = this.querySelector('i');
            
            if (input.type === 'password') {
                input.type = 'text';
                icon.classList.remove('fa-eye');
                icon.classList.add('fa-eye-slash');
            } else {
                input.type = 'password';
                icon.classList.remove('fa-eye-slash');
                icon.classList.add('fa-eye');
            }
        });
    });

    // ─── Password Strength Indicator ─────────────────────────────
    const passwordInput = document.getElementById('password');
    const strengthBar = document.getElementById('strengthBar');
    
    if (passwordInput && strengthBar) {
        passwordInput.addEventListener('input', function() {
            const password = this.value;
            let strength = 0;
            
            if (password.length >= 6) strength += 25;
            if (password.length >= 10) strength += 25;
            if (/[A-Z]/.test(password)) strength += 25;
            if (/[0-9]/.test(password) || /[^A-Za-z0-9]/.test(password)) strength += 25;
            
            strengthBar.style.width = strength + '%';
            
            if (strength <= 25) {
                strengthBar.style.backgroundColor = '#e17055';
            } else if (strength <= 50) {
                strengthBar.style.backgroundColor = '#fdcb6e';
            } else if (strength <= 75) {
                strengthBar.style.backgroundColor = '#74b9ff';
            } else {
                strengthBar.style.backgroundColor = '#00b894';
            }
        });
    }

    // ─── Confirm Password Validation ────────────────────────────
    const registerForm = document.getElementById('registerForm');
    
    if (registerForm) {
        registerForm.addEventListener('submit', function(e) {
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm_password').value;
            
            if (password !== confirmPassword) {
                e.preventDefault();
                alert('Passwords do not match!');
                return false;
            }
            
            if (password.length < 6) {
                e.preventDefault();
                alert('Password must be at least 6 characters!');
                return false;
            }
        });
    }

    // ─── Image Preview ───────────────────────────────────────────
    const imageInput = document.getElementById('image');
    const imagePreview = document.getElementById('imagePreview');
    
    if (imageInput && imagePreview) {
        imageInput.addEventListener('change', function(e) {
            imagePreview.innerHTML = '';
            
            if (e.target.files && e.target.files[0]) {
                const reader = new FileReader();
                
                reader.onload = function(event) {
                    const img = document.createElement('img');
                    img.src = event.target.result;
                    img.style.maxWidth = '200px';
                    img.style.maxHeight = '200px';
                    img.style.borderRadius = '8px';
                    imagePreview.appendChild(img);
                };
                
                reader.readAsDataURL(e.target.files[0]);
            }
        });
    }

    // ─── Product Quantity Selector ──────────────────────────────
    const quantityInput = document.getElementById('quantity');
    
    if (quantityInput) {
        quantityInput.addEventListener('change', function() {
            const min = parseInt(this.min);
            const max = parseInt(this.max);
            let value = parseInt(this.value);
            
            if (value < min) this.value = min;
            if (value > max) this.value = max;
        });
    }

    // ─── Auto-hide Alerts ────────────────────────────────────────
    const alerts = document.querySelectorAll('.alert');
    
    alerts.forEach(alert => {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // ─── Smooth Scroll for Anchor Links ─────────────────────────
    document.querySelectorAll('a[href^=\"#\"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // ─── View Toggle (Grid/List) ─────────────────────────────────
    const viewButtons = document.querySelectorAll('[data-view]');
    const productGrid = document.getElementById('productGrid');
    
    if (viewButtons.length && productGrid) {
        viewButtons.forEach(btn => {
            btn.addEventListener('click', function() {
                const view = this.dataset.view;
                
                viewButtons.forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                
                productGrid.classList.remove('row-cols-1', 'row-cols-md-2', 'row-cols-lg-3', 'row-cols-lg-4');
                
                if (view === 'grid') {
                    productGrid.classList.add('row-cols-1', 'row-cols-md-2', 'row-cols-lg-3', 'row-cols-lg-4');
                } else {
                    productGrid.classList.add('row-cols-1');
                }
            });
        });
    }

    // ─── Sticky Navbar on Scroll ────────────────────────────────
    let lastScroll = 0;
    
    window.addEventListener('scroll', function() {
        const currentScroll = window.pageYOffset;
        
        if (currentScroll <= 0) {
            navbar.classList.remove('scroll-up');
            return;
        }
        
        if (currentScroll > lastScroll && currentScroll > 80) {
            navbar.classList.add('scroll-up');
        } else {
            navbar.classList.remove('scroll-up');
        }
        
        lastScroll = currentScroll;
    });

    // ─── Active Menu Item Highlighting ──────────────────────────
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        if (link.getAttribute('href') === currentPath) {
            link.classList.add('active');
        }
    });

    // ─── Form Validation Enhancement ─────────────────────────────
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });

    // ─── Cart Quantity Animation ─────────────────────────────────
    const addToCartBtns = document.querySelectorAll('.btn-add-cart');
    
    addToCartBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const originalText = this.innerHTML;
            
            this.innerHTML = '<i class=\"fas fa-check\"></i> Added!';
            this.classList.add('btn-success');
            this.classList.remove('btn-add-cart');
            
            setTimeout(() => {
                this.innerHTML = originalText;
                this.classList.remove('btn-success');
                this.classList.add('btn-add-cart');
            }, 1500);
        });
    });

    // ─── Lazy Loading Images ────────────────────────────────────
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src || img.src;
                    img.classList.remove('lazy');
                    imageObserver.unobserve(img);
                }
            });
        });
        
        document.querySelectorAll('img[data-src]').forEach(img => {
            imageObserver.observe(img);
        });
    }

    // ─── Category Cards Hover Effect ────────────────────────────
    const categoryCards = document.querySelectorAll('.category-card');
    
    categoryCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // ─── Search Form Enhancement ─────────────────────────────────
    const searchForm = document.querySelector('.search-form');
    
    if (searchForm) {
        searchForm.addEventListener('submit', function(e) {
            const input = this.querySelector('input[name=\"q\"]');
            if (input && input.value.trim() === '') {
                e.preventDefault();
                input.focus();
            }
        });
    }

    // ─── Product Card Quick Actions ─────────────────────────────
    const productCards = document.querySelectorAll('.product-card');
    
    productCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.querySelector('.product-overlay').style.opacity = '1';
        });
        
        card.addEventListener('mouseleave', function() {
            this.querySelector('.product-overlay').style.opacity = '0';
        });
    });

    // ─── Thumbnail Click Handler (Product Detail) ──────────────
    const thumbnails = document.querySelectorAll('.thumbnail');
    const mainImage = document.getElementById('mainProductImage');
    
    if (thumbnails.length && mainImage) {
        thumbnails.forEach(thumb => {
            thumb.addEventListener('click', function() {
                const img = this.querySelector('img');
                mainImage.src = img.src;
                
                thumbnails.forEach(t => t.classList.remove('active'));
                this.classList.add('active');
            });
        });
    }

    // ─── Profile Tabs ───────────────────────────────────────────
    const profileNavItems = document.querySelectorAll('.profile-nav-item');
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    profileNavItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            
            profileNavItems.forEach(nav => nav.classList.remove('active'));
            this.classList.add('active');
            
            const targetId = this.getAttribute('href').substring(1);
            
            tabPanes.forEach(pane => {
                pane.classList.remove('show', 'active');
            });
            
            document.getElementById(targetId).classList.add('show', 'active');
        });
    });

    // ─── Confirm Delete Actions ─────────────────────────────────
    const deleteForms = document.querySelectorAll('form[onsubmit*=\"confirm\"]');
    
    deleteForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!confirm('Are you sure you want to delete this item?')) {
                e.preventDefault();
                return false;
            }
        });
    });

    // ─── Initialize Tooltips ────────────────────────────────────
    if (typeof bootstrap !== 'undefined') {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle=\"tooltip\"]'));
        tooltipTriggerList.map(function(tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }

    // ─── Payment Method Selection ──────────────────────────────
    const paymentOptions = document.querySelectorAll('input[name=\"payment_method\"]');
    
    paymentOptions.forEach(option => {
        option.addEventListener('change', function() {
            paymentOptions.forEach(opt => {
                const label = opt.nextElementSibling;
                label.style.background = '';
                label.style.border = '';
            });
            
            if (this.checked) {
                const label = this.nextElementSibling;
                label.style.background = 'rgba(233, 69, 96, 0.1)';
                label.style.border = '2px solid var(--accent)';
            }
        });
    });

    console.log('ElectroMart JavaScript initialized successfully!');
});

// ─── Utility Functions ──────────────────────────────────────────

// Format currency
function formatCurrency(amount) {
    return '₹' + amount.toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

// Debounce function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Get URL parameters
function getUrlParameter(name) {
    const params = new URLSearchParams(window.location.search);
    return params.get(name);
}

// Update cart badge
function updateCartBadge(count) {
    const badge = document.querySelector('.cart-badge');
    if (badge) {
        badge.textContent = count;
    }
}
