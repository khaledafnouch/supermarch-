document.addEventListener('DOMContentLoaded', () => {
    const dashToggle = document.getElementById('dash-toggle');
    const dashSidebar = document.getElementById('dash-sidebar');

    if (dashToggle && dashSidebar) {
        dashToggle.addEventListener('click', () => {
            dashSidebar.classList.toggle('open');
        });
    }
});
