// ============================
// SIDEBAR TOGGLE SAAS PREMIUM
// ============================

document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.getElementById("sidebar");

    const toggle = document.getElementById("toggleSidebar");

    if (toggle) {

        toggle.addEventListener("click", function () {

            sidebar.classList.toggle("collapsed");

        });

    }

});
