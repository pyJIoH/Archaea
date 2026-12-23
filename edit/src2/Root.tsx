import React from 'react'; import { Composition } from 'remotion'; import { Film } from './Film'; import tl from '../../timeline.json';
export const Root: React.FC = () => (<Composition id="film" component={Film} width={1080} height={1920} fps={30} durationInFrames={tl.frames} defaultProps={{ dir: 'frames', step: 1, audio: true }} />);
