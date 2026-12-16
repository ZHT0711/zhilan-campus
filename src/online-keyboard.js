const editingTags = new Set(['INPUT', 'SELECT', 'TEXTAREA', 'OPTION']);
const editingRoles = new Set(['textbox', 'searchbox', 'combobox', 'spinbutton', 'slider', 'listbox']);

function eventPath(event) {
  const path = typeof event.composedPath === 'function' ? event.composedPath() : [];
  if (path.length) return path;
  const ancestors = [];
  for (let node = event.target; node; node = node.parentNode || node.host) ancestors.push(node);
  return ancestors;
}

function isEditing(event) {
  const path = eventPath(event);
  if (path.some(node => editingTags.has(node?.tagName?.toUpperCase())
    || editingRoles.has(node?.getAttribute?.('role')?.toLowerCase()))) return true;
  // The nearest explicit value wins, including a contenteditable=false island.
  for (const node of path) {
    const value = node?.getAttribute?.('contenteditable');
    if (value != null) {
      const normalized = value.toLowerCase();
      if (normalized === 'false') return false;
      if (normalized === '' || normalized === 'true' || normalized === 'plaintext-only') return true;
    }
    if (node?.isContentEditable) return true;
  }
  return false;
}

/**
 * Install network-viewer shortcuts. No viewer or camera state is stored here.
 * @param {object} callbacks
 * @param {(index: number) => void} callbacks.jump Existing jump function (also exits touring).
 * @param {() => number} callbacks.getCurrent Read the live current view index.
 * @param {() => boolean} callbacks.isTouring Read the live touring state.
 * @param {() => void} callbacks.closePanels Equivalent to panel().
 * @param {() => void} callbacks.restoreInterface Remove the body's quiet class.
 * @param {() => void} callbacks.toggleInterface Toggle the body's quiet class.
 * @param {EventTarget} [callbacks.eventTarget=globalThis] Usually window; injectable for tests.
 * @returns {() => void} Remove this installation's listener (safe to call repeatedly).
 */
export function installOnlineKeyboard(callbacks) {
  for (const name of ['jump', 'getCurrent', 'isTouring', 'closePanels', 'restoreInterface', 'toggleInterface']) {
    if (typeof callbacks?.[name] !== 'function') throw new TypeError(`Missing keyboard callback: ${name}`);
  }
  const target = callbacks.eventTarget ?? globalThis;
  if (typeof target?.addEventListener !== 'function' || typeof target?.removeEventListener !== 'function') {
    throw new TypeError('Keyboard eventTarget must support addEventListener and removeEventListener');
  }
  const onKeyDown = event => {
    if (event.defaultPrevented || event.ctrlKey || event.altKey || event.metaKey || event.shiftKey
      || event.isComposing) return;

    if (event.key === 'Escape') {
      event.preventDefault();
      callbacks.closePanels();
      callbacks.restoreInterface();
      if (callbacks.isTouring()) callbacks.jump(1);
      return;
    }
    if (isEditing(event)) return;
    if (event.key === '0') {
      event.preventDefault();
      callbacks.jump(0);
    } else if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      callbacks.jump(callbacks.getCurrent() + (event.key === 'ArrowRight' ? 1 : -1));
    } else if (event.code === 'KeyH') {
      event.preventDefault();
      callbacks.toggleInterface();
    }
  };
  target.addEventListener('keydown', onKeyDown);
  return () => target.removeEventListener('keydown', onKeyDown);
}
