import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';

export type Scene = {
  clip: string; // the moving scene, already cropped to width x shot, made by studio/motion.py; it starts with the fade-in
  move?: 'day-vao' | 'keo-ra' | 'sang-trai' | 'sang-phai' | 'len' | 'xuong' | 'rung' | 'dung-yen'; // camera, chosen by the story
  cards: {file: string; from: number}[]; // transparent caption layers, full frame, one after another
  frames: number;
};
export type StoryProps = {
  fps: number; width: number; height: number; shot: number; panel: string; overlap: number; scenes: Scene[];
  calm?: boolean; // experimental stories: sharper picture (gentler zoom, light fog, short dissolve, no doubled layer)
};

const ease = Easing.inOut(Easing.cubic);

const SceneView: React.FC<{scene: Scene; index: number; props: StoryProps; lead: number}> = ({scene, index, props, lead}) => {
  const frame = useCurrentFrame();
  const {width, shot, overlap} = props;
  const local = Math.max(0, frame - lead); // frames since this scene's own start
  const t = interpolate(local, [0, scene.frames], [0, 1], {extrapolateRight: 'clamp', easing: ease});

  // Camera: a slow push-in with eased speed, panning sideways on every third scene.
  // A scene that names its own camera move uses that instead.
  const {move} = scene, far = props.calm ? 0.06 : 0.1, side = props.calm ? 24 : 40;
  let zoom = props.calm ? (index % 2 === 0 ? 1.0 + 0.025 * t : 1.025 - 0.025 * t) : index % 2 === 0 ? 1.02 + 0.08 * t : 1.1 - 0.08 * t;
  let pan = index % 3 === 2 ? interpolate(t, [0, 1], [-34, 34]) : 0;
  let lift = interpolate(t, [0, 1], [10, -10]);
  if (move) {
    zoom = move === 'day-vao' ? 1.01 + far * t : move === 'keo-ra' ? 1.01 + far * (1 - t) : move === 'dung-yen' ? 1.01 : 1.09;
    pan = move === 'sang-trai' ? side - 2 * side * t : move === 'sang-phai' ? 2 * side * t - side : 0;
    lift = move === 'len' ? 2 * side * t - side : move === 'xuong' ? side - 2 * side * t : 0;
    if (move === 'rung') { // a hand-held tremble, the same on every render
      pan = 7 * Math.sin(local * 0.9) + 4 * Math.sin(local * 2.3);
      lift = 6 * Math.sin(local * 1.1 + 1) + 3 * Math.sin(local * 2.7);
    }
  }

  if (pan && !move) zoom = Math.max(zoom, 1.07); // a sideways pan must never show the edge of the picture

  // The scene fades in over the end of the previous one; the first scene starts fully visible.
  const fadeIn = index === 0 ? 1 : interpolate(frame, [0, overlap], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.ease)});
  // Caption slides up a little while it fades in.
  // Where the caption has its own dark panel, the panel comes with the picture: otherwise the bare lower part of the picture shows.
  const cardIn = index === 0 ? 1 : interpolate(frame, [overlap * .4, overlap * 1.9], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});

  // Fog: a seamless strip drifting left, each scene starting at another offset.
  const drift = -(((local * 1.3 + index * 211) % (width * 2)));

  const picture = props.calm && index === 0 ? props.height : shot; // the cover of a long video fills the whole frame
  const layer: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width, height: picture, ...(props.calm ? {filter: 'brightness(1.14) contrast(1.07) saturate(1.06)'} : {})};
  return (
    <AbsoluteFill style={{opacity: fadeIn}}>
      <AbsoluteFill style={{backgroundColor: props.panel}} />
      <div style={{...layer, overflow: 'hidden'}}>
        <div style={{...layer, transform: `translate(${pan}px, ${lift}px) scale(${zoom})`, transformOrigin: '50% 38%'}}>
          <OffthreadVideo src={staticFile(scene.clip)} muted style={{...layer}} />
        </div>
        <Img src={staticFile('suong.png')} style={{position: 'absolute', top: 0, left: 0, height: picture, width: width * 4, transform: `translateX(${drift}px)`, opacity: props.calm ? 0 : 0.9}} />
      </div>
      <AbsoluteFill style={{opacity: picture < props.height ? 1 : cardIn, transform: `translateY(${(1 - cardIn) * 26}px)`}}>
        {scene.cards.map((card, step) => (local >= card.from || (step === 0 && picture < props.height)) && local < (scene.cards[step + 1]?.from ?? Infinity)
          ? <Img key={card.file} src={staticFile(card.file)} style={{width: props.width, height: props.height}} /> : null)}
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
