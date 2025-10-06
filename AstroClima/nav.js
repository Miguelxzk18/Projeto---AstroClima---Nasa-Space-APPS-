// Navegação lateral (drawer)
// Compatível com todas as páginas que incluírem a marcação esperada

document.addEventListener('DOMContentLoaded', () => {
  const burger = document.querySelector('.burger');
  const drawer = document.querySelector('.side-drawer');
  const overlay = document.querySelector('.drawer-overlay');
  const closeBtn = document.querySelector('.drawer-close');

  if (!burger || !drawer || !overlay || !closeBtn) return;

  function toggleDrawer() {
    drawer.classList.toggle('open');
    overlay.classList.toggle('show');
  }

  burger.addEventListener('click', toggleDrawer);
  closeBtn.addEventListener('click', toggleDrawer);
  overlay.addEventListener('click', toggleDrawer);
});
