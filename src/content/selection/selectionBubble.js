/**
 * Curio — Selection Quick-Action Bubble
 *
 * A small "Explain" pill that appears right next to the user's text
 * selection, so understanding something never requires remembering a
 * hotkey or opening a context menu. Rendered inside its own closed-off
 * Shadow DOM so host page styles cannot leak in (or out).
 *
 * Shown only when:
 *  - Curio is enabled and `showFloatingButton` is on
 *  - The selection is in regular page content (not inputs / password
 *    fields / Curio's own overlay)
 *  - The selected text is a sensible length to explain
 *
 * Hidden on: click elsewhere, scroll, resize, Escape, collapsed selection.
 *
 * @module content/selection/selectionBubble
 */

const BUBBLE_HOST_ID = 'curio-selection-bubble-host';
const MIN_CHARS = 2;
const MAX_CHARS = 4000;
const BUBBLE_HEIGHT = 34;
const GAP = 8;

const isMac = typeof navigator !== 'undefined' && /Mac|iPhone|iPad/i.test(navigator.platform || '');
const SHORTCUT_LABEL = isMac ? '⌥⇧E' : 'Alt+Shift+E';

const STYLES = `
  :host { all: initial; }
  .bubble {
    position: fixed;
    z-index: 2147483647;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    height: ${BUBBLE_HEIGHT}px;
    padding: 0 10px 0 8px;
    border-radius: 999px;
    border: 1px solid rgba(45, 212, 191, 0.35);
    background: rgba(9, 9, 11, 0.94);
    color: #f4f4f5;
    font: 600 12px/1 -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    letter-spacing: 0.01em;
    box-shadow: 0 10px 30px -8px rgba(0,0,0,.55), 0 0 0 4px rgba(20,184,166,.08);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    cursor: pointer;
    user-select: none;
    opacity: 0;
    transform: translateY(4px) scale(.96);
    transition: opacity .14s cubic-bezier(.16,1,.3,1), transform .14s cubic-bezier(.16,1,.3,1),
                border-color .12s ease, background .12s ease;
    pointer-events: none;
  }
  .bubble.visible { opacity: 1; transform: translateY(0) scale(1); pointer-events: auto; }
  .bubble:hover { border-color: rgba(45, 212, 191, 0.7); background: rgba(24, 24, 27, 0.98); }
  .bubble:focus-visible { outline: 2px solid #2dd4bf; outline-offset: 2px; }
  .spark {
    width: 18px; height: 18px; border-radius: 999px;
    display: inline-flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, #2dd4bf, #0d9488);
    color: #042f2e;
  }
  .spark svg { width: 11px; height: 11px; }
  kbd {
    font: 500 10px/1 ui-monospace, SFMono-Regular, Menlo, monospace;
    color: #a1a1aa;
    padding: 3px 5px;
    border-radius: 5px;
    border: 1px solid #3f3f46;
    background: #18181b;
  }
  @media (prefers-reduced-motion: reduce) {
    .bubble { transition: none; }
  }
`;

const SPARK_SVG =
  '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l2.2 6.3L20.5 10l-6.3 2.2L12 18.5l-2.2-6.3L3.5 10l6.3-1.7z"/></svg>';

/** @type {ShadowRoot|null} */
let root = null;
/** @type {HTMLButtonElement|null} */
let bubbleEl = null;
let enabled = true;
let onTrigger = null;
let showTimer = null;

function ensureBubble() {
  if (bubbleEl && root && document.contains(root.host)) return bubbleEl;

  let host = document.getElementById(BUBBLE_HOST_ID);
  if (!host) {
    host = document.createElement('div');
    host.id = BUBBLE_HOST_ID;
    host.style.cssText =
      'all:initial;position:fixed;top:0;left:0;width:0;height:0;z-index:2147483647;pointer-events:none;';
    document.documentElement.appendChild(host);
  }
  root = host.shadowRoot || host.attachShadow({ mode: 'open' });
  root.innerHTML = `<style>${STYLES}</style>
    <button class="bubble" type="button" aria-label="Explain selection with Curio" title="Explain with Curio (${SHORTCUT_LABEL})">
      <span class="spark">${SPARK_SVG}</span><span>Explain</span><kbd>${SHORTCUT_LABEL}</kbd>
    </button>`;
  bubbleEl = root.querySelector('.bubble');

  // Keep the page selection intact when the bubble is pressed.
  bubbleEl.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    e.stopPropagation();
  });
  bubbleEl.addEventListener('mousedown', (e) => e.preventDefault());
  bubbleEl.addEventListener('click', (e) => {
    e.preventDefault();
    e.stopPropagation();
    hideSelectionBubble();
    if (onTrigger) onTrigger();
  });

  return bubbleEl;
}

/**
 * Hide the bubble (no-op if not visible).
 */
export function hideSelectionBubble() {
  if (showTimer) {
    clearTimeout(showTimer);
    showTimer = null;
  }
  if (bubbleEl) bubbleEl.classList.remove('visible');
}

