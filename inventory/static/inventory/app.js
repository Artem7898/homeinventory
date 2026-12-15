"use strict";
document.addEventListener("DOMContentLoaded", () => {
    // The server receives the path and query, but only the browser knows the fragment.
    document.querySelector(".language-switch")?.addEventListener("formdata", ({formData}) => {
        const next = formData.get("next");
        if (next === location.pathname + location.search && location.hash) {
            formData.set("next", next + location.hash);
        }
    });
    document.querySelectorAll("[data-print]").forEach((button) => {
        button.addEventListener("click", () => window.print());
    });
    document.querySelectorAll("form[data-confirm]").forEach((form) => {
        form.addEventListener("submit", (event) => {
            if (!window.confirm(form.dataset.confirm)) event.preventDefault();
        });
    });
});
