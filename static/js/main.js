 const menuToggle = document.querySelector(".menu-toggle");
const mainNav = document.querySelector(".main-nav");

function setMenu(open) {
    mainNav.classList.toggle("is-open", open);
    menuToggle.setAttribute("aria-expanded", String(open));
    menuToggle.setAttribute("aria-label", open ? "Fechar menu" : "Abrir menu");
}

menuToggle.addEventListener("click", () => {
    setMenu(!mainNav.classList.contains("is-open"));
});

mainNav.querySelectorAll("a").forEach(link => {
    link.addEventListener("click", () => setMenu(false));
});

document.addEventListener("keydown", event => {
    if (event.key === "Escape" && mainNav.classList.contains("is-open")) {
        setMenu(false);
        menuToggle.focus();
    }
});

// --- Lógica Global de Links do WhatsApp ---
// Seleciona todos os links que contenham "wa.me" no atributo href
const whatsappLinks = document.querySelectorAll('a[href*="wa.me"]');

// Itera sobre cada link encontrado e aplica os atributos necessários
whatsappLinks.forEach(link => {
    // Garante que o link abra em uma nova aba
    link.setAttribute('target', '_blank');
    // Adiciona segurança para evitar que a nova aba tenha acesso à sua página
    link.setAttribute('rel', 'noopener noreferrer');
});