function isCurioNode(node) {
  if (!node) return false;
  const el = node.nodeType === 1 ? node : node.parentElement;
  if (!el) return false;
  if (el.closest && el.closest(`curio-host, #${BUBBLE_HOST_ID}`)) return true;
  const rootNode = el.getRootNode && el.getRootNode();
  return Boolean(rootNode && rootNode.host && rootNode.host.tagName === 'CURIO-HOST');
}

function isEditableTarget(el) {
  if (!el) return false;
  const tag = el.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return true;
  return Boolean(el.isContentEditable);
}

/**
 * Compute where the bubble should sit: just above the end of the
 * selection, flipping below when there is no room.
 * @param {Selection} sel
 * @returns {{top:number,left:number}|null}
 */
function computeBubblePosition(sel) {
  if (!sel || sel.rangeCount === 0) return null;
  const range = sel.getRangeAt(0);
  const rects = Array.from(range.getClientRects()).filter((r) => r.width > 0 && r.height > 0);
  const anchor = rects.length ? rects[rects.length - 1] : range.getBoundingClientRect();
  if (!anchor || (anchor.width === 0 && anchor.height === 0)) return null;

  const first = rects.length ? rects[0] : anchor;
  const bubbleWidth = (bubbleEl && bubbleEl.offsetWidth) || 150;
  const vw = window.innerWidth;
  const vh = window.innerHeight;

  // Prefer above the first line of the selection; fall back below the last.
  let top = first.top - BUBBLE_HEIGHT - GAP;
  if (top < 8) top = anchor.bottom + GAP;
  if (top + BUBBLE_HEIGHT > vh - 8) top = Math.max(8, vh - BUBBLE_HEIGHT - 8);

  let left = anchor.right - bubbleWidth / 2;
  left = Math.max(8, Math.min(left, vw - bubbleWidth - 8));

  return { top: Math.round(top), left: Math.round(left) };
}

function evaluateSelection(event) {
  if (!enabled) return;
  if (event && typeof event.composedPath === 'function') {
    const path = event.composedPath();
    if (path.some((n) => n && n.id === BUBBLE_HOST_ID)) return;
    if (path.some((n) => n && n.tagName === 'CURIO-HOST')) return;
  }

  const active = document.activeElement;
  if (isEditableTarget(active)) {
    hideSelectionBubble();
    return;
  }

  const sel = window.getSelection();
  const text = sel ? sel.toString().trim() : '';
  if (!sel || sel.isCollapsed || text.length < MIN_CHARS || text.length > MAX_CHARS) {
    hideSelectionBubble();
    return;
  }
  if (isCurioNode(sel.anchorNode) || isCurioNode(sel.focusNode)) {
    hideSelectionBubble();
    return;
  }

  const bubble = ensureBubble();
  const pos = computeBubblePosition(sel);
  if (!pos) {
    hideSelectionBubble();
    return;
  }
  bubble.style.top = `${pos.top}px`;
  bubble.style.left = `${pos.left}px`;
  bubble.classList.add('visible');
}

function scheduleEvaluate(event) {
  if (showTimer) clearTimeout(showTimer);
  // Small delay so double/triple-click selections settle first.
  showTimer = setTimeout(() => {
    showTimer = null;
    evaluateSelection(event);
  }, 160);
}

/**
 * Enable or disable the bubble at runtime (e.g. when settings change).
 * @param {boolean} value
 */
export function setSelectionBubbleEnabled(value) {
  enabled = Boolean(value);
  if (!enabled) hideSelectionBubble();
}

/**
 * Install listeners. Safe to call once per frame.
 * @param {Object} opts
 * @param {() => void} opts.onExplain - Called when the user clicks "Explain".
 * @param {boolean} [opts.initiallyEnabled]
 */
export function initSelectionBubble({ onExplain, initiallyEnabled = true }) {
  onTrigger = onExplain;
  enabled = initiallyEnabled;

  document.addEventListener('pointerup', scheduleEvaluate, { passive: true, capture: true });
  document.addEventListener(
    'keyup',
    (e) => {
      // Keyboard selections (Shift+Arrows, Cmd+A)
      if (e.shiftKey || e.key === 'Shift' || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'a')) {
        scheduleEvaluate(e);
      }
    },
    { passive: true, capture: true }
  );
  document.addEventListener(
    'pointerdown',
    (e) => {
      const path = typeof e.composedPath === 'function' ? e.composedPath() : [];
      if (!path.some((n) => n && n.id === BUBBLE_HOST_ID)) hideSelectionBubble();
    },
    { passive: true, capture: true }
  );
  document.addEventListener(
    'selectionchange',
    () => {
      const sel = window.getSelection();
      if (!sel || sel.isCollapsed) hideSelectionBubble();
    },
    { passive: true }
  );
  document.addEventListener(
    'keydown',
    (e) => {
      if (e.key === 'Escape') hideSelectionBubble();
    },
    { passive: true, capture: true }
  );
  window.addEventListener('scroll', hideSelectionBubble, { passive: true, capture: true });
  window.addEventListener('resize', hideSelectionBubble, { passive: true });
  window.addEventListener('blur', hideSelectionBubble, { passive: true });
}
