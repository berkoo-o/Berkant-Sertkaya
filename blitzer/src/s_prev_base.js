// Vorschau nur der Grundlage (c_base.js): stiltest.html?s=_prev_base
import {base} from './c_base.js';
import {overlay} from './ov.js';
await overlay('');
const B = await base();
B.render();
