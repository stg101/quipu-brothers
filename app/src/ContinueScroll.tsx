import { useEffect, useRef, useState } from 'react';
import { ArrowDown, ArrowRight, ArrowUp, ArrowLeft } from 'lucide-react';

const threshold = 180;

/** Un gesto adicional en cada extremo navega; la inercia de llegada no basta. */
export default function ContinueScroll({ title, onContinue, direction = 'down' }: { title: string; onContinue: () => void; direction?: 'up' | 'down' }) {
  const [progress, setProgress] = useState(0);
  const action = useRef(onContinue);
  useEffect(() => {action.current = onContinue;}, [onContinue]);

  useEffect(() => {
    let edgeSince = 0, lastInput = 0, amount = 0;
    let armed = false, committed = false, touchEligible = false, touchY = 0;
    const sign = direction === 'up' ? -1 : 1;
    const atEdge = () => direction === 'up' ? window.scrollY<=3 : window.scrollY+window.innerHeight >= document.documentElement.scrollHeight-3;
    const blocked = (target: EventTarget | null) => !!document.querySelector('dialog[open]') ||
      (target instanceof Element && !!target.closest('aside, dialog, input, textarea, select, [contenteditable="true"]'));
    const reset = () => {amount = 0;armed = false;setProgress(0);};
    const trackEdge = () => {
      if (atEdge()) {if (!edgeSince) edgeSince = performance.now();}
      else {edgeSince = 0;reset();}
    };
    const accumulate = (delta: number) => {
      amount = Math.min(threshold, amount+Math.min(delta,80));
      setProgress(amount/threshold);
    };
    const finish = () => {
      if (committed || amount < threshold || !atEdge()) return;
      committed = true;
      action.current();
    };
    const wheel = (event: WheelEvent) => {
      if (committed || blocked(event.target) || event.ctrlKey || Math.abs(event.deltaX)>Math.abs(event.deltaY)) return;
      const now = performance.now(), gap = now-lastInput;
      lastInput = now;
      if (event.deltaY*sign <= 0) {reset();return;}
      trackEdge();
      if (!edgeSince || now-edgeSince<400) return;
      // Un pequeño descanso distingue una nueva intención de la inercia del trackpad.
      if (!armed && gap<180) return;
      if (gap>1400) reset();
      armed = true;
      const delta = event.deltaY*sign*(event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? window.innerHeight : 1);
      accumulate(delta);
      finish();
    };
    const touchStart = (event: TouchEvent) => {
      touchEligible = !committed && !blocked(event.target) && event.touches.length === 1 && atEdge() && !!edgeSince && performance.now()-edgeSince>=400;
      touchY = event.touches[0]?.clientY || 0;
      reset();
    };
    const touchMove = (event: TouchEvent) => {
      if (!touchEligible || event.touches.length !== 1 || !atEdge()) return;
      const currentY = event.touches[0].clientY;
      const delta = (touchY-currentY)*sign;
      touchY = currentY;
      if (delta>0) accumulate(delta);
      else {touchEligible = false;reset();}
    };
    const touchEnd = () => {if (touchEligible) finish();touchEligible = false;};
    const touchCancel = () => {touchEligible = false;reset();};
    trackEdge();
    window.addEventListener('scroll', trackEdge, {passive:true});
    window.addEventListener('wheel', wheel, {passive:true});
    window.addEventListener('touchstart', touchStart, {passive:true});
    window.addEventListener('touchmove', touchMove, {passive:true});
    window.addEventListener('touchend', touchEnd, {passive:true});
    window.addEventListener('touchcancel', touchCancel, {passive:true});
    return () => {
      window.removeEventListener('scroll', trackEdge);
      window.removeEventListener('wheel', wheel);
      window.removeEventListener('touchstart', touchStart);
      window.removeEventListener('touchmove', touchMove);
      window.removeEventListener('touchend', touchEnd);
      window.removeEventListener('touchcancel', touchCancel);
    };
  }, [direction]);

  return <div className={`continue-scroll ${direction === 'up' ? 'is-previous' : 'is-next'}`}>
    {direction === 'up' ? <ArrowUp size={20} aria-hidden="true"/> : <ArrowDown size={20} aria-hidden="true"/>}
    <p>{direction === 'up' ? 'Sigue subiendo para volver' : 'Sigue desplazándote para continuar'}</p>
    <button onClick={onContinue}>{direction === 'up' && <ArrowLeft size={17}/>} {title} {direction === 'down' && <ArrowRight size={17}/>}</button>
    <div className="continue-scroll-track" aria-hidden="true"><span style={{transform:`scaleX(${progress})`}}/></div>
  </div>;
}
