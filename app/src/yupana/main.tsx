import React from 'react';
import { createRoot } from 'react-dom/client';
import Yupana from './Yupana';
import './yupana.css';

createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <Yupana />
  </React.StrictMode>,
);
