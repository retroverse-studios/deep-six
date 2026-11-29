// The Deep Six player: 6502.ts's embeddable emulator, Stellerator (MIT,
// Christian Speckner and contributors), with the console's switches as page
// buttons. Built into ../player/player.js by `npm run build`.
//
//   DeepSixPlayer.mount({ canvas, rom: 'piton.bin', worker: '../player/worker.js',
//                         keys: element, onState: fn })
//   -> { start(), reset(down), select(down), leftDifficulty(a), stop() }
import * as stelleratorModule from '6502.ts/lib/web/embedded/stellerator/Stellerator';

// The module is CommonJS and bundlers wrap its export in different ways.
function unwrap(m) {
  let v = m;
  while (v && typeof v !== 'function' && 'Stellerator' in v) v = v.Stellerator;
  while (v && typeof v !== 'function' && 'default' in v) v = v.default;
  return v;
}
const Stellerator = unwrap(stelleratorModule);

function mount({ canvas, rom, worker, keys, onState }) {
  const s = new Stellerator(canvas, worker, {
    keyboardTarget: keys || document,
    fullscreenViaKeyboard: false,
    pauseViaKeyboard: false,
    resetViaKeyboard: false,
    enableGamepad: true,
    enableTouch: false,
    tvEmulation: 'composite',
    scalingMode: 'qis',
    phosphorLevel: 0.5,
    scanlineLevel: 0.2,
  });
  const panel = () => s.getControlPanel();
  const say = (state) => onState && onState(state);
  let bytes = null;
  return {
    async start() {
      say('loading');
      if (!bytes) {
        const r = await fetch(rom);
        if (!r.ok) throw new Error(`Could not load ${rom}: ${r.status}`);
        bytes = new Uint8Array(await r.arrayBuffer());
      }
      const state = await s.run(bytes, 'ntsc');
      if (state === 'error') throw s.lastError() || new Error('The emulator could not start the game.');
      say('running');
      s.resize();
    },
    // The console's switches. RESET and SELECT are buttons: held while down.
    reset(down) { panel().reset().toggle(down); },
    select(down) { panel().select().toggle(down); },
    // The left difficulty switch: true is A, false is B. Its switch reads
    // true at B on 6502.ts's control panel.
    leftDifficulty(a) { panel().difficultyPlayer1().toggle(!a); },
    resize() { s.resize(); },
    async stop() { await s.stop(); say('stopped'); },
  };
}

window.DeepSixPlayer = { mount };
