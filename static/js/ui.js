/**
 * Page transitions & lightweight UI helpers (no backend coupling).
 */
document.addEventListener("DOMContentLoaded", function () {
  requestAnimationFrame(function () {
    document.body.classList.remove("mg-loading");
  });

  document.querySelectorAll(".mg-card, .mg-slot-card").forEach(function (el) {
    el.setAttribute("tabindex", "0");
  });
});
