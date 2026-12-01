document.addEventListener('DOMContentLoaded', () => {
    const toggleBtn = document.getElementById('mobile-menu-toggle');
    const catNav = document.getElementById('category-nav');

    if (toggleBtn && catNav) {
        toggleBtn.addEventListener('click', () => {
            catNav.classList.toggle('open');
        });
    }
});
