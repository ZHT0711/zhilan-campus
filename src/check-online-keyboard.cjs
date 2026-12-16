// Re-run from any directory: node <repo>/src/check-online-keyboard.cjs
// Built-in Node modules only. Import as ESM even though the repository defaults to CJS.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

let passed = 0;
function check(name, run) {
  run();
  passed++;
  console.log('PASS ' + name);
}

function element(tagName = 'DIV', attributes = {}, parentNode = null) {
  return { tagName, parentNode, getAttribute: name => attributes[name] ?? null };
}

function keyEvent(key, options = {}) {
  const event = {
    key, code: key === 'h' || key === 'H' ? 'KeyH' : key === '0' ? 'Digit0' : key,
    target: element(), defaultPrevented: false, cancelCount: 0,
    ctrlKey: false, altKey: false, metaKey: false, shiftKey: false, isComposing: false,
    preventDefault() { this.defaultPrevented = true; this.cancelCount++; },
    ...options
  };
  return event;
}

function harness(install) {
  const listeners = new Set();
  const actions = [];
  const state = { current: 4, touring: false, quiet: true, panelsOpen: true };
  const eventTarget = {
    addEventListener(type, listener) { assert.equal(type, 'keydown'); listeners.add(listener); },
    removeEventListener(type, listener) { assert.equal(type, 'keydown'); listeners.delete(listener); }
  };
  const callbacks = {
    eventTarget, getCurrent: () => state.current, isTouring: () => state.touring,
    jump(index) { actions.push(['jump', index]); state.current = index; state.touring = false; },
    closePanels() { actions.push(['closePanels']); state.panelsOpen = false; },
    restoreInterface() { actions.push(['restoreInterface']); state.quiet = false; },
    toggleInterface() { actions.push(['toggleInterface']); state.quiet = !state.quiet; }
  };
  const uninstall = install(callbacks);
  return {
    callbacks, eventTarget, actions, state, listeners, uninstall,
    dispatch(event) { for (const listener of [...listeners]) listener(event); return event; }
  };
}

function installOld(callbacks) {
  const source = fs.readFileSync(path.join(__dirname, 'viewer.js'), 'utf8');
  const block = source.match(/addEventListener\('keydown',e=>\{([\s\S]*?)\n\}\);/);
  assert.ok(block, 'Actual viewer.js legacy keydown handler must be found');
  const context = {
    addEventListener: callbacks.eventTarget.addEventListener,
    jump: callbacks.jump, panel: callbacks.closePanels,
    document: { body: { classList: { remove: callbacks.restoreInterface, toggle: callbacks.toggleInterface } } }
  };
  Object.defineProperties(context, {
    current: { get: callbacks.getCurrent }, touring: { get: callbacks.isTouring }
  });
  vm.runInNewContext("addEventListener('keydown',e=>{" + block[1] + '\n});', context);
  return () => {};
}

function reproduceOldFailures() {
  const cases = [
    ['Ctrl+ArrowRight', keyEvent('ArrowRight', { ctrlKey: true })],
    ['contenteditable H', keyEvent('h', { target: element('SPAN', {}, element('DIV', { contenteditable: 'true' })) })],
    ['already prevented ArrowLeft', keyEvent('ArrowLeft', { defaultPrevented: true })],
    ['textarea ArrowRight', keyEvent('ArrowRight', { target: element('TEXTAREA') })]
  ];
  for (const [name, event] of cases) {
    const h = harness(installOld);
    h.dispatch(event);
    assert.throws(() => assert.deepEqual(h.actions, []), { code: 'ERR_ASSERTION' },
      'The actual old handler must fail this regression: ' + name);
    console.log('EXPECTED OLD FAILURE ' + name + ': ' + JSON.stringify(h.actions));
  }
  const h = harness(installOld);
  const event = h.dispatch(keyEvent('ArrowRight'));
  assert.throws(() => assert.equal(event.defaultPrevented, true), { code: 'ERR_ASSERTION' });
  console.log('EXPECTED OLD FAILURE ArrowRight does not prevent browser scrolling');
  return cases.length + 1;
}

