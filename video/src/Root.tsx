import React from 'react';
import {Composition, CalculateMetadataFunction} from 'remotion';
import {Story, StoryProps} from './Story';

const fallback: StoryProps = {fps: 30, width: 1080, height: 1920, shot: 1560, panel: '#0b0e16', overlap: 14, scenes: []};

const metadata: CalculateMetadataFunction<StoryProps> = ({props}) => ({
  durationInFrames: Math.max(1, props.scenes.reduce((sum, scene) => sum + scene.frames, 0)),
  fps: props.fps,
  width: props.width,
  height: props.height,
});

export const Root: React.FC = () => (
  <Composition
    id="Story"
    component={Story}
    durationInFrames={30}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={fallback}
    calculateMetadata={metadata}
  />
);
