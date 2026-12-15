import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';

export type Scene = {
  still: string; // picture, already cropped to width x shot
  second?: string; // the same picture a moment later
  card: string; // transparent caption layer, full frame
  frames: number;
};
export type StoryProps = {
  fps: number; width: number; height: number; shot: number; panel: string; overlap: number; scenes: Scene[];
};

const ease = Easing.inOut(Easing.cubic);

const SceneView: React.FC<{scene: Scene; index: number; props: StoryProps; lead: number}> = ({scene, index, props, lead}) => {
  const frame = useCurrentFrame();
  const {width, shot, overlap} = props;
  const local = Math.max(0, frame - lead); // frames since this scene's own start
  const t = interpolate(local, [0, scene.frames], [0, 1], {extrapolateRight: 'clamp', easing: ease});

  // Camera: a slow push-in with eased speed, panning sideways on every third scene.
  const zoom = index % 2 === 0 ? 1.02 + 0.08 * t : 1.1 - 0.08 * t;
  const pan = index % 3 === 2 ? interpolate(t, [0, 1], [-34, 34]) : 0;
  const lift = interpolate(t, [0, 1], [10, -10]);

  // The scene fades in over the end of the previous one; the first scene starts fully visible.
  const fadeIn = index === 0 ? 1 : interpolate(frame, [0, overlap], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.ease)});
  // Caption slides up a little while it fades in.
  const cardIn = index === 0 ? 1 : interpolate(frame, [overlap * .4, overlap * 1.9], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});

  // Second moment: dissolve into it from 42% of the scene, over 1.1 seconds.
  const start = scene.frames * 0.42, length = props.fps * 1.1;
  const secondOpacity = scene.second ? interpolate(local, [start, start + length], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease}) : 0;

  // Fog: a seamless strip drifting left, each scene starting at another offset.
  const drift = -(((local * 1.3 + index * 211) % (width * 2)));

  const layer: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width, height: shot};
  return (
    <AbsoluteFill style={{opacity: fadeIn}}>
      <AbsoluteFill style={{backgroundColor: props.panel}} />
      <div style={{...layer, overflow: 'hidden'}}>
        <div style={{...layer, transform: `translate(${pan}px, ${lift}px) scale(${zoom})`, transformOrigin: '50% 38%'}}>
          <Img src={staticFile(scene.still)} style={{...layer}} />
          {scene.second ? <Img src={staticFile(scene.second)} style={{...layer, opacity: secondOpacity}} /> : null}
        </div>
        <Img src={staticFile('suong.png')} style={{position: 'absolute', top: 0, left: 0, height: shot, width: width * 4, transform: `translateX(${drift}px)`, opacity: 0.9}} />
      </div>
      <AbsoluteFill style={{opacity: cardIn, transform: `translateY(${(1 - cardIn) * 26}px)`}}>
        <Img src={staticFile(scene.card)} style={{width: props.width, height: props.height}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Story: React.FC<StoryProps> = (props) => {
  const starts: number[] = [];
  props.scenes.reduce((sum, scene) => (starts.push(sum), sum + scene.frames), 0);
  return (
    <AbsoluteFill style={{backgroundColor: props.panel}}>
      {props.scenes.map((scene, index) => {
        const lead = index === 0 ? 0 : props.overlap; // a scene starts fading in this many frames early
        return (
          <Sequence key={index} from={starts[index] - lead} durationInFrames={scene.frames + lead}>
            <SceneView scene={scene} index={index} props={props} lead={lead} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
