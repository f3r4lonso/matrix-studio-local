/* Workspace interactions, deliberately independent of generation backends. */
(() => {
  'use strict';
  const sidebar = $('#sidebar');
  const menu = $('#menu');
  const mobile = matchMedia('(max-width: 760px)');
  const backdrop = $('#sidebar-backdrop');
  const panel = $('#settings-panel');
  const settingsBackdrop = document.createElement('button');
  settingsBackdrop.className = 'settings-backdrop';
  settingsBackdrop.setAttribute('aria-label', 'Cerrar ajustes');
  settingsBackdrop.hidden = true;
  document.body.insertBefore(settingsBackdrop, panel);
  let previousFocus;

  function syncMenu() {
    const open = sidebar.classList.contains('open') && mobile.matches;
    backdrop.hidden = !open;
    sidebar.inert = mobile.matches && !open;
    menu.setAttribute('aria-expanded', String(open));
    if (open) {
      sidebar.setAttribute('role', 'dialog');
      sidebar.setAttribute('aria-modal', 'true');
      sidebar.setAttribute('aria-label', t('Navegación principal'));
    } else {
      sidebar.removeAttribute('role');
      sidebar.removeAttribute('aria-modal');
    }
  }
  function closeMenu(restore = true) {
    sidebar.classList.remove('open');
    syncMenu();
    if (restore) menu.focus();
  }
  menu.onclick = () => {
    sidebar.classList.toggle('open');
    syncMenu();
    if (sidebar.classList.contains('open')) $('#new-chat').focus();
  };
  backdrop.onclick = () => closeMenu();
  mobile.addEventListener('change', syncMenu);
  window.addEventListener('matrix:view', () => {
    const focusWasInMenu = sidebar.contains(document.activeElement) && mobile.matches;
    closeMenu(false);
    if (focusWasInMenu) $('#main-content').focus({ preventScroll: true });
    document.querySelector('.queue-options').open = false;
  });
  syncMenu();

  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-modal', 'true');
  panel.setAttribute('aria-labelledby', 'settings-title');
  panel.querySelector('h2').id = 'settings-title';
  window.addEventListener('matrix:settings', event => {
    const show = event.detail;
    settingsBackdrop.hidden = !show;
    $('#main-content').inert = show;
    sidebar.inert = show || mobile.matches && !sidebar.classList.contains('open');
    if (show) {
      previousFocus = document.activeElement;
      $('#close-settings').focus();
    } else if (panel.contains(document.activeElement)) {
      (previousFocus?.isConnected ? previousFocus : $('#toggle-settings')).focus();
    }
  });
  settingsBackdrop.onclick = () => settings(false);
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      if (!backdrop.hidden) closeMenu();
      document.querySelector('.queue-options').open = false;
    }
    const activePanel = !panel.hidden ? panel : sidebar.classList.contains('open') && mobile.matches ? sidebar : null;
    if (event.key !== 'Tab' || !activePanel) return;
    const focusable = [...activePanel.querySelectorAll('button,a,input,select,textarea,summary,[tabindex="0"]')]
      .filter(element => !element.disabled && element.getClientRects().length);
    const first = focusable[0], last = focusable.at(-1);
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last?.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first?.focus(); }
  });

  // Import is the first step; advanced options remain available without dominating the page.
  const importPanel = $('.batch-import-panel');
  const importStep = document.createElement('div');
  importStep.className = 'import-file-step';
  importPanel.insertBefore(importStep, $('#batch-controls'));
  importStep.append($('#batch-file').closest('label'), $('#batch-example'), $('#batch-preview'));
  const advanced = document.createElement('details');
  advanced.className = 'batch-advanced';
  advanced.innerHTML = '<summary>Ajustes avanzados del lote</summary>';
  const grid = $('.batch-control-grid');
  grid.after(advanced);
  const advancedGrid = document.createElement('div');
  advancedGrid.className = 'batch-control-grid';
  advanced.append(advancedGrid);
  for (const id of ['batch-vae','batch-sampler','batch-scheduler','batch-seed']) advancedGrid.append($('#'+id).closest('label'));
  advanced.append($('#batch-negative').closest('label'));
  document.querySelectorAll('.batch-customization').forEach(element => {
    element.open = false;
    advanced.append(element);
  });
  advanced.append($('#batch-json-settings').closest('label'));
  const help = document.createElement('details');
  help.className = 'batch-advanced';
  help.innerHTML = '<summary>Formato del archivo y recuperación</summary>';
  const explanation = importPanel.querySelector(':scope > p:last-child');
  if (explanation) { importPanel.append(help); help.append(explanation); }
  // Open collapsed sections before reporting validation errors.
  document.addEventListener('invalid', event => {
    let node = event.target.parentElement;
    while (node) { if (node.tagName === 'DETAILS') node.open = true; node = node.parentElement; }
  }, true);

  // AnimateDiff: keep prompt, checkpoint and resolution visible; group the long tail.
  const adAdvanced = document.createElement('details');
  adAdvanced.className = 'ad-details';
  adAdvanced.innerHTML = '<summary>Duración y ajustes avanzados</summary>';
  const adForm = $('#ad-form');
  const start = $('#ad-duration-seconds').closest('label');
  const end = $('#generate-ad');
  start.before(adAdvanced);
  while (adAdvanced.nextElementSibling && adAdvanced.nextElementSibling !== end) {
    adAdvanced.append(adAdvanced.nextElementSibling);
  }
  // Additional fields also need a stable accessible name and browser autofill policy.
  document.querySelectorAll('input,select,textarea').forEach(element => {
    if (!element.name && element.id) element.name = element.id;
    if (!element.hasAttribute('autocomplete')) element.autocomplete = 'off';
    if (element.type === 'url') element.spellcheck = false;
  });
  $('#format-button').setAttribute('aria-label', 'Cambiar formato');
  document.querySelectorAll('.inspiration img').forEach(image => { image.width = 512; image.height = 512; });
  $('#gallery-search').addEventListener('input', () => {
    state.galleryMode = 'all'; state.selectedAlbum = null; renderGalleryCollections();
  });
  $('#gallery-kind').addEventListener('change', () => {
    state.galleryMode = 'all'; state.selectedAlbum = null; renderGalleryCollections();
  });
  window.addEventListener('popstate', () => setView(new URLSearchParams(location.search).get('view') || 'create'));
  const initial = new URLSearchParams(location.search).get('view');
  if (initial && initial !== state.view) setView(initial);
  document.querySelectorAll('nav [data-view]').forEach(button => button.setAttribute('aria-current', button.dataset.view === state.view ? 'page' : 'false'));
  window.addEventListener('matrix:language', () => {
    updateVideoTiming();
    updateAdDuration();
    // Locale-dependent dates are rendered anew only inside the open details panel.
    if ($('#image-dialog').open && state.descriptionRender) openRenderDescription(state.descriptionRender);
  });
})();
