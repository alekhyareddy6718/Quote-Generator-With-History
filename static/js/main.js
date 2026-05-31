/**
 * AuraQuote Client-Side Interactions & Application Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    // --- 1. Theme Configuration & Persistence ---
    const htmlEl = document.documentElement;
    const themeToggleBtn = document.getElementById('themeToggleBtn');
    const themeIcon = document.getElementById('themeIcon');

    // Retrieve saved theme preference or default to light mode
    const activeTheme = localStorage.getItem('auraquote-theme') || 'light';
    setTheme(activeTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            const currentTheme = htmlEl.getAttribute('data-theme');
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(newTheme);
        });
    }

    function setTheme(theme) {
        htmlEl.setAttribute('data-theme', theme);
        localStorage.setItem('auraquote-theme', theme);
        
        // Update navigation toggler icons
        if (themeIcon) {
            if (theme === 'dark') {
                themeIcon.className = 'bi bi-sun-fill';
            } else {
                themeIcon.className = 'bi bi-moon-fill';
            }
        }
    }

    // --- 2. Toast Notifications Framework ---
    const toastEl = document.getElementById('appToast');
    const toastIcon = document.getElementById('toastIcon');
    const toastMessage = document.getElementById('toastMessage');
    let appToast = null;

    if (toastEl && typeof bootstrap !== 'undefined') {
        appToast = new bootstrap.Toast(toastEl, { delay: 4000 });
    }

    function showNotification(message, type = 'success') {
        if (!appToast) return;

        toastMessage.textContent = message;
        
        // Dynamic notification decoration
        if (type === 'success') {
            toastEl.className = 'toast align-items-center border-0 shadow-lg bg-success text-white';
            toastIcon.className = 'bi bi-check-circle-fill text-white fs-6';
        } else if (type === 'warning') {
            toastEl.className = 'toast align-items-center border-0 shadow-lg bg-warning text-dark';
            toastIcon.className = 'bi bi-exclamation-triangle-fill text-dark fs-6';
        } else { // 'danger' / 'error'
            toastEl.className = 'toast align-items-center border-0 shadow-lg bg-danger text-white';
            toastIcon.className = 'bi bi-x-circle-fill text-white fs-6';
        }

        appToast.show();
    }

    // --- 3. Dynamic Quote Generation System ---
    const quoteText = document.getElementById('quoteText');
    const quoteAuthor = document.getElementById('quoteAuthor');
    const quoteSourceBadge = document.getElementById('quoteSourceBadge');
    const quoteDateBadge = document.getElementById('quoteDateBadge');
    const generateQuoteBtn = document.getElementById('generateQuoteBtn');
    const copyQuoteBtn = document.getElementById('copyQuoteBtn');
    const shareTweetBtn = document.getElementById('shareTweetBtn');
    const quoteLoader = document.getElementById('quoteLoader');
    const quoteMainCard = document.getElementById('quoteMainCard');

    let currentQuoteData = null;

    // Load initial quick stats on home page load
    if (document.getElementById('quickStatTotal')) {
        updateQuickStats();
    }

    if (generateQuoteBtn) {
        generateQuoteBtn.addEventListener('click', generateNewQuote);
    }

    async function generateNewQuote() {
        if (!quoteLoader || !generateQuoteBtn) return;

        // Show glassmorphic load screen and disable trigger
        quoteLoader.classList.remove('d-none');
        generateQuoteBtn.disabled = true;

        try {
            const response = await fetch('/api/quote');
            const result = await response.json();

            if (result.success && result.data) {
                const quoteData = result.data;
                currentQuoteData = quoteData;

                // Animate text transition using simple CSS opacity fade
                if (quoteMainCard) {
                    quoteMainCard.style.opacity = '0.5';
                }

                setTimeout(() => {
                    // Update quote DOM content
                    quoteText.textContent = `"${quoteData.quote}"`;
                    quoteAuthor.textContent = quoteData.author;
                    
                    // Update timestamp badge to relative "Just Now"
                    if (quoteDateBadge) {
                        quoteDateBadge.innerHTML = `<i class="bi bi-calendar3"></i> Just Now`;
                    }

                    // Source and cache status visualization
                    if (quoteSourceBadge) {
                        if (quoteData.fallback) {
                            quoteSourceBadge.className = 'badge bg-warning text-dark shadow-sm d-flex align-items-center gap-1 py-2 px-3';
                            quoteSourceBadge.innerHTML = `<i class="bi bi-hdd-fill"></i> Offline Fallback`;
                            showNotification("Served from high-quality local cache due to API limitations.", "warning");
                        } else {
                            quoteSourceBadge.className = 'badge bg-indigo-light text-indigo shadow-sm d-flex align-items-center gap-1 py-2 px-3';
                            quoteSourceBadge.innerHTML = `<i class="bi bi-lightning-charge-fill"></i> Live API`;
                            showNotification("New quote fetched and saved to history successfully!", "success");
                        }
                    }

                    // Enable and update action utilities
                    if (copyQuoteBtn) copyQuoteBtn.disabled = false;
                    if (shareTweetBtn) {
                        shareTweetBtn.removeAttribute('disabled');
                        shareTweetBtn.classList.remove('disabled');
                        
                        // Construct tweet intent link
                        const tweetText = encodeURIComponent(`"${quoteData.quote}" — ${quoteData.author}`);
                        shareTweetBtn.href = `https://twitter.com/intent/tweet?text=${tweetText}&hashtags=AuraQuote,Inspiration`;
                    }

                    if (quoteMainCard) {
                        quoteMainCard.style.opacity = '1';
                    }
                    
                    // Refresh statistics banner numbers
                    updateQuickStats();

                }, 300);

            } else {
                showNotification(result.error || "Failed to parse API quote.", "error");
            }
        } catch (error) {
            console.error("Fetch quote error:", error);
            showNotification("Network error. Unable to establish connection to Flask server.", "error");
        } finally {
            // Hide glass loader
            quoteLoader.classList.add('d-none');
            generateQuoteBtn.disabled = false;
        }
    }

    // --- 4. Dynamic Copy-to-Clipboard Utility ---
    if (copyQuoteBtn) {
        copyQuoteBtn.addEventListener('click', () => {
            if (!currentQuoteData) return;
            
            const clipboardString = `"${currentQuoteData.quote}" — ${currentQuoteData.author}`;
            
            navigator.clipboard.writeText(clipboardString)
                .then(() => {
                    showNotification("Quote copied to clipboard!", "success");
                })
                .catch(err => {
                    console.error("Clipboard copy failure:", err);
                    showNotification("Failed to write to clipboard.", "error");
                });
        });
    }

    // --- 5. Quick Analytics Updating Logic ---
    async function updateQuickStats() {
        const totalWidget = document.getElementById('quickStatTotal');
        const authorWidget = document.getElementById('quickStatAuthors');
        
        if (!totalWidget || !authorWidget) return;

        try {
            const response = await fetch('/api/stats');
            const result = await response.json();
            
            if (result.success && result.data) {
                totalWidget.textContent = result.data.total_quotes;
                authorWidget.textContent = result.data.unique_authors;
            }
        } catch (err) {
            console.warn("Unable to fetch quick statistics updates:", err);
        }
    }

    // --- 6. Deletion Modal Trigger Parsing ---
    const deleteItemModal = document.getElementById('deleteItemModal');
    if (deleteItemModal) {
        deleteItemModal.addEventListener('show.bs.modal', (event) => {
            // Button that triggered the modal
            const button = event.relatedTarget;
            
            // Extract attributes from target button
            const quoteId = button.getAttribute('data-quote-id');
            const quoteTextSnippet = button.getAttribute('data-quote-text');
            
            // Update the modal's content
            const modalQuoteSnippet = deleteItemModal.querySelector('#deleteModalQuoteSnippet');
            const deleteForm = deleteItemModal.querySelector('#deleteItemForm');
            
            if (modalQuoteSnippet) {
                modalQuoteSnippet.textContent = quoteTextSnippet;
            }
            if (deleteForm) {
                deleteForm.action = `/delete/${quoteId}`;
            }
        });
    }
});
