import { useEffect, useRef, useState } from 'react';
import { ArrowDown, ArrowRight } from 'lucide-react';

const threshold = 180;

/** Un gesto adicional al final continúa; el impulso que nos llevó abajo no basta. */
export default function ContinueScroll({ title, onContinue }: { title: string; onContinue: () => void }) {
  const [progress, setProgress] = useState(0);
  const action = useRef(onContinue);
  useEffect(() => {action.current = onContinue;}, [onContinue]);

  useEffect(() => {
    let bottomSince = 0, lastInput = 0, amount = 0;
    let armed = false, committed = false, touchEligible = false, touchY = 0;
    const atBottom = () => window.scrollY+window.innerHeight >= document.documentElement.scrollHeight-3;
    const blocked = (target: EventTarget | null) => !!document.querySelector('dialog[open]') ||
      (target instanceof Element && !!target.closest('aside, dialog, input, textarea, select, [contenteditable="true"]'));
    const reset = () => {amount = 0;armed = false;setProgress(0);};
    const trackBottom = () => {
      if (atBottom()) {if (!bottomSince) bottomSince = performance.now();}
      else {bottomSince = 0;reset();}
    };
    const accumulate = (delta: number) => {
      amount = Math.min(threshold, amount+Math.min(delta,80));
      setProgress(amount/threshold);
    };
    const finish = () => {
      if (committed || amount < threshold || !atBottom()) return;
      committed = true;
      action.current();
    };
    const wheel = (event: WheelEvent) => {
      if (committed || blocked(event.target) || event.ctrlKey || Math.abs(event.deltaX)>Math.abs(event.deltaY)) return;
      const now = performance.now(), gap = now-lastInput;
      lastInput = now;
      if (event.deltaY <= 0) {reset();return;}
      trackBottom();
      if (!bottomSince || now-bottomSince<400) return;
      // Un pequeño descanso distingue una nueva intención de la inercia del trackpad.
      if (!armed && gap<180) return;
      if (gap>1400) reset();
      armed = true;
      const delta = event.deltaY*(event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? window.innerHeight : 1);
      accumulate(delta);
      finish();
    };
    const touchStart = (event: TouchEvent) => {
      touchEligible = !committed && !blocked(event.target) && event.touches.length === 1 && atBottom() && !!bottomSince && performance.now()-bottomSince>=400;
      touchY = event.touches[0]?.clientY || 0;
      reset();
    };
    const touchMove = (event: TouchEvent) => {
      if (!touchEligible || event.touches.length !== 1 || !atBottom()) return;
      const currentY = event.touches[0].clientY;
      const delta = touchY-currentY;
      touchY = currentY;
      if (delta>0) accumulate(delta);
      else {touchEligible = false;reset();}
    };
    const touchEnd = () => {if (touchEligible) finish();touchEligible = false;};
    const touchCancel = () => {touchEligible = false;reset();};
    trackBottom();
    window.addEventListener('scroll', trackBottom, {passive:true});
    window.addEventListener('wheel', wheel, {passive:true});
    window.addEventListener('touchstart', touchStart, {passive:true});
    window.addEventListener('touchmove', touchMove, {passive:true});
    window.addEventListener('touchend', touchEnd, {passive:true});
    window.addEventListener('touchcancel', touchCancel, {passive:true});
    return () => {
      window.removeEventListener('scroll', trackBottom);
      window.removeEventListener('wheel', wheel);
      window.removeEventListener('touchstart', touchStart);
      window.removeEventListener('touchmove', touchMove);
      window.removeEventListener('touchend', touchEnd);
      window.removeEventListener('touchcancel', touchCancel);
    };
  }, []);

  return <div className="continue-scroll">
    <ArrowDown size={20} aria-hidden="true"/>
    <p>Sigue desplazándote para continuar</p>
    <button onClick={onContinue}>{title}<ArrowRight size={17}/></button>
    <div className="continue-scroll-track" aria-hidden="true"><span style={{transform:`scaleX(${progress})`}}/></div>
  </div>;
}
