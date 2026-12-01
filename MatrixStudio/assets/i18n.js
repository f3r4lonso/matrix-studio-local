/* Offline UI localization. Source text is Spanish; application/user data is never
 * translated. The small DOM adapter covers legacy renderers without rewriting
 * innerHTML, losing listeners, or touching form values. New code can use t(). */
(() => {
  'use strict';
  const dictionary = window.MATRIX_EN || {};
  const protectedContent = [
    'script', 'style', 'textarea', 'code', 'pre', '[translate="no"]',
    '#ui-language', '.chat-item', '.prompt-bubble', '.description-prompt',
    '.image-facts dd', '.description-eyebrow', '.image-description h2',
    '.collectible-caption strong', '.album-cover-label strong', '.album-heading h2',
    '.queue-job-copy strong', '.queue-group-name strong', '.batch-summary-title strong',
    '.batch-compact-item strong', '.batch-lora-row strong', '.gallery-model',
    '.batch-image-name', '.video-result > p', '#video-reference-prompt',
    '#model option:not([value=""])', '#batch-model option:not([value=""])',
    '#batch-vae option:not([value=""])', '#batch-lora-choice option:not([value=""])',
    '#ad-model option:not([value=""])', '#ad-motion-model option:not([value=""])'
  ].join(',');
  const textMemory = new WeakMap();
  const attributeMemory = new WeakMap();
  const attributes = ['aria-label', 'title', 'placeholder', 'alt'];
  let locale = 'es';
  try {
    const saved = localStorage.getItem('matrix-language');
    locale = ['es', 'en'].includes(saved) ? saved : navigator.language?.startsWith('en') ? 'en' : 'es';
  } catch {}

  // Anchored UI message patterns: captured names and diagnostics stay unchanged.
  const patterns = [
    [/^Modelos instalados: (\d+)\/(\d+)\. Instala los modelos que faltan para generar\.$/, 'Installed models: $1/$2. Install the missing models to generate.'],
    [/^Cola lista · (\d+) pendientes$/, 'Queue ready · $1 pending'],
    [/^Generando · (\d+) en cola$/, 'Generating · $1 queued'],
    [/^Cola pausada · (\d+) pendientes( · la actual sigue generándose)?$/, (_, n, active) => `Queue paused · ${n} pending${active ? ' · current job still running' : ''}`],
    [/^(\d+) seleccionados$/, '$1 selected'],
    [/^Generar (\d+)$/, 'Generate $1'],
    [/^Generar (\d+) vídeos$/, 'Generate $1 videos'],
    [/^Semilla (-?\d+)$/, 'Seed $1'],
    [/^Se generarán (\d+) imágenes una a una, con semillas distintas\.$/, '$1 images will be generated one at a time, with different seeds.'],
    [/^(\d+) activo · (\d+) en cola · (\d+) pausados · (\d+) con error$/, '$1 active · $2 queued · $3 paused · $4 failed'],
    [/^(\d+) trabajos( · uno activo)? · (\d+) pendientes$/, (_, n, active, pending) => `${n} jobs${active ? ' · one active' : ''} · ${pending} pending`],
    [/^(\d+) de (\d+) figuritas$/, '$1 of $2 images'],
    [/^(\d+) \/ (\d+) figuritas · orden del archivo JSON$/, '$1 / $2 images · JSON file order'],
    [/^(\d+) \/ (\d+) terminadas · (\d+) pendientes( · \d+ canceladas)?$/, (_, done, total, pending, cancelled) => `${done} / ${total} completed · ${pending} pending${cancelled ? cancelled.replace('canceladas', 'cancelled') : ''}`],
    [/^Retomar · (\d+) pendientes$/, 'Resume · $1 pending'],
    [/^(\d+) modelos · (\d+) LoRAs detectadas\. Estos ajustes pertenecen al lote\.$/, '$1 models · $2 LoRAs found. These settings belong to this batch.'],
    [/^(\d+) imágenes guardadas en orden\. La cola conserva su estado actual\.$/, '$1 images saved in order. The queue keeps its current state.'],
    [/^Ajustes guardados en (\d+) pendientes\. Pulsa Retomar pendientes cuando quieras continuar\.$/, 'Settings saved for $1 pending jobs. Choose Resume when ready.'],
    [/^Editando pendientes de «(.*)»\. Pausa la cola antes de aplicar; se conservan semillas y negativos de cada imagen\.$/, 'Editing pending jobs in “$1”. Pause the queue before applying; each image keeps its seed and negative prompt.'],
    [/^(.*) · se conserva la arquitectura del trabajo$/, '$1 · the job architecture is preserved'],
    [/^Última limpieza: (.*)\.$/, 'Last cleanup: $1.'],
    [/^Faltan archivos: (.*)$/, 'Missing files: $1'],
    [/^Borrar chat: (.*)$/, 'Delete chat: $1'],
    [/^Abrir descripción de (.*)$/, 'Open details for $1'],
    [/^Ver descripción de (.*)$/, 'View details for $1'],
    [/^Referencia de (.*)$/, 'Reference for $1'],
    [/^Seleccionar (.*)$/, 'Select $1'],
    [/^Subir (.*)$/, 'Move up $1'],
    [/^Bajar (.*)$/, 'Move down $1'],
    [/^Modelo 3D: (.*)$/, '3D model: $1'],
    [/^(\d+ × \d+) · (.*)$/, (_, size, label) => `${size} · ${({
      prueba: 'test', cuadrado: 'square', horizontal: 'landscape', vertical: 'portrait',
      'más detalle': 'more detail', 'plano medio 2:1': 'medium shot 2:1', 'detalle 2:1': 'detail 2:1',
      'nativo 5B, más lento': 'native 5B, slower', 'impacto 5B, más lento': '5B impact, slower'
    })[label] || label}`],
    [/^(\d+) · prueba$/, '$1 · test'],
    [/^(\d+) pasos$/, '$1 steps'],
    [/^(\d+) segundos$/, '$1 seconds'],
    [/^(\d+) escenas aprox\.$/, 'about $1 scenes'],
    [/^Montaje: (\d+) s$/, 'Sequence: $1 s'],
    [/^salida a (\d+) fps\.$/, '$1 fps output.'],
    [/^Un clip de ([\d.,]+) s$/, '$1 s clip'],
    [/^(\d+) fps( con RIFE)?\. Cada escena tiene hasta ([\d.,]+) s\.$/, (_, fps, rife, seconds) => `${fps} fps${rife ? ' with RIFE' : ''}. Each scene lasts up to ${seconds} s.`],
    [/^(\d+) fps con RIFE\.$/, '$1 fps with RIFE.'],
    [/^Variación (\d+)\/(\d+)$/, 'Variation $1/$2'],
    [/^prioridad (-?\d+)$/, 'priority $1'],
    [/^(\d+) pendientes$/, '$1 pending'],
    [/^(\d+) en cola$/, '$1 queued']
  ];
  const fragments = {
    'Modelos pendientes de instalar': 'Models not installed',
    'adaptadores pendientes': 'adapters not installed',
    'en papelera': 'in trash', 'En ejecución': 'Running',
    'cancelando…': 'cancelling…', 'sin LoRA de aceleración.': 'no acceleration LoRA.',
    'sin LightX2V.': 'without LightX2V.'
  };
  function english(source) {
    if (Object.hasOwn(dictionary, source)) return dictionary[source];
    if (Object.hasOwn(fragments, source)) return fragments[source];
    for (const [pattern, replacement] of patterns) {
      if (pattern.test(source)) return source.replace(pattern, replacement);
    }
    // Translate known status segments, not arbitrary words within user data.
    if (source.includes(' · ')) return source.split(' · ').map(part => english(part)).join(' · ');
    return source;
  }
  function t(source, params = {}) {
    let result = locale === 'en' ? english(String(source)) : String(source);
    return result.replace(/\{(\w+)\}/g, (match, key) => Object.hasOwn(params, key) ? String(params[key]) : match);
  }
  function sourceText(current, saved) {
    return saved && current === saved.output ? saved.source : current;
  }
  function translateText(node) {
    if (!node.parentElement || node.parentElement.closest(protectedContent)) return;
    const source = sourceText(node.nodeValue, textMemory.get(node));
    const trimmed = source.trim();
    if (!trimmed) return;
    const output = source.replace(trimmed, () => t(trimmed));
    textMemory.set(node, { source, output });
    if (node.nodeValue !== output) node.nodeValue = output;
  }
  function translateAttributes(element) {
    if (!element.matches('textarea') && element.closest(protectedContent)) return;
    const saved = attributeMemory.get(element) || {};
    for (const attribute of attributes) {
      if (!element.hasAttribute(attribute)) continue;
      // Generated media alt text is the user's prompt.
      if (attribute === 'alt' && element.matches('[data-image],#full-image')) continue;
      if (attribute === 'aria-label' && element.matches('video,model-viewer')) continue;
      const source = sourceText(element.getAttribute(attribute), saved[attribute]);
      const output = t(source);
      saved[attribute] = { source, output };
      if (element.getAttribute(attribute) !== output) element.setAttribute(attribute, output);
    }
    attributeMemory.set(element, saved);
  }
  function translate(root = document.body) {
    if (root.nodeType === Node.TEXT_NODE) return translateText(root);
    if (root.nodeType !== Node.ELEMENT_NODE) return;
    translateAttributes(root);
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        return node.nodeType === Node.ELEMENT_NODE && !node.matches('textarea') && node.matches(protectedContent)
          ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
      }
    });
    let node;
    while ((node = walker.nextNode())) {
      if (node.nodeType === Node.TEXT_NODE) translateText(node);
      else translateAttributes(node);
    }
  }
  const observer = new MutationObserver(records => {
    const roots = new Set();
    for (const record of records) {
      if (record.type === 'childList') record.addedNodes.forEach(node => roots.add(node));
      else roots.add(record.target);
    }
    observer.disconnect();
    roots.forEach(root => { if (root.isConnected) translate(root); });
    observe();
  });
  function observe() {
    observer.observe(document.body, {
      subtree: true, childList: true, characterData: true,
      attributes: true, attributeFilter: attributes
    });
  }
  function applyLanguage(value, persist = true) {
    if (!['es', 'en'].includes(value)) return;
    locale = value;
    if (persist) { try { localStorage.setItem('matrix-language', locale); } catch {} }
    document.documentElement.lang = locale;
    document.title = t('Matrix Studio · Estudio creativo local');
    document.getElementById('ui-language').value = locale;
    observer.disconnect();
    translate();
    observe();
    window.dispatchEvent(new CustomEvent('matrix:language', { detail: locale }));
  }
  window.MatrixI18n = {
    t, setLanguage: applyLanguage, translate,
    get locale() { return locale; },
    number: (value, options) => new Intl.NumberFormat(locale, options).format(value),
    date: (value, options) => new Intl.DateTimeFormat(locale, options).format(value)
  };
  window.t = t;
  document.getElementById('ui-language').addEventListener('change', event => applyLanguage(event.target.value));
  applyLanguage(locale, false);
})();