async function main() {
  // Reproduce against the current source before importing or exercising the replacement.
  const oldFailures = reproduceOldFailures();
  const source = fs.readFileSync(path.join(__dirname, 'online-keyboard.js'), 'utf8');
  const { installOnlineKeyboard: install } = await import('data:text/javascript;base64,' + Buffer.from(source).toString('base64'));

  for (const [key, actions] of [
    ['0', [['jump', 0]]], ['ArrowRight', [['jump', 5]]], ['ArrowLeft', [['jump', 3]]],
    ['h', [['toggleInterface']]], ['H', [['toggleInterface']]],
    ['Escape', [['closePanels'], ['restoreInterface']]]
  ]) check('ordinary ' + key + ' retains action and prevents default', () => {
    const h = harness(install);
    const event = h.dispatch(keyEvent(key));
    assert.deepEqual(h.actions, actions);
    assert.equal(event.cancelCount, 1);
    assert.equal(event.defaultPrevented, true);
  });

  check('Escape closes panels, restores interface, and exits touring via jump(1)', () => {
    const h = harness(install);
    h.state.touring = true;
    h.dispatch(keyEvent('Escape'));
    assert.deepEqual(h.actions, [['closePanels'], ['restoreInterface'], ['jump', 1]]);
    assert.deepEqual(h.state, { current: 1, touring: false, quiet: false, panelsOpen: false });
  });
  check('navigation reads live current state and preserves repeat behavior', () => {
    const h = harness(install);
    h.state.current = 23;
    h.dispatch(keyEvent('ArrowRight'));
    h.dispatch(keyEvent('ArrowRight', { repeat: true }));
    h.dispatch(keyEvent('ArrowLeft'));
    assert.deepEqual(h.actions, [['jump', 24], ['jump', 25], ['jump', 24]]);
  });
  check('boundary indices remain delegated to the existing jump contract', () => {
    const h = harness(install);
    h.state.current = 0;
    h.dispatch(keyEvent('ArrowLeft'));
    assert.deepEqual(h.actions, [['jump', -1]]);
  });

  const keys = ['0', 'ArrowRight', 'ArrowLeft', 'h'];
  const ignored = [
    ...['ctrlKey', 'altKey', 'metaKey', 'shiftKey'].map(name => [name, () => ({ [name]: true })]),
    ['defaultPrevented', () => ({ defaultPrevented: true })],
    ['IME composing', () => ({ isComposing: true })],
    ...['INPUT', 'SELECT', 'TEXTAREA', 'OPTION'].map(tag => [tag, () => ({ target: element(tag) })]),
    ['editable itself', () => ({ target: element('DIV', { contenteditable: '' }) })],
    ['editable descendant', () => ({ target: element('SPAN', {}, element('DIV', { contenteditable: 'true' })) })],
    ['plaintext-only descendant', () => ({ target: element('SPAN', {}, element('DIV', { contenteditable: 'plaintext-only' })) })],
    ['browser inherited editability', () => ({ target: { ...element(), isContentEditable: true } })],
    ['shadow DOM input', () => {
      const input = element('INPUT'), host = element('CUSTOM-EDITOR');
      return { target: host, composedPath: () => [input, {}, host] };
    }],
    ['shadow DOM editable', () => {
      const editor = { ...element(), isContentEditable: true }, host = element('CUSTOM-EDITOR');
      return { target: host, composedPath: () => [editor, {}, host] };
    }],
    ...['textbox', 'searchbox', 'combobox', 'spinbutton', 'slider', 'listbox'].map(role =>
      [role + ' descendant', () => ({ target: element('SPAN', {}, element('DIV', { role })) })])
  ];
  for (const [name, options] of ignored) for (const key of keys) check(name + ' ignores ' + key, () => {
    const h = harness(install);
    h.state.touring = true;
    const event = h.dispatch(keyEvent(key, options()));
    assert.deepEqual(h.actions, []);
    assert.equal(event.cancelCount, 0);
    assert.deepEqual(h.state, { current: 4, touring: true, quiet: true, panelsOpen: true });
  });
  for (const tag of ['INPUT', 'SELECT', 'TEXTAREA']) check(tag + ' Escape preserves existing exit behavior', () => {
    const h = harness(install);
    h.state.touring = true;
    h.dispatch(keyEvent('Escape', { target: element(tag) }));
    assert.deepEqual(h.actions, [['closePanels'], ['restoreInterface'], ['jump', 1]]);
  });
  for (const flag of ['ctrlKey', 'altKey', 'metaKey', 'shiftKey', 'defaultPrevented', 'isComposing']) {
    check(flag + ' Escape remains owned by browser or editor', () => {
      const h = harness(install);
      h.state.touring = true;
      const event = h.dispatch(keyEvent('Escape', { [flag]: true, target: element('SELECT') }));
      assert.deepEqual(h.actions, []);
      assert.equal(event.cancelCount, 0);
    });
  }

  check('contenteditable=false island permits navigation', () => {
    const editor = element('DIV', { contenteditable: 'true' });
    const island = element('DIV', { contenteditable: 'false' }, editor);
    const h = harness(install);
    h.dispatch(keyEvent('ArrowRight', { target: element('SPAN', {}, island) }));
    assert.deepEqual(h.actions, [['jump', 5]]);
  });
  check('unknown contenteditable value inherits its parent', () => {
    const h = harness(install);
    h.dispatch(keyEvent('h', { target: element('DIV', { contenteditable: 'inherit' }, element('DIV', { contenteditable: 'TRUE' })) }));
    assert.deepEqual(h.actions, []);
  });
  for (const key of ['Enter', ' ', 'Space', 'ArrowUp', 'ArrowDown', 'a', 'Home', 'End']) {
    check('button ' + JSON.stringify(key) + ' retains native default', () => {
      const h = harness(install);
      const event = h.dispatch(keyEvent(key, { target: element('BUTTON') }));
      assert.deepEqual(h.actions, []);
      assert.equal(event.defaultPrevented, false);
      assert.equal(event.cancelCount, 0);
    });
  }
  check('nonstandard layout keeps physical KeyH shortcut', () => {
    const h = harness(install);
    h.dispatch(keyEvent('з', { code: 'KeyH' }));
    assert.deepEqual(h.actions, [['toggleInterface']]);
  });
  check('uninstall is idempotent and stops dispatch', () => {
    const h = harness(install);
    assert.equal(h.listeners.size, 1);
    h.uninstall();
    h.uninstall();
    const event = h.dispatch(keyEvent('ArrowRight'));
    assert.equal(h.listeners.size, 0);
    assert.deepEqual(h.actions, []);
    assert.equal(event.defaultPrevented, false);
  });
  check('independent installations dispose only their own listener', () => {
    const h = harness(install);
    const uninstallSecond = install(h.callbacks);
    assert.equal(h.listeners.size, 2);
    h.uninstall();
    h.dispatch(keyEvent('0'));
    assert.deepEqual(h.actions, [['jump', 0]]);
    uninstallSecond();
    assert.equal(h.listeners.size, 0);
  });
  check('default event target is the browser global', () => {
    const h = harness(install);
    h.uninstall();
    const originalAdd = Object.getOwnPropertyDescriptor(globalThis, 'addEventListener');
    const originalRemove = Object.getOwnPropertyDescriptor(globalThis, 'removeEventListener');
    try {
      globalThis.addEventListener = h.eventTarget.addEventListener;
      globalThis.removeEventListener = h.eventTarget.removeEventListener;
      const { eventTarget, ...callbacks } = h.callbacks;
      const uninstall = install(callbacks);
      h.dispatch(keyEvent('0'));
      assert.deepEqual(h.actions, [['jump', 0]]);
      uninstall();
      assert.equal(h.listeners.size, 0);
    } finally {
      if (originalAdd) Object.defineProperty(globalThis, 'addEventListener', originalAdd);
      else delete globalThis.addEventListener;
      if (originalRemove) Object.defineProperty(globalThis, 'removeEventListener', originalRemove);
      else delete globalThis.removeEventListener;
    }
  });
  check('invalid callback contracts fail before adding any listener', () => {
    const h = harness(install);
    h.uninstall();
    for (const name of ['jump', 'getCurrent', 'isTouring', 'closePanels', 'restoreInterface', 'toggleInterface']) {
      assert.throws(() => install({ ...h.callbacks, [name]: undefined }), TypeError);
    }
    assert.throws(() => install({ ...h.callbacks, eventTarget: {} }), TypeError);
    assert.throws(() => install(null), TypeError);
    assert.equal(h.listeners.size, 0);
  });
  console.log(`RESULT: ${oldFailures} expected legacy failures reproduced; ${passed} new checks passed.`);
}

main().catch(error => { console.error(error); process.exitCode = 1; });
