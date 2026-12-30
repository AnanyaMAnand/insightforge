import React from "react";
import ReactDOM from "react-dom/client";
import {
  QueryClient,
  QueryClientProvider
} from "@tanstack/react-query";
import {
  BrowserRouter
} from "react-router-dom";
import { ThemeProvider, CssBaseline } from '@mui/material';
import theme from './styles/muiTheme';

import App from "./App";

import "./styles/variables.css";
import "./styles/globals.css";
import "./styles/components.css";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: 1,
      refetchOnWindowFocus: false
    }
  }
});

ReactDOM.createRoot(
  document.getElementById("root")!
).render(
  <React.StrictMode>
    <QueryClientProvider
      client={queryClient}
    >
      <ThemeProvider theme={theme}>
        <CssBaseline />
      <BrowserRouter>
        <App />
      </BrowserRouter>
      </ThemeProvider>
    </QueryClientProvider>
  </React.StrictMode>
);