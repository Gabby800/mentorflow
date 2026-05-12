(function () {
  const root = document.documentElement;
  const stored = localStorage.getItem("mg-theme");
  if (stored) {
    root.setAttribute("data-bs-theme", stored);
  }

  function setAria(btn, theme) {
    if (!btn) return;
    btn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    const icon = btn.querySelector("i");
    if (icon) {
      icon.className = theme === "dark" ? "bi bi-sun-fill me-1" : "bi bi-moon-stars me-1";
    }
  }

  function toggle(btn) {
    const next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-bs-theme", next);
    localStorage.setItem("mg-theme", next);
    document.querySelectorAll("#themeToggle, #themeToggleAuth, #themeToggleAuthMobile").forEach(function (b) {
      setAria(b, next);
    });
  }

  document.querySelectorAll("#themeToggle, #themeToggleAuth, #themeToggleAuthMobile").forEach(function (btn) {
    btn.addEventListener("click", function () {
      toggle(btn);
    });
    setAria(btn, root.getAttribute("data-bs-theme") || "light");
  });
})();
