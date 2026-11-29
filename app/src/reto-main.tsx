import React from 'react';
import { createRoot } from 'react-dom/client';
import { MotionConfig } from 'motion/react';
import '@fontsource-variable/dm-sans';
import '@fontsource/ibm-plex-mono/400.css';
import ChallengeApp from './ChallengeApp';
import './style.css';
import './challenge.css';

createRoot(document.getElementById('root')!).render(
  <React.StrictMode><MotionConfig reducedMotion="user"><ChallengeApp /></MotionConfig></React.StrictMode>,
);
