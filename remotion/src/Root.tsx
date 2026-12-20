import React from 'react';
import {Composition} from 'remotion';
import {Video, VideoProps} from './Video';

const padrao: VideoProps = {base: '', timeline: null};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Video"
    component={Video}
    fps={30}
    width={1920}
    height={1080}
    durationInFrames={150}
    defaultProps={padrao}
    calculateMetadata={({props}) => {
      const t = props.timeline;
      if (!t) return {};
      return {
        fps: t.fps,
        width: t.largura,
        height: t.altura,
        durationInFrames: Math.ceil(t.duracao_total * t.fps),
      };
    }}
  />
);
