import React from 'react';
import { createRoot } from 'react-dom/client';
import { MotionConfig } from 'motion/react';
import '@fontsource-variable/dm-sans';
import '@fontsource/ibm-plex-mono/400.css';
import MethodologyApp from './MethodologyApp';
import './style.css';
import './methodology.css';

createRoot(document.getElementById('root')!).render(
  <React.StrictMode><MotionConfig reducedMotion="user"><MethodologyApp /></MotionConfig></React.StrictMode>,
);
