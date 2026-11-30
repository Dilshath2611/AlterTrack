/**
 * AlterTrack Client Application Script
 */

document.addEventListener('DOMContentLoaded', function () {
    // ---------------------------------------------------------
    // 1. Live Amount & Balance Calculator in Order Form
    // ---------------------------------------------------------
    const totalInput = document.getElementById('total_amount');
    const advanceInput = document.getElementById('advance_amount');
    const balanceDisplay = document.getElementById('balance_display');

    function updateBalance() {
        if (!totalInput || !advanceInput || !balanceDisplay) return;
        const total = parseFloat(totalInput.value) || 0;
        const advance = parseFloat(advanceInput.value) || 0;
        const balance = Math.max(0, total - advance);
        balanceDisplay.textContent = '₹' + balance.toLocaleString('en-IN', { minimumFractionDigits: 2 });
    }

    if (totalInput && advanceInput) {
        totalInput.addEventListener('input', updateBalance);
        advanceInput.addEventListener('input', updateBalance);
    }

    // ---------------------------------------------------------
    // 2. Interactive Phase Simulator on Landing Page
    // ---------------------------------------------------------
    const phaseButtons = document.querySelectorAll('[data-simulate-phase]');
    const phaseLabel = document.getElementById('simulation-stage-label');
    const phaseDescription = document.getElementById('simulation-stage-desc');
    const phaseBadge = document.getElementById('simulation-badge');

    const phaseData = {
        'intake': {
            title: 'Intake & Chalk Marks',
            desc: 'Docket registered at boutique counter with measurements and styling notes.',
            badge: 'Intake Registered'
        },
        'cutting': {
            title: 'Cutting & Seam Prep',
            desc: 'Fabric chalk marks confirmed. Shears and precision cuts in progress.',
            badge: 'On Cutting Table'
        },
        'sewing': {
            title: 'In Sewing & Basting',
            desc: 'Artisan canvas construction, hand basting, and needlework.',
            badge: 'In Sewing'
        },
        'pressing': {
            title: 'Steam Pressing & Shaping',
            desc: 'High-pressure under-pressing and final silhouette moulding.',
            badge: 'Steam Pressing'
        },
        'ready': {
            title: 'Ready for Collection',
            desc: 'Quality check passed. Hung in Bay 3 with garment bag for client pickup.',
            badge: 'Ready for Pickup'
        }
    };

    phaseButtons.forEach(btn => {
        btn.addEventListener('click', function () {
            const phase = this.getAttribute('data-simulate-phase');
            phaseButtons.forEach(b => {
                b.classList.remove('bg-primary', 'text-white', 'shadow-sm');
                b.classList.add('bg-surface-container-low', 'text-on-surface');
            });
            this.classList.remove('bg-surface-container-low', 'text-on-surface');
            this.classList.add('bg-primary', 'text-white', 'shadow-sm');

            if (phaseData[phase]) {
                if (phaseLabel) phaseLabel.textContent = phaseData[phase].title;
                if (phaseDescription) phaseDescription.textContent = phaseData[phase].desc;
                if (phaseBadge) phaseBadge.textContent = phaseData[phase].badge;
            }
        });
    });

    // ---------------------------------------------------------
    // 3. Quick Copy Tracking URL Helper
    // ---------------------------------------------------------
    const copyBtns = document.querySelectorAll('[data-copy-link]');
    copyBtns.forEach(btn => {
        btn.addEventListener('click', function () {
            const url = this.getAttribute('data-copy-link');
            navigator.clipboard.writeText(url).then(() => {
                showToast('Tracking link copied to clipboard!');
            }).catch(() => {
                showToast('Link copied: ' + url);
            });
        });
    });

    // ---------------------------------------------------------
    // 4. Client-side Live Search Filter on Dashboard Table/Grid
    // ---------------------------------------------------------
    const searchInput = document.getElementById('ticketSearch');
    if (searchInput) {
        searchInput.addEventListener('input', function (e) {
            const val = e.target.value.toLowerCase().trim();
            const orderCards = document.querySelectorAll('.order-card-item');
            let visibleCount = 0;

            orderCards.forEach(card => {
                const text = card.textContent.toLowerCase();
                if (text.includes(val)) {
                    card.style.display = '';
                    visibleCount++;
                } else {
                    card.style.display = 'none';
                }
            });

            const noResults = document.getElementById('noResultsMessage');
            if (noResults) {
                noResults.style.display = (visibleCount === 0 && orderCards.length > 0) ? 'block' : 'none';
            }
        });
    }

    // ---------------------------------------------------------
    // 5. Toast Notification System
    // ---------------------------------------------------------
    window.showToast = function (message, type = 'info') {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'fixed bottom-5 right-5 z-50 flex flex-col space-y-2 pointer-events-none';
            document.body.appendChild(container);
        }

        const toast = document.createElement('div');
        toast.className = 'pointer-events-auto bg-primary text-white text-xs font-mono px-4 py-3 rounded shadow-lg flex items-center space-x-2 transition-all transform translate-y-2 opacity-0 duration-300';
        toast.innerHTML = `
            <span class="material-symbols-outlined text-sm text-secondary-fixed">check_circle</span>
            <span>${message}</span>
        `;
        container.appendChild(toast);

        // Animate in
        requestAnimationFrame(() => {
            toast.classList.remove('translate-y-2', 'opacity-0');
        });

        // Remove after 3.5s
        setTimeout(() => {
            toast.classList.add('opacity-0', 'translate-y-2');
            setTimeout(() => toast.remove(), 300);
        }, 3500);
    };

    // ---------------------------------------------------------
    // 6. Category Selection Buttons in Order Form
    // ---------------------------------------------------------
    const categoryButtons = document.querySelectorAll('[data-category-select]');
    const categoryInput = document.getElementById('article_category');
    if (categoryButtons.length && categoryInput) {
        categoryButtons.forEach(btn => {
            btn.addEventListener('click', function () {
                categoryButtons.forEach(b => {
                    b.classList.remove('bg-primary', 'text-white', 'border-primary');
                    b.classList.add('bg-surface-container-low', 'text-on-surface');
                });
                this.classList.remove('bg-surface-container-low', 'text-on-surface');
                this.classList.add('bg-primary', 'text-white', 'border-primary');
                categoryInput.value = this.getAttribute('data-category-select');
            });
        });
    }
});
