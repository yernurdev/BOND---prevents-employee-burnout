import { QueryClientProvider } from '@tanstack/react-query';
import { App as AntApp, ConfigProvider } from 'antd';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router-dom';
import { queryClient } from './api/queryClient';
import { App } from './App';
import { restoreSession } from './auth/session';
import './styles.css';
import { theme } from './theme';
import { watchForUpdates } from './update';

const root = document.getElementById('root');
if (!root) throw new Error('index.html has no #root');

watchForUpdates();
await restoreSession();

createRoot(root).render(
  <StrictMode>
    <ConfigProvider theme={theme}>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <AntApp component={false}>
            <App />
          </AntApp>
        </BrowserRouter>
      </QueryClientProvider>
    </ConfigProvider>
  </StrictMode>,
);
