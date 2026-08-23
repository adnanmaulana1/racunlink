(function () {
    const searchInput = document.getElementById('product-search');
    const chips = document.querySelectorAll('.collection-chip');
    const cards = document.querySelectorAll('.product-card');
    const grid = document.getElementById('product-grid');
    const emptyState = document.getElementById('empty-state');

    const ACTIVE = ['bg-brand-600', 'text-white'];
    const INACTIVE = ['chip-inactive'];

    let currentCollection = '';
    let currentQuery = '';

    function setChipState(chip, active) {
        ACTIVE.forEach(c => chip.classList.toggle(c, active));
        INACTIVE.forEach(c => chip.classList.toggle(c, !active));
    }

    function applyFilters() {
        let visible = 0;
        cards.forEach(card => {
            const name = (card.dataset.name || '').toLowerCase();
            const collection = card.dataset.collection || '';
            const matchesQuery = name.includes(currentQuery);
            const matchesCollection = !currentCollection || collection === currentCollection;
            const show = matchesQuery && matchesCollection;
            card.style.display = show ? '' : 'none';
            if (show) visible++;
        });
        if (grid) grid.classList.toggle('hidden', visible === 0);
        if (emptyState) emptyState.classList.toggle('hidden', visible > 0);
    }

    if (searchInput) {
        searchInput.addEventListener('input', () => {
            currentQuery = searchInput.value.trim().toLowerCase();
            applyFilters();
        });
    }

    chips.forEach(chip => {
        chip.addEventListener('click', () => {
            currentCollection = chip.dataset.collection || '';
            chips.forEach(c => setChipState(c, c === chip));
            applyFilters();
        });
    });

    applyFilters();
})();