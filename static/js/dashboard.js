/* Shared dashboard utilities */
document.addEventListener('click', (e) => {
    const trigger = e.target.closest('[data-confirm]');
    if (trigger) {
        if (!window.confirm(trigger.dataset.confirm)) {
            e.preventDefault();
        }
    }
});