import React from 'react';
import {AbsoluteFill, Composition, registerRoot, getInputProps, Sequence, useCurrentFrame, interpolate, spring} from 'remotion';

const {scenes, width, height, fps, label} = getInputProps();
const unit = Math.min(width, height);
const Slide = ({scene, index}) => {
  const frame = useCurrentFrame();
  const enter = spring({frame, fps, config:{damping:22}});
  const fade = interpolate(frame,[scene.frames-6,scene.frames],[1,0],{extrapolateLeft:'clamp'});
  const pale = index%2 === 1;
  const ink = pale ? '#112940' : '#faf5e6';
  const accent = pale ? '#c7491f' : '#ffc29b';
  const size = unit * Math.min(0.116, 1.27/Math.sqrt(scene.text.length+40), 1.22/Math.max(...scene.text.split(/\s+/).map(w=>w.length)));
  return <AbsoluteFill style={{background:pale?'#faf5e6':'#112940',color:ink,padding:unit*.09,fontFamily:'Arial,sans-serif'}}>
    <div style={{display:'flex', justifyContent:'space-between',fontSize:unit*.033, fontWeight:700,letterSpacing:unit*.004, borderBottom:'2px solid',paddingBottom:unit*.03}}>
      <span>{label.toUpperCase()}</span><span>{String(index+1).padStart(2,'0')} / {scenes.length}</span>
    </div>
    <svg width={unit*.28} height={unit*.28} viewBox="0 0 200 200" style={{position:'absolute',top:height*.18,right:unit*.08, opacity:.5,transform:'rotate('+ (frame*0.6+index*22)+'deg)'}}>
      {Array.from({length:18},(_,i)=><ellipse key={i} cx="100" cy="100" rx="96" ry={8+enter*29} fill="none" stroke={accent} strokeWidth="1.5" transform={'rotate('+10*i+' 100 100)'}/>)}
    </svg>
    <div style={{margin:'auto 0',opacity:enter*fade,transform:'translateY('+ (1-enter)*unit*.1+'px)', fontWeight:700,fontSize:size,lineHeight:1.05,letterSpacing:'-0.04em',overflowWrap:'anywhere',maxWidth:'93%'}}>{scene.text}</div>
    <div style={{background:accent,width:((index+frame/scene.frames)/scenes.length*100)+'%',height:unit*.012}}/>
  </AbsoluteFill>;
};
const Movie = () => <AbsoluteFill>{scenes.map((s,i)=><Sequence key={i} from={s.start} durationInFrames={s.frames}><Slide index={i} scene={s}/></Sequence>)}</AbsoluteFill>;
registerRoot(()=> <Composition id="Brilliant" component={Movie} durationInFrames={scenes.reduce((n,s)=>n+s.frames,0)} fps={fps} width={width} height={height}/>);
