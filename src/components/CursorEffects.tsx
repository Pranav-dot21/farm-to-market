import {useEffect,useRef} from 'react';
export default function CursorEffects(){
 const ring=useRef<HTMLDivElement>(null);
 useEffect(()=>{
  const media=matchMedia('(pointer:fine) and (prefers-reduced-motion:no-preference)');
  const move=(event:PointerEvent)=>{if(!ring.current)return;ring.current.hidden=!media.matches;if(media.matches)ring.current.style.transform=`translate3d(${event.clientX-15}px,${event.clientY-15}px,0)`;};
  const hide=()=>{if(ring.current)ring.current.hidden=true;};
  window.addEventListener('pointermove',move,{passive:true});document.addEventListener('pointerleave',hide);window.addEventListener('blur',hide);
  return()=>{window.removeEventListener('pointermove',move);document.removeEventListener('pointerleave',hide);window.removeEventListener('blur',hide);};
 },[]);
 return <div ref={ring} hidden className="crop-cursor-ring" aria-hidden="true"/>;
}
