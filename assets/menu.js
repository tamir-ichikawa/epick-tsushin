const menu = document.querySelector(".menu");
const toggle = menu.querySelector("summary");

document.addEventListener("click", (event) => {
  if (menu.open && (!menu.contains(event.target) || event.target.closest("a"))) {
    menu.open = false;
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menu.open) {
    menu.open = false;
    toggle.focus();
  }
});

menu.addEventListener("focusout", (event) => {
  if (event.relatedTarget && !menu.contains(event.relatedTarget)) menu.open = false;
});
