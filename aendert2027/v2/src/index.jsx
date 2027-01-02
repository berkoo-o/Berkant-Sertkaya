import {registerRoot, Composition} from 'remotion'; import React from 'react'; import {Film} from './Film.jsx'; import {L, N} from '../../src/zeit.js';
registerRoot(() => <Composition id="Aendert2027" component={Film} durationInFrames={N} fps={50} width={1080} height={1920} defaultProps={{n: 16, v: 0}} />);
