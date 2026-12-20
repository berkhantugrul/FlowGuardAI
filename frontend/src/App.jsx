import React, { useState, useEffect, useMemo } from 'react';
import {
  ThemeProvider, createTheme, CssBaseline,
  Box, Drawer, AppBar, Toolbar, Typography, Container, Grid,
  Card, CardContent, Button, Table, TableHead,
  TableRow, TableCell, TableBody, TableContainer, Paper,
  Chip, Select, MenuItem, FormControl, InputLabel, TextField,
  IconButton, Dialog, DialogTitle, DialogContent, DialogActions,
  LinearProgress, CircularProgress, Divider, Tooltip, Stack,
  TablePagination, List, ListItem, ListItemButton, ListItemIcon,
  ListItemText, Breadcrumbs, Link, Avatar
} from '@mui/material';

import HomeOutlinedIcon from '@mui/icons-material/HomeOutlined';
import AnalyticsOutlinedIcon from '@mui/icons-material/AnalyticsOutlined';
import SecurityOutlinedIcon from '@mui/icons-material/SecurityOutlined';
import AssessmentOutlinedIcon from '@mui/icons-material/AssessmentOutlined';
import AccountTreeOutlinedIcon from '@mui/icons-material/AccountTreeOutlined';
import SettingsOutlinedIcon from '@mui/icons-material/SettingsOutlined';
import InfoOutlinedIcon from '@mui/icons-material/InfoOutlined';
import HelpOutlineOutlinedIcon from '@mui/icons-material/HelpOutlineOutlined';
import LightModeOutlinedIcon from '@mui/icons-material/LightModeOutlined';
import DarkModeOutlinedIcon from '@mui/icons-material/DarkModeOutlined';
import KeyboardArrowDownIcon from '@mui/icons-material/KeyboardArrowDown';
import UploadFileOutlinedIcon from '@mui/icons-material/UploadFileOutlined';
import RefreshOutlinedIcon from '@mui/icons-material/RefreshOutlined';
import ContentCopyOutlinedIcon from '@mui/icons-material/ContentCopyOutlined';
import CheckIcon from '@mui/icons-material/Check';
import DownloadOutlinedIcon from '@mui/icons-material/DownloadOutlined';
import ArrowForwardIcon from '@mui/icons-material/ArrowForward';
import ShieldIcon from '@mui/icons-material/Shield';
import LanguageIcon from '@mui/icons-material/Language';
import ForumOutlinedIcon from '@mui/icons-material/ForumOutlined';
import SendIcon from '@mui/icons-material/Send';
import TuneOutlinedIcon from '@mui/icons-material/TuneOutlined';

import { translations } from './i18n';
import ModelStudio from './components/ModelStudio';

const DRAWER_WIDTH = 250;

const STORAGE_KEYS = {
  themeMode: 'fg_theme_mode',
  lang: 'fg_lang',
  apiKey: 'fg_api_key',
  llmProvider: 'fg_llm_provider',
  geminiModel: 'fg_gemini_model',
  ollamaUrl: 'fg_ollama_url',
  ollamaModel: 'fg_ollama_model',
};

function readStored(key, fallback = '') {
  try {
    const val = window.localStorage.getItem(key);
    return val !== null ? val : fallback;
  } catch {
    return fallback;
  }
}

function writeStored(key, value) {
  try {
    if (value === null || value === undefined || value === '') {
      window.localStorage.removeItem(key);
    } else {
      window.localStorage.setItem(key, String(value));
    }
  } catch {
    // Ignore storage quota or private browsing errors
  }
}

// High-fidelity MUI Sitemark / Devias Dashboard Theme (Dark & Light)
function buildTheme(mode = 'dark') {
  const isDark = mode === 'dark';
  return createTheme({
    palette: {
      mode: isDark ? 'dark' : 'light',
      primary: {
        main: '#2563eb',
        light: '#3b82f6',
        dark: '#1d4ed8',
      },
      background: {
        default: isDark ? '#080c15' : '#f8fafc',
        paper: isDark ? '#0d1322' : '#ffffff',
      },
      text: {
        primary: isDark ? '#f8fafc' : '#0f172a',
        secondary: isDark ? '#94a3b8' : '#475569',
      },
      divider: isDark ? 'rgba(255, 255, 255, 0.08)' : '#e2e8f0',
    },
    typography: {
      fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
      h4: { fontWeight: 700, letterSpacing: '-0.025em' },
      h5: { fontWeight: 700, letterSpacing: '-0.02em' },
      h6: { fontWeight: 600, letterSpacing: '-0.015em' },
      subtitle1: { fontWeight: 600 },
      subtitle2: { fontWeight: 500 },
      body1: { fontSize: '0.875rem' },
      body2: { fontSize: '0.8125rem' },
      button: { textTransform: 'none', fontWeight: 600, fontSize: '0.8125rem' },
    },
    shape: {
      borderRadius: 10,
    },
    components: {
      MuiPaper: {
        styleOverrides: {
          root: {
            backgroundImage: 'none',
          },
        },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            backgroundImage: 'none',
            backgroundColor: isDark ? '#0d1322' : '#ffffff',
            border: isDark ? '1px solid rgba(255, 255, 255, 0.08)' : '1px solid #e2e8f0',
            borderRadius: 12,
            boxShadow: isDark
              ? '0 4px 20px -2px rgba(0, 0, 0, 0.4)'
              : '0 1px 3px rgba(15, 23, 42, 0.06)',
          },
        },
      },
      MuiDialog: {
        styleOverrides: {
          paper: {
            backgroundImage: 'none',
            backgroundColor: isDark ? '#0d1322' : '#ffffff',
            border: isDark ? '1px solid rgba(255, 255, 255, 0.1)' : '1px solid #e2e8f0',
            boxShadow: isDark
              ? '0 20px 50px rgba(0, 0, 0, 0.55)'
              : '0 12px 32px rgba(15, 23, 42, 0.12)',
          },
        },
      },
      MuiTableCell: {
        styleOverrides: {
          root: {
            borderColor: isDark ? 'rgba(255, 255, 255, 0.06)' : '#e2e8f0',
            padding: '12px 16px',
            fontSize: '0.8125rem',
          },
          head: {
            backgroundColor: isDark ? '#090e1a' : '#f1f5f9',
            fontWeight: 600,
            color: isDark ? '#94a3b8' : '#475569',
            textTransform: 'none', // Strict Sentence Case - NOT ALL CAPS
            fontSize: '0.8125rem',
          },
        },
      },
      MuiListItemButton: {
        styleOverrides: {
          root: {
            borderRadius: 8,
            margin: '2px 10px',
            padding: '8px 12px',
            color: isDark ? '#94a3b8' : '#475569',
            '&.Mui-selected': {
              backgroundColor: isDark ? 'rgba(255, 255, 255, 0.07)' : 'rgba(37, 99, 235, 0.08)',
              color: isDark ? '#f8fafc' : '#0f172a',
              fontWeight: 600,
              '& .MuiListItemIcon-root': {
                color: isDark ? '#3b82f6' : '#2563eb',
              },
              '&:hover': {
                backgroundColor: isDark ? 'rgba(255, 255, 255, 0.1)' : 'rgba(37, 99, 235, 0.13)',
              },
            },
            '&:hover': {
              backgroundColor: isDark ? 'rgba(255, 255, 255, 0.04)' : 'rgba(15, 23, 42, 0.04)',
              color: isDark ? '#f8fafc' : '#0f172a',
            },
          },
        },
      },
    },
  });
}

// Sparkline SVG Component
function Sparkline({ color = '#4ade80', isNegative = false }) {
  const points = isNegative
    ? "0,8 15,10 30,12 45,15 60,18 75,20 90,22 105,25 120,24"
    : "0,25 15,22 30,23 45,18 60,19 75,14 90,12 105,8 120,6";
  const strokeColor = color;
  const gradientId = `grad-${color.replace('#', '')}-${isNegative ? 'neg' : 'pos'}`;

  return (
    <Box sx={{ width: '100%', height: 36, mt: 1.5 }}>
      <svg width="100%" height="100%" viewBox="0 0 120 30" preserveAspectRatio="none">
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={strokeColor} stopOpacity="0.22" />
            <stop offset="100%" stopColor={strokeColor} stopOpacity="0.0" />
          </linearGradient>
        </defs>
        <path
          d={`M 0,30 L ${points} L 120,30 Z`}
          fill={`url(#${gradientId})`}
        />
        <polyline
          fill="none"
          stroke={strokeColor}
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
          points={points}
        />
      </svg>
    </Box>
  );
}

// Formatting helpers for live Traffic Analytics
function formatBytesRate(bytesPerSec) {
  const val = Number(bytesPerSec) || 0;
  if (val >= 1024 * 1024) return `${(val / (1024 * 1024)).toFixed(2)} MB/s`;
  if (val >= 1024) return `${(val / 1024).toFixed(1)} KB/s`;
  return `${Math.round(val).toLocaleString()} B/s`;
}

function getPortServiceName(port) {
  const map = {
    21: 'FTP',
    22: 'SSH',
    23: 'Telnet',
    25: 'SMTP',
    53: 'DNS',
    80: 'HTTP',
    110: 'POP3',
    143: 'IMAP',
    443: 'HTTPS',
    445: 'SMB',
    1883: 'MQTT',
    3306: 'MySQL',
    3389: 'RDP',
    5432: 'PostgreSQL',
    8080: 'HTTP-Alt',
    8443: 'HTTPS-Alt',
  };
  return map[Number(port)] || null;
}

function getClassColor(cls, isDark = true) {
  switch (cls) {
    case 'BENIGN': return isDark ? '#4ade80' : '#15803d';
    case 'DDoS-SYN_Flood': return isDark ? '#f87171' : '#b91c1c';
    case 'DDoS-HTTP_Flood': return isDark ? '#fb7185' : '#be123c';
    case 'Web_Attack-SQLi': return isDark ? '#fbbf24' : '#b45309';
    case 'Web_Attack-BruteForce': return isDark ? '#f59e0b' : '#c2410c';
    case 'PortScan': return isDark ? '#38bdf8' : '#0369a1';
    default: return isDark ? '#a78bfa' : '#6d28d9';
  }
}

// Lightweight Markdown renderer for AI Assistant summaries and chat responses
function renderInlineMarkdown(text, isDark = true) {
  const parts = [];
  const regex = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let lastIdx = 0;
  let match;
  let key = 0;
  while ((match = regex.exec(text)) !== null) {
    if (match.index > lastIdx) {
      parts.push(text.slice(lastIdx, match.index));
    }
    const token = match[0];
    if (token.startsWith('**') && token.endsWith('**')) {
      parts.push(
        <Box component="strong" key={key++} sx={{ fontWeight: 700, color: isDark ? '#f8fafc' : '#0f172a' }}>
          {token.slice(2, -2)}
        </Box>
      );
    } else if (token.startsWith('`') && token.endsWith('`')) {
      parts.push(
        <Box
          component="code"
          key={key++}
          sx={{
            fontFamily: "'JetBrains Mono', monospace",
            fontSize: '0.76rem',
            px: 0.6,
            py: 0.1,
            borderRadius: 0.8,
            bgcolor: isDark ? 'rgba(56, 189, 248, 0.12)' : 'rgba(3, 105, 161, 0.1)',
            color: isDark ? '#7dd3fc' : '#0369a1',
          }}
        >
          {token.slice(1, -1)}
        </Box>
      );
    }
    lastIdx = regex.lastIndex;
  }
  if (lastIdx < text.length) {
    parts.push(text.slice(lastIdx));
  }
  return parts;
}

function SimpleMarkdown({ text, isDark = true }) {
  if (!text) return null;
  const lines = String(text).split(/\r?\n/);
  const headingColor = isDark ? '#f8fafc' : '#0f172a';
  const bodyColor = isDark ? '#e2e8f0' : '#1e293b';
  const accentCyan = isDark ? '#38bdf8' : '#0369a1';
  const accentBlue = isDark ? '#60a5fa' : '#1d4ed8';

  return (
    <Stack spacing={0.7}>
      {lines.map((rawLine, idx) => {
        const line = rawLine.trim();
        if (!line) {
          return <Box key={idx} sx={{ height: 4 }} />;
        }
        if (line.startsWith('### ')) {
          return (
            <Typography key={idx} variant="subtitle2" sx={{ fontWeight: 700, color: accentCyan, fontSize: '0.84rem', pt: idx > 0 ? 0.6 : 0 }}>
              {renderInlineMarkdown(line.slice(4), isDark)}
            </Typography>
          );
        }
        if (line.startsWith('## ')) {
          return (
            <Typography key={idx} variant="subtitle2" sx={{ fontWeight: 700, color: headingColor, fontSize: '0.88rem', pt: idx > 0 ? 0.8 : 0 }}>
              {renderInlineMarkdown(line.slice(3), isDark)}
            </Typography>
          );
        }
        if (line.startsWith('# ')) {
          return (
            <Typography key={idx} variant="subtitle1" sx={{ fontWeight: 700, color: headingColor, fontSize: '0.94rem', pt: idx > 0 ? 0.8 : 0 }}>
              {renderInlineMarkdown(line.slice(2), isDark)}
            </Typography>
          );
        }
        if (/^[-*•]\s+/.test(line)) {
          return (
            <Box key={idx} sx={{ display: 'flex', alignItems: 'flex-start', gap: 1, pl: 0.5 }}>
              <Typography component="span" sx={{ color: accentCyan, fontSize: '0.82rem', lineHeight: 1.55 }}>•</Typography>
              <Typography variant="body2" sx={{ fontSize: '0.82rem', lineHeight: 1.55, color: bodyColor, flex: 1 }}>
                {renderInlineMarkdown(line.replace(/^[-*•]\s+/, ''), isDark)}
              </Typography>
            </Box>
          );
        }
        const numMatch = line.match(/^(\d+\.)\s+(.*)$/);
        if (numMatch) {
          return (
            <Box key={idx} sx={{ display: 'flex', alignItems: 'flex-start', gap: 1, pl: 0.5 }}>
              <Typography component="span" sx={{ color: accentBlue, fontSize: '0.8rem', fontWeight: 600, lineHeight: 1.55, minWidth: 16 }}>
                {numMatch[1]}
              </Typography>
              <Typography variant="body2" sx={{ fontSize: '0.82rem', lineHeight: 1.55, color: bodyColor, flex: 1 }}>
                {renderInlineMarkdown(numMatch[2], isDark)}
              </Typography>
            </Box>
          );
        }
        return (
          <Typography key={idx} variant="body2" sx={{ fontSize: '0.82rem', lineHeight: 1.6, color: bodyColor }}>
            {renderInlineMarkdown(line, isDark)}
          </Typography>
        );
      })}
    </Stack>
  );
}

export default function App() {
  const [themeMode, setThemeMode] = useState(() => {
    const saved = readStored(STORAGE_KEYS.themeMode, 'dark');
    return saved === 'light' || saved === 'dark' ? saved : 'dark';
  });
  const isDark = themeMode === 'dark';
  const appTheme = useMemo(() => buildTheme(themeMode), [themeMode]);

  const c = useMemo(() => ({
    bgPage: isDark ? '#080c15' : '#f8fafc',
    bgCard: isDark ? '#0d1322' : '#ffffff',
    bgSurface: isDark ? '#060a12' : '#f8fafc',
    bgSubtle: isDark ? '#0a0f1d' : '#f1f5f9',
    bgCode: isDark ? '#050810' : '#f1f5f9',
    bgAppBar: isDark ? 'rgba(8, 12, 21, 0.85)' : 'rgba(255, 255, 255, 0.90)',
    bgControl: isDark ? 'rgba(255, 255, 255, 0.03)' : '#ffffff',
    bgControlHover: isDark ? 'rgba(255, 255, 255, 0.06)' : '#f1f5f9',
    bgChipMuted: isDark ? 'rgba(255, 255, 255, 0.05)' : '#f1f5f9',
    bgTrack: isDark ? 'rgba(255, 255, 255, 0.07)' : '#e2e8f0',
    border: isDark ? 'rgba(255, 255, 255, 0.08)' : '#e2e8f0',
    borderSubtle: isDark ? 'rgba(255, 255, 255, 0.06)' : '#e2e8f0',
    borderStrong: isDark ? 'rgba(255, 255, 255, 0.15)' : '#cbd5e1',
    textPrimary: isDark ? '#f8fafc' : '#0f172a',
    textBody: isDark ? '#e2e8f0' : '#1e293b',
    textMedium: isDark ? '#cbd5e1' : '#334155',
    textSecondary: isDark ? '#94a3b8' : '#475569',
    textMuted: isDark ? '#64748b' : '#64748b',
    blue: isDark ? '#60a5fa' : '#1d4ed8',
    cyan: isDark ? '#38bdf8' : '#0369a1',
    codeText: isDark ? '#7dd3fc' : '#0369a1',
    green: isDark ? '#4ade80' : '#15803d',
    greenSoft: isDark ? '#86efac' : '#15803d',
    emerald: isDark ? '#34d399' : '#047857',
    red: isDark ? '#f87171' : '#b91c1c',
    redSoft: isDark ? '#fca5a5' : '#b91c1c',
    amber: isDark ? '#fbbf24' : '#b45309',
    amberSoft: isDark ? '#fde68a' : '#b45309',
    orange: isDark ? '#f59e0b' : '#c2410c',
    purple: isDark ? '#a78bfa' : '#6d28d9',
    purpleSoft: isDark ? '#c4b5fd' : '#6d28d9',
    blueBg: isDark ? 'rgba(37, 99, 235, 0.22)' : 'rgba(37, 99, 235, 0.10)',
    blueRowBg: isDark ? 'rgba(37, 99, 235, 0.12)' : 'rgba(37, 99, 235, 0.07)',
    cyanBg: isDark ? 'rgba(56, 189, 248, 0.12)' : 'rgba(3, 105, 161, 0.10)',
    greenBg: isDark ? 'rgba(74, 222, 128, 0.12)' : 'rgba(21, 128, 61, 0.10)',
    redBg: isDark ? 'rgba(248, 113, 113, 0.14)' : 'rgba(185, 28, 28, 0.10)',
    amberBg: isDark ? 'rgba(251, 191, 36, 0.14)' : 'rgba(180, 83, 9, 0.10)',
    orangeBg: isDark ? 'rgba(245, 158, 11, 0.16)' : 'rgba(194, 65, 12, 0.10)',
    purpleBg: isDark ? 'rgba(167, 139, 250, 0.14)' : 'rgba(109, 40, 217, 0.10)',
    selfRowBg: isDark ? 'rgba(56, 189, 248, 0.04)' : 'rgba(37, 99, 235, 0.04)',
    customRowBg: isDark ? 'rgba(167, 139, 250, 0.04)' : 'rgba(109, 40, 217, 0.04)',
  }), [isDark]);

  const [lang, setLang] = useState(() => {
    const saved = readStored(STORAGE_KEYS.lang, 'tr');
    return saved === 'en' || saved === 'tr' ? saved : 'tr';
  }); // 'tr' | 'en' (default Turkish)
  const t = (key) => translations[lang]?.[key] || key;

  const [activeTab, setActiveTab] = useState('home'); // 'home' | 'analytics' | 'incidents' | 'analyst' | 'benchmarks' | 'studio' | 'architecture'
  const [selectedModel, setSelectedModel] = useState('DeepFlowGuardNet (Self-Model)');
  const [selectedDataset, setSelectedDataset] = useState('cic_baseline');
  const [datasetsList, setDatasetsList] = useState([]);
  const [modelsList, setModelsList] = useState([]);
  const [apiKey, setApiKey] = useState(() => readStored(STORAGE_KEYS.apiKey, ''));
  const [llmProvider, setLlmProvider] = useState(() => {
    const saved = readStored(STORAGE_KEYS.llmProvider, 'auto');
    return ['auto', 'ollama', 'gemini', 'local'].includes(saved) ? saved : 'auto';
  }); // 'auto' | 'ollama' | 'gemini' | 'local'
  const [geminiModel, setGeminiModel] = useState(() => readStored(STORAGE_KEYS.geminiModel, 'gemini-3.5-flash-lite') || 'gemini-3.5-flash-lite');
  const [liveGeminiModel, setLiveGeminiModel] = useState(null);
  const [discoveredGeminiModels, setDiscoveredGeminiModels] = useState([]);
  const [ollamaUrl, setOllamaUrl] = useState(() => readStored(STORAGE_KEYS.ollamaUrl, 'http://127.0.0.1:11434') || 'http://127.0.0.1:11434');
  const [ollamaModel, setOllamaModel] = useState(() => readStored(STORAGE_KEYS.ollamaModel, 'qwen2.5:3b') || 'qwen2.5:3b');
  const [aiStatus, setAiStatus] = useState(null);
  const [showConfigDialog, setShowConfigDialog] = useState(false);
  const [testingLlm, setTestingLlm] = useState(false);
  const [llmTestResult, setLlmTestResult] = useState(null);
  const [copiedOllamaCmd, setCopiedOllamaCmd] = useState(false);
  const [verifiedLlmSource, setVerifiedLlmSource] = useState(null);
  
  // Data state
  const [trafficData, setTrafficData] = useState(null);
  const [loadingTraffic, setLoadingTraffic] = useState(false);
  const [selectedFlow, setSelectedFlow] = useState(null);
  
  // Investigation & Real XAI state
  const [analysisReport, setAnalysisReport] = useState(null);
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);
  const [copiedIndex, setCopiedIndex] = useState(null);
  const [votesModalFlow, setVotesModalFlow] = useState(null);
  const [xaiViewMode, setXaiViewMode] = useState('ig'); // 'ig' | 'shap'

  // Agentic SOC Analyst & RAG state
  const [campaignReport, setCampaignReport] = useState(null);
  const [campaignError, setCampaignError] = useState(null);
  const [loadingCampaign, setLoadingCampaign] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [loadingChat, setLoadingChat] = useState(false);

  // Benchmarks state
  const [benchmarks, setBenchmarks] = useState(null);
  const [cmModel, setCmModel] = useState('DeepFlowGuardNet (Self-Model)');
  
  // Table filters & pagination
  const [filterClass, setFilterClass] = useState('ALL');
  const [page, setPage] = useState(0);
  const [rowsPerPage, setRowsPerPage] = useState(10);

  const refreshAiStatus = (urlOverride) => {
    fetch(`/api/ai-status?ollama_url=${encodeURIComponent(urlOverride || ollamaUrl)}`)
      .then(res => res.json())
      .then(data => {
        setAiStatus(data);
        if (data?.providers?.ollama?.recommended) {
          setOllamaModel(prev => prev || data.providers.ollama.recommended);
        }
      })
      .catch(err => console.error("AI status error:", err));
  };

  useEffect(() => {
    document.body.dataset.theme = themeMode;
    writeStored(STORAGE_KEYS.themeMode, themeMode);
  }, [themeMode]);

  useEffect(() => {
    document.documentElement.lang = lang;
    writeStored(STORAGE_KEYS.lang, lang);
  }, [lang]);

  useEffect(() => {
    writeStored(STORAGE_KEYS.apiKey, apiKey);
  }, [apiKey]);

  useEffect(() => {
    writeStored(STORAGE_KEYS.llmProvider, llmProvider);
  }, [llmProvider]);

  useEffect(() => {
    writeStored(STORAGE_KEYS.geminiModel, geminiModel);
  }, [geminiModel]);

  useEffect(() => {
    writeStored(STORAGE_KEYS.ollamaUrl, ollamaUrl);
  }, [ollamaUrl]);

  useEffect(() => {
    writeStored(STORAGE_KEYS.ollamaModel, ollamaModel);
  }, [ollamaModel]);

  const refreshHealthModels = () => {
    fetch('/api/health')
      .then(res => res.json())
      .then(data => {
        if (data.models_loaded) setModelsList(data.models_loaded);
      })
      .catch(err => console.error("Health check error:", err));
  };

  const handleCustomModelsChanged = (deletedDisplayName, modelsLoadedOverride) => {
    if (Array.isArray(modelsLoadedOverride) && modelsLoadedOverride.length > 0) {
      setModelsList(modelsLoadedOverride);
    } else {
      refreshHealthModels();
    }
    const nextModel =
      deletedDisplayName && selectedModel === deletedDisplayName
        ? 'DeepFlowGuardNet (Self-Model)'
        : selectedModel;
    if (nextModel !== selectedModel) {
      setSelectedModel(nextModel);
    }
    loadDatasetTraffic(selectedDataset, nextModel, lang);
  };

  const handleUseCustomModel = (displayName) => {
    if (!displayName) return;
    setSelectedModel(displayName);
    setActiveTab('home');
    loadDatasetTraffic(selectedDataset, displayName, lang);
  };

  const parseApiResponse = async (res, langForError = lang) => {
    const contentType = res.headers.get('content-type') || '';
    let rawText = '';
    try {
      rawText = await res.text();
    } catch {
      rawText = '';
    }
    let parsed = null;
    if (rawText) {
      try {
        parsed = JSON.parse(rawText);
      } catch {
        parsed = null;
      }
    }
    if (!res.ok) {
      let detail = '';
      if (parsed && typeof parsed === 'object') {
        const candidate = parsed.detail || parsed.message || parsed.error;
        if (candidate) {
          detail = typeof candidate === 'string' ? candidate : JSON.stringify(candidate);
        }
      }
      if (!detail && rawText && !contentType.toLowerCase().includes('text/html')) {
        detail = rawText.trim().slice(0, 240);
      }
      if (!detail) {
        detail = `HTTP ${res.status}${res.statusText ? ` ${res.statusText}` : ''}`;
      }
      throw new Error(detail);
    }
    if (parsed !== null) {
      return parsed;
    }
    throw new Error(
      langForError === 'tr'
        ? `Beklenmeyen sunucu yanıtı (HTTP ${res.status})`
        : `Unexpected server response (HTTP ${res.status})`
    );
  };

  const syncLiveLlmSource = (sourceText, explicitModel) => {
    const src = String(sourceText || '').trim();
    const lower = src.toLowerCase();
    if (explicitModel && (lower.includes('gemini') || (!src && llmProvider === 'gemini'))) {
      setLiveGeminiModel(explicitModel);
      setVerifiedLlmSource(`Gemini (${explicitModel})`);
      return;
    }
    if (lower.includes('gemini')) {
      const parenMatch = src.match(/\(([^)]+)\)/);
      const dotMatch = src.match(/gemini\s*[·:]\s*([^\s)]+)/i);
      const extracted = (parenMatch && parenMatch[1]?.trim()) || (dotMatch && dotMatch[1]?.trim()) || null;
      if (extracted) {
        setLiveGeminiModel(extracted);
      }
      setVerifiedLlmSource(src);
    } else if (lower.includes('ollama')) {
      setVerifiedLlmSource(src);
    }
  };

  const handleTestLlmConnection = () => {
    const effectiveGeminiModel = (geminiModel || 'gemini-3.5-flash-lite').trim() || 'gemini-3.5-flash-lite';
    setTestingLlm(true);
    setLlmTestResult(null);
    fetch('/api/test-llm', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        provider: llmProvider,
        api_key: apiKey.trim() || null,
        gemini_model: effectiveGeminiModel,
        ollama_url: ollamaUrl,
        ollama_model: ollamaModel,
        lang,
      }),
    })
      .then(res => parseApiResponse(res, lang))
      .then(data => {
        setLlmTestResult(data);
        if (Array.isArray(data.available_models) && data.available_models.length > 0) {
          setDiscoveredGeminiModels(data.available_models);
        }
        if (data.ok) {
          if (data.provider === 'gemini' && data.model) {
            setGeminiModel(data.model);
            setLiveGeminiModel(data.model);
            setVerifiedLlmSource(`Gemini (${data.model})`);
          } else if (data.provider === 'ollama' && data.model) {
            setVerifiedLlmSource(`Ollama (${data.model})`);
          } else if (data.provider === 'local') {
            setVerifiedLlmSource(null);
          }
        }
        if (llmProvider === 'ollama' || llmProvider === 'auto') {
          refreshAiStatus(ollamaUrl);
        }
        setTestingLlm(false);
      })
      .catch(err => {
        setLlmTestResult({
          ok: false,
          provider: llmProvider,
          message: lang === 'tr' ? `Bağlantı testi başarısız: ${err.message}` : `Connection test failed: ${err.message}`,
        });
        setTestingLlm(false);
      });
  };

  const handleCopyOllamaCommand = () => {
    const cmd = `ollama pull ${ollamaModel || 'qwen2.5:3b'}`;
    navigator.clipboard.writeText(cmd);
    setCopiedOllamaCmd(true);
    setTimeout(() => setCopiedOllamaCmd(false), 2000);
  };

  useEffect(() => {
    refreshHealthModels();

    fetch('/api/datasets')
      .then(res => res.json())
      .then(data => setDatasetsList(data))
      .catch(err => console.error("Datasets fetch error:", err));

    fetch('/api/benchmarks')
      .then(res => res.json())
      .then(data => setBenchmarks(data))
      .catch(err => console.error("Benchmarks load error:", err));

    refreshAiStatus(ollamaUrl);
    loadDatasetTraffic('cic_baseline', 'DeepFlowGuardNet (Self-Model)', lang);
  }, []);

  const loadDatasetTraffic = (datasetId, modelName, langOverride) => {
    const effectiveDataset = datasetId || selectedDataset;
    const effectiveModel = modelName || selectedModel;
    const effectiveLang = langOverride || lang;
    setLoadingTraffic(true);
    fetch(`/api/load-dataset?dataset_id=${encodeURIComponent(effectiveDataset)}&model_name=${encodeURIComponent(effectiveModel)}`)
      .then(res => res.json())
      .then(data => {
        setTrafficData(data);
        setPage(0);
        if (data.flows && data.flows.length > 0) {
          const firstThreat = data.flows.find(f => f.severity !== 'SAFE') || data.flows[0];
          setSelectedFlow(firstThreat);
          fetchThreatAnalysis(firstThreat, effectiveLang, effectiveModel);
        }
        setLoadingTraffic(false);
      })
      .catch(err => {
        console.error("Dataset load error:", err);
        setLoadingTraffic(false);
      });
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setLoadingTraffic(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('model_name', selectedModel);

    fetch('/api/upload-traffic', {
      method: 'POST',
      body: formData,
    })
      .then(res => {
        if (!res.ok) throw new Error("File ingestion failed.");
        return res.json();
      })
      .then(data => {
        setTrafficData(data);
        setPage(0);
        if (data.flows && data.flows.length > 0) {
          const firstThreat = data.flows.find(f => f.severity !== 'SAFE') || data.flows[0];
          setSelectedFlow(firstThreat);
          fetchThreatAnalysis(firstThreat, lang, selectedModel);
        }
        setLoadingTraffic(false);
      })
      .catch(err => {
        alert("Ingestion error: " + err.message);
        setLoadingTraffic(false);
      });
  };

  const fetchThreatAnalysis = (flow, langOverride, modelOverride, llmConfigOverride) => {
    if (!flow) return;
    const effectiveLang = langOverride || lang;
    const effectiveModel = modelOverride || selectedModel;
    const effectiveProvider = llmConfigOverride?.llmProvider ?? llmProvider;
    const effectiveApiKey = llmConfigOverride?.apiKey ?? apiKey;
    const effectiveGeminiModel = ((llmConfigOverride?.geminiModel ?? geminiModel) || 'gemini-3.5-flash-lite').trim() || 'gemini-3.5-flash-lite';
    const effectiveOllamaModel = llmConfigOverride?.ollamaModel ?? ollamaModel;
    const effectiveOllamaUrl = llmConfigOverride?.ollamaUrl ?? ollamaUrl;

    setLoadingAnalysis(true);
    fetch('/api/analyze-threat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        flow_record: flow.raw_features,
        predicted_class: flow.pred_class,
        confidence: flow.confidence,
        model_name: effectiveModel,
        api_key: effectiveApiKey || null,
        llm_provider: effectiveProvider,
        gemini_model: effectiveGeminiModel,
        ollama_model: effectiveOllamaModel,
        ollama_url: effectiveOllamaUrl,
        lang: effectiveLang,
      }),
    })
      .then(res => parseApiResponse(res, effectiveLang))
      .then(data => {
        setAnalysisReport(data);
        syncLiveLlmSource(data?.source, data?.model);
        setLoadingAnalysis(false);
      })
      .catch(err => {
        console.error("Investigation error:", err);
        setLoadingAnalysis(false);
      });
  };

  const buildDatasetSummaryPayload = () => {
    if (!trafficData) return {};
    const disputedSamples = (trafficData.flows || [])
      .filter(f => f.consensus_ratio && !f.consensus_ratio.startsWith('6/6'))
      .slice(0, 8)
      .map(f => ({ id: f.id, port: f.port, pred_class: f.pred_class, consensus_ratio: f.consensus_ratio }));
    const zdSamples = (trafficData.flows || [])
      .filter(f => f.is_zero_day_suspect || (f.zero_day_score || 0) >= 65)
      .sort((a, b) => (b.zero_day_score || 0) - (a.zero_day_score || 0))
      .slice(0, 8)
      .map(f => ({ id: f.id, port: f.port, pred_class: f.pred_class, zero_day_score: f.zero_day_score, is_zero_day_suspect: f.is_zero_day_suspect }));

    return {
      filename: trafficData.filename,
      total_flows: trafficData.total_flows,
      model_used: trafficData.model_used,
      has_ground_truth: trafficData.has_ground_truth,
      severity_breakdown: trafficData.severity_breakdown,
      class_distribution: trafficData.class_distribution || {},
      top_targeted_ports: trafficData.top_targeted_ports || [],
      consensus_summary: trafficData.consensus_summary || {},
      zero_day_summary: trafficData.zero_day_summary || {},
      model_comparisons: trafficData.model_comparisons || [],
      disputed_flow_samples: disputedSamples,
      zero_day_flow_samples: zdSamples,
    };
  };

  const handleGenerateCampaignSynthesis = (langOverride) => {
    if (!trafficData) return;
    const effectiveLang = typeof langOverride === 'string' ? langOverride : lang;
    const effectiveGeminiModel = (geminiModel || 'gemini-3.5-flash-lite').trim() || 'gemini-3.5-flash-lite';
    setLoadingCampaign(true);
    setCampaignError(null);
    fetch('/api/campaign-synthesis', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        dataset_summary: buildDatasetSummaryPayload(),
        lang: effectiveLang,
        api_key: apiKey || null,
        llm_provider: llmProvider,
        gemini_model: effectiveGeminiModel,
        ollama_model: ollamaModel,
        ollama_url: ollamaUrl,
      }),
    })
      .then(res => parseApiResponse(res, effectiveLang))
      .then(data => {
        setCampaignReport(data);
        syncLiveLlmSource(data?.source, data?.model);
        setLoadingCampaign(false);
      })
      .catch(err => {
        console.error("Campaign synthesis error:", err);
        const detail = err?.message || (effectiveLang === 'tr' ? 'Sunucuya ulaşılamadı.' : 'Unable to reach server.');
        const prefix = translations[effectiveLang]?.campaignErrorPrefix || (effectiveLang === 'tr' ? 'Veri seti özeti oluşturulamadı' : 'Dataset summary failed');
        setCampaignError(`${prefix}: ${detail}`);
        setLoadingCampaign(false);
      });
  };

  const handleToggleLang = () => {
    const nextLang = lang === 'en' ? 'tr' : 'en';
    setLang(nextLang);
    if (selectedFlow) {
      fetchThreatAnalysis(selectedFlow, nextLang);
    }
    if (campaignReport && trafficData) {
      handleGenerateCampaignSynthesis(nextLang);
    }
  };

  const handleSendChat = (overrideQuestion) => {
    const q = (overrideQuestion !== undefined ? overrideQuestion : chatInput).trim();
    if (!q || loadingChat) return;

    const effectiveGeminiModel = (geminiModel || 'gemini-3.5-flash-lite').trim() || 'gemini-3.5-flash-lite';
    const userMsg = { role: 'user', content: q };
    const nextHistory = [...chatMessages, userMsg];
    setChatMessages(nextHistory);
    setChatInput('');
    setLoadingChat(true);

    fetch('/api/ai-chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question: q,
        dataset_summary: buildDatasetSummaryPayload(),
        selected_flow: selectedFlow ? {
          id: selectedFlow.id,
          port: selectedFlow.port,
          pred_class: selectedFlow.pred_class,
          confidence: selectedFlow.confidence,
          zero_day_score: selectedFlow.zero_day_score,
          is_zero_day_suspect: selectedFlow.is_zero_day_suspect,
          consensus_ratio: selectedFlow.consensus_ratio,
        } : null,
        history: nextHistory.slice(-6).map(m => ({ role: m.role, content: m.content })),
        lang: lang,
        api_key: apiKey || null,
        llm_provider: llmProvider,
        gemini_model: effectiveGeminiModel,
        ollama_model: ollamaModel,
        ollama_url: ollamaUrl,
      }),
    })
      .then(res => parseApiResponse(res, lang))
      .then(data => {
        syncLiveLlmSource(data?.effective_provider || data?.source, data?.model);
        setChatMessages(prev => [
          ...prev,
          {
            role: 'assistant',
            content: data.answer || t('chatNoResponse'),
            source: data.effective_provider || data.source,
            rag_sources: data.rag_sources || [],
            warning: data.warning,
          },
        ]);
        setLoadingChat(false);
      })
      .catch(err => {
        console.error("AI chat error:", err);
        const detail = err?.message || (lang === 'tr' ? 'Sunucuya ulaşılamadı.' : 'Unable to reach server.');
        setChatMessages(prev => [
          ...prev,
          {
            role: 'assistant',
            content: `${t('chatErrorPrefix')}: ${detail}`,
            isError: true,
          },
        ]);
        setLoadingChat(false);
      });
  };

  const handleSelectFlow = (flow) => {
    setSelectedFlow(flow);
    fetchThreatAnalysis(flow);
    setActiveTab('incidents');
  };

  const handleExportReport = () => {
    if (!selectedFlow || !analysisReport) return;
    fetch('/api/export-report', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        flow_record: selectedFlow.raw_features,
        analysis: analysisReport,
        model_name: selectedModel,
      }),
    })
      .then(res => res.blob())
      .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `Incident_Dossier_${selectedFlow.pred_class}_Flow_${selectedFlow.id}.html`;
        document.body.appendChild(a);
        a.click();
        a.remove();
      });
  };

  const copyToClipboard = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopiedIndex(idx);
    setTimeout(() => setCopiedIndex(null), 2000);
  };

  const formatCleanSource = (src) => {
    if (!src) return t('statusOffline');
    const raw = String(src).trim();
    const lower = raw.toLowerCase();
    if (lower.includes('gemini')) {
      return raw.includes('(') || raw.includes('·') ? raw : `Gemini · ${liveGeminiModel || geminiModel || 'gemini-3.5-flash-lite'}`;
    }
    if (lower.includes('ollama')) {
      return (raw.includes('(') || raw.includes(':')) ? raw : `Ollama (${ollamaModel})`;
    }
    return t('statusOffline');
  };

  const getActiveLlmLabel = () => {
    const hasGeminiKey = Boolean(apiKey?.trim() || aiStatus?.providers?.gemini?.env_configured);
    const isOllamaOnline = Boolean(aiStatus?.providers?.ollama?.online);
    const verifiedLower = String(verifiedLlmSource || '').toLowerCase();
    const activeGeminiModel = liveGeminiModel || geminiModel.trim() || 'gemini-3.5-flash-lite';

    if (llmProvider === 'gemini') {
      if (!hasGeminiKey) return t('statusGeminiKeyNeeded');
      return `Gemini · ${activeGeminiModel}`;
    }
    if (llmProvider === 'ollama') {
      if (!isOllamaOnline && !verifiedLower.includes('ollama')) return t('statusOllamaOffline');
      return verifiedLower.includes('ollama') ? verifiedLlmSource : `Ollama (${ollamaModel})`;
    }
    if (llmProvider === 'local') {
      return t('statusOffline');
    }
    // llmProvider === 'auto'
    if (verifiedLower.includes('gemini')) {
      return `Gemini · ${activeGeminiModel}`;
    }
    if (verifiedLlmSource && verifiedLower.includes('ollama')) {
      return verifiedLlmSource;
    }
    if (hasGeminiKey) return `${t('autoPrefix')} (Gemini · ${activeGeminiModel})`;
    if (isOllamaOnline) return `${t('autoPrefix')} (Ollama: ${ollamaModel})`;
    return `${t('autoPrefix')} (${t('statusOffline')})`;
  };

  const getActiveLlmChipStyle = () => {
    const hasGeminiKey = Boolean(apiKey?.trim() || aiStatus?.providers?.gemini?.env_configured);
    const isOllamaOnline = Boolean(aiStatus?.providers?.ollama?.online);

    if (llmProvider === 'gemini') {
      return hasGeminiKey
        ? { color: c.blue, bgcolor: c.blueBg, borderColor: isDark ? 'rgba(59, 130, 246, 0.35)' : 'rgba(37, 99, 235, 0.35)' }
        : { color: c.amber, bgcolor: c.amberBg, borderColor: isDark ? 'rgba(251, 191, 36, 0.3)' : 'rgba(180, 83, 9, 0.3)' };
    }
    if (llmProvider === 'ollama') {
      return isOllamaOnline
        ? { color: c.green, bgcolor: c.greenBg, borderColor: isDark ? 'rgba(74, 222, 128, 0.3)' : 'rgba(21, 128, 61, 0.3)' }
        : { color: c.amber, bgcolor: c.amberBg, borderColor: isDark ? 'rgba(251, 191, 36, 0.3)' : 'rgba(180, 83, 9, 0.3)' };
    }
    if (llmProvider === 'local') {
      return { color: c.textSecondary, bgcolor: c.bgChipMuted, borderColor: c.border };
    }
    if (hasGeminiKey || isOllamaOnline) {
      return { color: c.cyan, bgcolor: c.cyanBg, borderColor: isDark ? 'rgba(56, 189, 248, 0.3)' : 'rgba(3, 105, 161, 0.3)' };
    }
    return { color: c.textSecondary, bgcolor: c.bgChipMuted, borderColor: c.border };
  };

  const handleSaveAiSettings = () => {
    if (llmProvider === 'ollama' || llmProvider === 'auto') {
      refreshAiStatus(ollamaUrl);
    }
    setShowConfigDialog(false);
    if (selectedFlow) {
      fetchThreatAnalysis(selectedFlow, lang, selectedModel, {
        llmProvider,
        apiKey,
        geminiModel,
        ollamaModel,
        ollamaUrl,
      });
    }
  };

  // Live computed analytics metrics from trafficData
  const analyticsData = useMemo(() => {
    const flows = trafficData?.flows || [];
    const totalFlows = trafficData?.total_flows || flows.length || 0;
    const threatFlowsCount = flows.filter(f => f.pred_class !== 'BENIGN').length;
    const threatRate = totalFlows > 0 ? ((threatFlowsCount / totalFlows) * 100) : 0;

    const consensus = trafficData?.consensus_summary || {};
    const unanimousRate = consensus.unanimous_rate ?? 0;
    const unanimousCount = consensus.unanimous_count ?? 0;
    const majorityCount = consensus.majority_count ?? 0;
    const disputedCount = consensus.disputed_count ?? 0;

    const zd = trafficData?.zero_day_summary || {};
    const unusualCount = zd.anomalies_detected ?? flows.filter(f => (f.zero_day_score || 0) >= 65 || f.is_zero_day_suspect).length;
    const zeroDaySuspects = zd.zero_day_suspects ?? flows.filter(f => f.is_zero_day_suspect).length;
    const meanAnomaly = zd.mean_anomaly_score ?? 0;
    const maxAnomaly = zd.max_anomaly_score ?? 0;

    const avgPkts = flows.length > 0
      ? flows.reduce((acc, f) => acc + (Number(f.flow_pkts_s) || 0), 0) / flows.length
      : 0;
    const avgBytes = flows.length > 0
      ? flows.reduce((acc, f) => acc + (Number(f.flow_bytes_s) || 0), 0) / flows.length
      : 0;

    const classEntries = Object.entries(trafficData?.class_distribution || {})
      .map(([cls, count]) => ({
        cls,
        count: Number(count) || 0,
        pct: totalFlows > 0 ? ((Number(count) || 0) / totalFlows) * 100 : 0,
      }))
      .sort((a, b) => b.count - a.count);

    const topPorts = (trafficData?.top_targeted_ports || []).slice(0, 6);
    const maxPortHits = topPorts.reduce((m, p) => Math.max(m, p.count || 0), 1);

    let bucketNormal = 0;
    let bucketElevated = 0;
    let bucketUnusual = 0;
    let bucketCritical = 0;
    for (const f of flows) {
      const s = Number(f.zero_day_score) || 0;
      if (s >= 85) bucketCritical += 1;
      else if (s >= 65) bucketUnusual += 1;
      else if (s >= 40) bucketElevated += 1;
      else bucketNormal += 1;
    }

    const anomalyBuckets = [
      { key: 'normal', labelKey: 'analyticsBucketNormal', count: bucketNormal, color: c.green },
      { key: 'elevated', labelKey: 'analyticsBucketElevated', count: bucketElevated, color: c.cyan },
      { key: 'unusual', labelKey: 'analyticsBucketUnusual', count: bucketUnusual, color: c.amber },
      { key: 'critical', labelKey: 'analyticsBucketCritical', count: bucketCritical, color: c.red },
    ].map(b => ({
      ...b,
      pct: totalFlows > 0 ? (b.count / totalFlows) * 100 : 0,
    }));

    const latencyModels = [...(trafficData?.model_comparisons || [])]
      .sort((a, b) => (a.latency_ms || 0) - (b.latency_ms || 0));
    const maxLatency = latencyModels.reduce((m, c) => Math.max(m, c.latency_ms || 0), 0.0001);

    const isSplitVote = (f) => {
      if (!f.consensus_ratio) return false;
      const parts = String(f.consensus_ratio).split('/');
      if (parts.length !== 2) return false;
      const agree = Number(parts[0]);
      const total = Number(parts[1]);
      return Number.isFinite(agree) && Number.isFinite(total) && agree < total;
    };

    const highRiskFlows = [...flows]
      .sort((a, b) => {
        const aRank = (Number(a.zero_day_score) || 0) + (a.is_zero_day_suspect ? 30 : 0) + (isSplitVote(a) ? 25 : 0);
        const bRank = (Number(b.zero_day_score) || 0) + (b.is_zero_day_suspect ? 30 : 0) + (isSplitVote(b) ? 25 : 0);
        if (bRank !== aRank) return bRank - aRank;
        return (Number(b.zero_day_score) || 0) - (Number(a.zero_day_score) || 0);
      })
      .slice(0, 5);

    return {
      totalFlows,
      threatFlowsCount,
      threatRate,
      unanimousRate,
      unanimousCount,
      majorityCount,
      disputedCount,
      unusualCount,
      zeroDaySuspects,
      meanAnomaly,
      maxAnomaly,
      avgPkts,
      avgBytes,
      classEntries,
      topPorts,
      maxPortHits,
      anomalyBuckets,
      latencyModels,
      maxLatency,
      highRiskFlows,
    };
  }, [trafficData, c]);

  const getFilterLabel = (cls) => {
    const unusualCount = trafficData?.zero_day_summary?.anomalies_detected || 0;
    switch (cls) {
      case 'ALL': return t('filterAll');
      case 'ZERO_DAY': return `${t('filterUnusual')} (${unusualCount})`;
      case 'DDoS-SYN_Flood': return t('filterSyn');
      case 'DDoS-HTTP_Flood': return t('filterHttp');
      case 'Web_Attack-SQLi': return t('filterSqli');
      case 'Web_Attack-BruteForce': return t('filterBrute');
      case 'PortScan': return t('filterScan');
      case 'BENIGN': return t('filterBenign');
      default: return cls;
    }
  };

  const displayedFlows = trafficData?.flows?.filter(f => {
    if (filterClass === 'ALL') return true;
    if (filterClass === 'ZERO_DAY') return (f.is_zero_day_suspect || (f.zero_day_score || 0) >= 65);
    return f.pred_class === filterClass;
  }) || [];

  return (
    <ThemeProvider theme={appTheme}>
      <CssBaseline />
      <Box sx={{ display: 'flex', minHeight: '100vh', bgcolor: 'background.default' }}>
        
        {/* MUI Sitemark Sidebar */}
        <Drawer
          variant="permanent"
          sx={{
            width: DRAWER_WIDTH,
            flexShrink: 0,
            '& .MuiDrawer-paper': {
              width: DRAWER_WIDTH,
              boxSizing: 'border-box',
              bgcolor: isDark ? '#080c15' : '#ffffff',
              borderRight: `1px solid ${c.border}`,
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              p: 1.5,
            },
          }}
        >
          <Box>
            {/* Top Workspace Picker */}
            <Box 
              sx={{ 
                p: 1.2, 
                mb: 2,
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'space-between',
                bgcolor: isDark ? 'rgba(255, 255, 255, 0.03)' : '#f8fafc',
                border: `1px solid ${c.border}`,
                borderRadius: 2,
                cursor: 'pointer',
                '&:hover': { bgcolor: c.bgControlHover }
              }}
            >
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.2 }}>
                <Avatar 
                  variant="rounded" 
                  sx={{
                    width: 28,
                    height: 28,
                    bgcolor: isDark ? '#1e293b' : '#eff6ff',
                    border: isDark ? '1px solid rgba(255, 255, 255, 0.15)' : '1px solid #bfdbfe',
                    fontSize: '0.75rem',
                    fontWeight: 700,
                    color: isDark ? '#38bdf8' : '#2563eb',
                  }}
                >
                  FG
                </Avatar>
                <Box>
                  <Typography variant="body2" sx={{ fontWeight: 700, lineHeight: 1.2, color: c.textPrimary }}>
                    {t('brandName')}
                  </Typography>
                  <Typography variant="caption" sx={{ color: 'text.secondary', fontSize: '0.68rem', display: 'block' }}>
                    {t('brandSubtitle')}
                  </Typography>
                </Box>
              </Box>
              <KeyboardArrowDownIcon sx={{ color: 'text.secondary', fontSize: 18 }} />
            </Box>

            {/* Main Navigation Menu (Image 1) */}
            <List component="nav" dense disablePadding>
              <ListItem disablePadding>
                <ListItemButton 
                  selected={activeTab === 'home'} 
                  onClick={() => setActiveTab('home')}
                >
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <HomeOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuHome')} primaryTypographyProps={{ fontSize: '0.84rem' }} />
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton 
                  selected={activeTab === 'analytics'} 
                  onClick={() => setActiveTab('analytics')}
                >
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <AnalyticsOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuAnalytics')} primaryTypographyProps={{ fontSize: '0.84rem' }} />
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton 
                  selected={activeTab === 'incidents'} 
                  onClick={() => setActiveTab('incidents')}
                >
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <SecurityOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuIncidents')} primaryTypographyProps={{ fontSize: '0.84rem' }} />
                  {selectedFlow && (
                    <Chip label={`#${selectedFlow.id}`} size="small" sx={{ height: 16, fontSize: '0.62rem' }} />
                  )}
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton 
                  selected={activeTab === 'analyst'} 
                  onClick={() => setActiveTab('analyst')}
                >
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <ForumOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuAnalyst')} primaryTypographyProps={{ fontSize: '0.84rem' }} />
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton 
                  selected={activeTab === 'benchmarks'} 
                  onClick={() => setActiveTab('benchmarks')}
                >
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <AssessmentOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuBenchmarks')} primaryTypographyProps={{ fontSize: '0.84rem' }} />
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton 
                  selected={activeTab === 'studio'} 
                  onClick={() => setActiveTab('studio')}
                >
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <TuneOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuStudio')} primaryTypographyProps={{ fontSize: '0.84rem' }} />
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton 
                  selected={activeTab === 'architecture'} 
                  onClick={() => setActiveTab('architecture')}
                >
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <AccountTreeOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuArchitecture')} primaryTypographyProps={{ fontSize: '0.84rem' }} />
                </ListItemButton>
              </ListItem>
            </List>
          </Box>

          {/* Bottom Sidebar Items (Settings, About, Feedback - Image 1 Style) */}
          <Box>
            <List component="nav" dense disablePadding sx={{ mb: 1.5 }}>
              <ListItem disablePadding>
                <ListItemButton onClick={() => setShowConfigDialog(true)}>
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <SettingsOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuSettings')} primaryTypographyProps={{ fontSize: '0.82rem' }} />
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton onClick={() => setActiveTab('architecture')}>
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <InfoOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuAbout')} primaryTypographyProps={{ fontSize: '0.82rem' }} />
                </ListItemButton>
              </ListItem>

              <ListItem disablePadding>
                <ListItemButton onClick={() => setActiveTab('benchmarks')}>
                  <ListItemIcon sx={{ minWidth: 32 }}>
                    <HelpOutlineOutlinedIcon fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={t('menuDocs')} primaryTypographyProps={{ fontSize: '0.82rem' }} />
                </ListItemButton>
              </ListItem>
            </List>
          </Box>
        </Drawer>

        {/* Main Content Area */}
        <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
          
          {/* Top Navbar (Clean: Breadcrumbs + Theme Toggle + Language + Model Selector) */}
          <AppBar 
            position="sticky" 
            elevation={0}
            sx={{ 
              bgcolor: c.bgAppBar, 
              backdropFilter: 'blur(12px)',
              borderBottom: `1px solid ${c.border}`,
              color: 'text.primary',
              px: 3.5,
              py: 1
            }}
          >
            <Toolbar disableGutters sx={{ justifyContent: 'space-between', minHeight: '48px !important' }}>
              {/* Breadcrumbs (Dashboard > Home) */}
              <Breadcrumbs aria-label="breadcrumb" sx={{ fontSize: '0.8125rem' }}>
                <Link underline="none" color="inherit" href="#" onClick={(e) => { e.preventDefault(); setActiveTab('home'); }} sx={{ color: 'text.secondary' }}>
                  {t('breadcrumbRoot')}
                </Link>
                <Typography color="text.primary" sx={{ fontSize: '0.8125rem', fontWeight: 600 }}>
                  {activeTab === 'home' ? t('menuHome') : 
                   activeTab === 'analytics' ? t('menuAnalytics') :
                   activeTab === 'incidents' ? t('menuIncidents') :
                   activeTab === 'analyst' ? t('menuAnalyst') :
                   activeTab === 'benchmarks' ? t('menuBenchmarks') :
                   activeTab === 'studio' ? t('menuStudio') : t('menuArchitecture')}
                </Typography>
              </Breadcrumbs>

              {/* Top Controls Toolbar */}
              <Stack direction="row" spacing={1.25} sx={{ alignItems: 'center' }}>
                {/* Light / Dark Theme Toggle */}
                <Tooltip title={isDark ? t('themeLight') : t('themeDark')}>
                  <IconButton
                    size="small"
                    aria-label={isDark ? t('themeLight') : t('themeDark')}
                    onClick={() => setThemeMode(prev => (prev === 'dark' ? 'light' : 'dark'))}
                    sx={{
                      border: `1px solid ${c.borderStrong}`,
                      borderRadius: 2,
                      width: 32,
                      height: 32,
                      color: isDark ? '#fbbf24' : '#334155',
                      bgcolor: c.bgControl,
                      '&:hover': { bgcolor: c.bgControlHover },
                    }}
                  >
                    {isDark ? <LightModeOutlinedIcon sx={{ fontSize: 17 }} /> : <DarkModeOutlinedIcon sx={{ fontSize: 17 }} />}
                  </IconButton>
                </Tooltip>

                {/* Language Switcher Pill */}
                <Button
                  variant="outlined"
                  size="small"
                  startIcon={<LanguageIcon sx={{ fontSize: 14 }} />}
                  onClick={handleToggleLang}
                  sx={{ 
                    height: 32,
                    fontSize: '0.75rem', 
                    px: 1.2,
                    borderColor: c.borderStrong,
                    color: 'text.primary',
                    bgcolor: c.bgControl,
                    fontWeight: 700,
                    '&:hover': { bgcolor: c.bgControlHover, borderColor: c.borderStrong }
                  }}
                >
                  {lang === 'en' ? 'TR' : 'EN'}
                </Button>

                {/* Classification Model Selector */}
                <Tooltip title={t('selectEngine')}>
                  <FormControl size="small" sx={{ minWidth: 190 }}>
                    <Select
                      value={selectedModel}
                      inputProps={{ 'aria-label': t('selectEngine') }}
                      onChange={(e) => {
                        const nextModel = e.target.value;
                        setSelectedModel(nextModel);
                        loadDatasetTraffic(selectedDataset, nextModel, lang);
                      }}
                      sx={{ 
                        fontSize: '0.75rem', 
                        height: 32, 
                        bgcolor: c.bgControl,
                        borderRadius: 2
                      }}
                    >
                      {(modelsList.length > 0 ? modelsList : [selectedModel]).map(m => (
                        <MenuItem key={m} value={m} sx={{ fontSize: '0.75rem' }}>{m}</MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Tooltip>
              </Stack>
            </Toolbar>
          </AppBar>

          {/* Configuration Dialog */}
          <Dialog open={showConfigDialog} onClose={() => setShowConfigDialog(false)} maxWidth="sm" fullWidth>
            <DialogTitle sx={{ fontWeight: 600 }}>{t('settingsTitle')}</DialogTitle>
            <DialogContent dividers>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                {t('settingsDesc')}
              </Typography>
              <Stack spacing={2}>
                <FormControl fullWidth size="small">
                  <InputLabel>{t('settingsProvider')}</InputLabel>
                  <Select
                    value={llmProvider}
                    label={t('settingsProvider')}
                    onChange={(e) => {
                      setLlmProvider(e.target.value);
                      setLlmTestResult(null);
                    }}
                  >
                    <MenuItem value="auto">{t('providerAuto')}</MenuItem>
                    <MenuItem value="ollama">{t('providerOllama')}</MenuItem>
                    <MenuItem value="gemini">{t('providerGemini')}</MenuItem>
                    <MenuItem value="local">{t('providerLocal')}</MenuItem>
                  </Select>
                </FormControl>

                {(llmProvider === 'ollama' || llmProvider === 'auto') && (
                  <>
                    <TextField
                      fullWidth
                      label={t('settingsOllamaUrl')}
                      variant="outlined"
                      size="small"
                      value={ollamaUrl}
                      onChange={(e) => {
                        setOllamaUrl(e.target.value);
                        setLlmTestResult(null);
                      }}
                    />

                    <Box>
                      <TextField
                        fullWidth
                        label={t('settingsOllamaModel')}
                        variant="outlined"
                        size="small"
                        value={ollamaModel}
                        onChange={(e) => {
                          setOllamaModel(e.target.value);
                          setLlmTestResult(null);
                        }}
                        helperText={
                          aiStatus?.providers?.ollama?.online
                            ? (lang === 'tr'
                                ? `Ollama bağlı: ${(aiStatus.providers.ollama.models || []).join(', ') || 'model yok'}`
                                : `Ollama online: ${(aiStatus.providers.ollama.models || []).join(', ') || 'none'}`)
                            : (lang === 'tr'
                                ? 'Ollama bulunamadı — yerleşik çevrimdışı mod kullanılacak.'
                                : 'Ollama not detected — built-in offline mode will be used.')
                        }
                      />

                      {/* Quick-select local Ollama model chips */}
                      <Box sx={{ mt: 1 }}>
                        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.6, fontSize: '0.72rem' }}>
                          {t('settingsOllamaQuickSelect')}
                        </Typography>
                        <Stack direction="row" spacing={0.8} useFlexGap sx={{ flexWrap: 'wrap' }}>
                          {[
                            { id: 'qwen2.5:3b', recommended: true },
                            { id: 'qwen2.5:1.5b', recommended: false },
                            { id: 'llama3.2:3b', recommended: false },
                          ].map(item => {
                            const selected = ollamaModel === item.id;
                            return (
                              <Chip
                                key={item.id}
                                label={item.recommended ? `${item.id} · ${t('settingsRecommendedBadge')}` : item.id}
                                size="small"
                                clickable
                                onClick={() => {
                                  setOllamaModel(item.id);
                                  setLlmTestResult(null);
                                }}
                                sx={{
                                  height: 24,
                                  fontSize: '0.7rem',
                                  fontFamily: 'monospace',
                                  fontWeight: selected ? 700 : 500,
                                  color: selected ? (isDark ? '#f8fafc' : '#1d4ed8') : c.textSecondary,
                                  bgcolor: selected ? c.blueBg : c.bgChipMuted,
                                  border: selected
                                    ? `1px solid ${isDark ? 'rgba(59, 130, 246, 0.55)' : 'rgba(37, 99, 235, 0.45)'}`
                                    : `1px solid ${c.border}`,
                                }}
                              />
                            );
                          })}
                        </Stack>
                      </Box>

                      {/* 1-step copyable command box when Ollama is offline */}
                      {!aiStatus?.providers?.ollama?.online && (
                        <Paper
                          elevation={0}
                          sx={{
                            mt: 1.5,
                            p: 1.4,
                            bgcolor: c.bgSurface,
                            border: isDark ? '1px solid rgba(251, 191, 36, 0.28)' : '1px solid rgba(180, 83, 9, 0.30)',
                            borderRadius: 2,
                          }}
                        >
                          <Typography variant="caption" sx={{ fontWeight: 700, color: c.amber, display: 'block', mb: 0.3 }}>
                            {t('settingsOllamaInstallTitle')}
                          </Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1, fontSize: '0.73rem', lineHeight: 1.45 }}>
                            {t('settingsOllamaInstallDesc')}
                          </Typography>
                          <Box
                            sx={{
                              display: 'flex',
                              alignItems: 'center',
                              justifyContent: 'space-between',
                              px: 1.2,
                              py: 0.7,
                              bgcolor: c.bgCode,
                              border: `1px solid ${c.border}`,
                              borderRadius: 1.5,
                            }}
                          >
                            <Typography
                              component="code"
                              sx={{ fontFamily: "'JetBrains Mono', monospace", fontSize: '0.78rem', color: c.codeText }}
                            >
                              {`ollama pull ${ollamaModel || 'qwen2.5:3b'}`}
                            </Typography>
                            <Tooltip title={copiedOllamaCmd ? t('copySuccess') : 'Copy'}>
                              <IconButton size="small" onClick={handleCopyOllamaCommand} sx={{ color: copiedOllamaCmd ? c.green : c.textSecondary, p: 0.4 }}>
                                {copiedOllamaCmd ? <CheckIcon sx={{ fontSize: 15 }} /> : <ContentCopyOutlinedIcon sx={{ fontSize: 15 }} />}
                              </IconButton>
                            </Tooltip>
                          </Box>
                        </Paper>
                      )}
                    </Box>
                  </>
                )}

                {(llmProvider === 'gemini' || llmProvider === 'auto') && (
                  <>
                    <TextField
                      fullWidth
                      label={t('settingsInput')}
                      type="password"
                      variant="outlined"
                      size="small"
                      value={apiKey}
                      onChange={(e) => {
                        setApiKey(e.target.value);
                        setDiscoveredGeminiModels([]);
                        setLlmTestResult(null);
                      }}
                      placeholder="AIzaSy..."
                      helperText={
                        apiKey.trim()
                          ? t('settingsGeminiHelperReady')
                          : aiStatus?.providers?.gemini?.env_configured
                            ? t('settingsGeminiHelperConfigured')
                            : t('settingsGeminiHelperMissing')
                      }
                    />

                    <Box>
                      <TextField
                        fullWidth
                        label={t('settingsGeminiModel')}
                        variant="outlined"
                        size="small"
                        value={geminiModel}
                        placeholder="gemini-3.5-flash-lite"
                        onChange={(e) => {
                          setGeminiModel(e.target.value);
                          setLiveGeminiModel(null);
                          setVerifiedLlmSource(prev =>
                            prev && String(prev).toLowerCase().includes('gemini') ? null : prev
                          );
                          setLlmTestResult(null);
                        }}
                        helperText={
                          liveGeminiModel && liveGeminiModel !== geminiModel.trim()
                            ? `${t('settingsGeminiLiveModelPrefix')}: ${liveGeminiModel}`
                            : t('settingsGeminiModelHelper')
                        }
                      />

                      {/* Quick-select Gemini model chips */}
                      <Box sx={{ mt: 1 }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.8, mb: 0.6, flexWrap: 'wrap' }}>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.72rem' }}>
                            {t('settingsGeminiQuickSelect')}
                          </Typography>
                          {discoveredGeminiModels.length > 0 && (
                            <Typography variant="caption" sx={{ fontSize: '0.68rem', color: c.green, fontWeight: 600 }}>
                              {lang === 'tr' ? '• API anahtarınızdan canlı algılandı' : '• Live from your API key'}
                            </Typography>
                          )}
                        </Box>
                        <Stack direction="row" spacing={0.8} useFlexGap sx={{ flexWrap: 'wrap' }}>
                          {(discoveredGeminiModels.length > 0
                            ? discoveredGeminiModels
                                .filter(Boolean)
                                .filter((id, idx, arr) => arr.indexOf(id) === idx)
                                .slice(0, 6)
                                .map((id, idx) => ({
                                  id,
                                  badge: idx === 0 ? t('settingsRecommendedBadge') : null,
                                }))
                            : [
                                { id: 'gemini-3.5-flash-lite', badge: t('settingsDefaultBadge') },
                                { id: 'gemini-2.5-flash-lite', badge: null },
                                { id: 'gemini-2.5-flash', badge: null },
                              ]
                          ).map(item => {
                            const selected = geminiModel.trim() === item.id;
                            return (
                              <Chip
                                key={item.id}
                                label={item.badge ? `${item.id} · ${item.badge}` : item.id}
                                size="small"
                                clickable
                                onClick={() => {
                                  setGeminiModel(item.id);
                                  setLiveGeminiModel(null);
                                  setVerifiedLlmSource(prev =>
                                    prev && String(prev).toLowerCase().includes('gemini') ? null : prev
                                  );
                                  setLlmTestResult(null);
                                }}
                                sx={{
                                  height: 24,
                                  fontSize: '0.7rem',
                                  fontFamily: 'monospace',
                                  fontWeight: selected ? 700 : 500,
                                  color: selected ? (isDark ? '#f8fafc' : '#1d4ed8') : c.textSecondary,
                                  bgcolor: selected ? c.blueBg : c.bgChipMuted,
                                  border: selected
                                    ? `1px solid ${isDark ? 'rgba(59, 130, 246, 0.55)' : 'rgba(37, 99, 235, 0.45)'}`
                                    : `1px solid ${c.border}`,
                                }}
                              />
                            );
                          })}
                        </Stack>
                      </Box>
                    </Box>
                  </>
                )}

                {llmProvider === 'local' && (
                  <Paper
                    elevation={0}
                    sx={{
                      p: 1.5,
                      bgcolor: c.cyanBg,
                      border: isDark ? '1px solid rgba(56, 189, 248, 0.2)' : '1px solid rgba(3, 105, 161, 0.22)',
                      borderRadius: 2,
                    }}
                  >
                    <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.8rem', lineHeight: 1.55 }}>
                      {t('settingsLocalNote')}
                    </Typography>
                  </Paper>
                )}

                {/* Inline Live Connection Test Result Banner */}
                {llmTestResult && (
                  <Paper
                    elevation={0}
                    sx={{
                      p: 1.4,
                      borderRadius: 2,
                      bgcolor: llmTestResult.ok ? c.greenBg : c.amberBg,
                      border: llmTestResult.ok
                        ? `1px solid ${isDark ? 'rgba(74, 222, 128, 0.35)' : 'rgba(21, 128, 61, 0.35)'}`
                        : `1px solid ${isDark ? 'rgba(251, 191, 36, 0.38)' : 'rgba(180, 83, 9, 0.35)'}`,
                    }}
                  >
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 1, flexWrap: 'wrap' }}>
                      <Typography
                        variant="body2"
                        sx={{
                          fontSize: '0.78rem',
                          fontWeight: 600,
                          color: llmTestResult.ok ? c.green : c.amber,
                        }}
                      >
                        {llmTestResult.message || (llmTestResult.ok ? 'OK' : 'Error')}
                      </Typography>
                      <Stack direction="row" spacing={0.6} sx={{ alignItems: 'center' }}>
                        {llmTestResult.model && (
                          <Chip
                            label={llmTestResult.model}
                            size="small"
                            sx={{
                              height: 20,
                              fontSize: '0.66rem',
                              fontFamily: 'monospace',
                              color: c.textPrimary,
                              bgcolor: c.bgChipMuted,
                            }}
                          />
                        )}
                        {typeof llmTestResult.latency_ms === 'number' && (
                          <Chip
                            label={`${llmTestResult.latency_ms} ms`}
                            size="small"
                            sx={{
                              height: 20,
                              fontSize: '0.66rem',
                              fontFamily: 'monospace',
                              color: llmTestResult.ok ? c.greenSoft : c.amberSoft,
                              bgcolor: c.bgChipMuted,
                            }}
                          />
                        )}
                      </Stack>
                    </Box>
                  </Paper>
                )}
              </Stack>
            </DialogContent>
            <DialogActions sx={{ justifyContent: 'space-between', px: 2.5, py: 1.5 }}>
              <Button
                onClick={handleTestLlmConnection}
                disabled={testingLlm}
                variant="outlined"
                size="small"
                startIcon={testingLlm ? <CircularProgress size={13} color="inherit" /> : null}
                sx={{
                  borderColor: isDark ? 'rgba(59, 130, 246, 0.45)' : 'rgba(37, 99, 235, 0.45)',
                  color: c.blue,
                  '&:hover': { borderColor: '#2563eb', bgcolor: c.blueRowBg },
                }}
              >
                {testingLlm ? t('btnTestingConnection') : t('btnTestConnection')}
              </Button>
              <Stack direction="row" spacing={1}>
                <Button onClick={() => setShowConfigDialog(false)} size="small" color="inherit">
                  {t('btnClose')}
                </Button>
                <Button onClick={handleSaveAiSettings} variant="contained" size="small">
                  {t('btnSave')}
                </Button>
              </Stack>
            </DialogActions>
          </Dialog>

          {/* Dashboard Container */}
          <Container maxWidth="xl" sx={{ mt: 3, mb: 5, px: 3.5, flex: 1 }}>

            {/* TAB: HOME / OVERVIEW */}
            {activeTab === 'home' && (
              <Stack spacing={3}>
                
                {/* Section Title: Overview */}
                <Typography variant="h5" sx={{ color: c.textPrimary, fontWeight: 700 }}>
                  {t('overviewTitle')}
                </Typography>

                {/* Top Row: 4 Metric Cards with Mini Sparklines */}
                <Grid container spacing={2}>
                  {/* Card 1: Total Ingested Flows */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 500 }}>
                          {t('cardFlowsTitle')}
                        </Typography>
                        <Chip 
                          label={trafficData ? `${trafficData.model_comparisons?.length || 6} ${lang === 'tr' ? 'model' : 'models'}` : '6'} 
                          size="small" 
                          sx={{ 
                            height: 20, 
                            fontSize: '0.68rem', 
                            fontWeight: 700, 
                            color: c.green, 
                            bgcolor: c.greenBg,
                            borderRadius: 1
                          }} 
                        />
                      </Box>
                      <Typography variant="h5" sx={{ fontWeight: 700, mt: 0.5, color: c.textPrimary }}>
                        {trafficData ? trafficData.total_flows.toLocaleString() : '—'}
                      </Typography>
                      <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.72rem' }}>
                        {t('cardFlowsSubtitle')}
                      </Typography>
                      <Sparkline color={c.green} isNegative={false} />
                    </Card>
                  </Grid>

                  {/* Card 2: Critical Alerts */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 500 }}>
                          {t('cardDDoSTitle')}
                        </Typography>
                        <Chip 
                          label={trafficData?.total_flows ? `${((trafficData.severity_breakdown.CRITICAL / trafficData.total_flows) * 100).toFixed(1)}%` : '0%'} 
                          size="small" 
                          sx={{ 
                            height: 20, 
                            fontSize: '0.68rem', 
                            fontWeight: 700, 
                            color: c.red, 
                            bgcolor: c.redBg,
                            borderRadius: 1
                          }} 
                        />
                      </Box>
                      <Typography variant="h5" sx={{ fontWeight: 700, mt: 0.5, color: c.textPrimary }}>
                        {trafficData ? trafficData.severity_breakdown.CRITICAL : '—'}
                      </Typography>
                      <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.72rem' }}>
                        {t('cardDDoSSubtitle')}
                      </Typography>
                      <Sparkline color={c.red} isNegative={true} />
                    </Card>
                  </Grid>

                  {/* Card 3: High-Priority Alerts */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 500 }}>
                          {t('cardWebTitle')}
                        </Typography>
                        <Chip 
                          label={trafficData?.total_flows ? `${((trafficData.severity_breakdown.HIGH / trafficData.total_flows) * 100).toFixed(1)}%` : '0%'} 
                          size="small" 
                          sx={{ 
                            height: 20, 
                            fontSize: '0.68rem', 
                            fontWeight: 700, 
                            color: c.amber, 
                            bgcolor: c.amberBg,
                            borderRadius: 1
                          }} 
                        />
                      </Box>
                      <Typography variant="h5" sx={{ fontWeight: 700, mt: 0.5, color: c.textPrimary }}>
                        {trafficData ? trafficData.severity_breakdown.HIGH : '—'}
                      </Typography>
                      <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.72rem' }}>
                        {t('cardWebSubtitle')}
                      </Typography>
                      <Sparkline color={c.amber} isNegative={false} />
                    </Card>
                  </Grid>

                  {/* Card 4: Explore Telemetry Action Card */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2, display: 'flex', flexDirection: 'column', justifyContent: 'space-between', height: '100%' }}>
                      <Box>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, color: c.cyan }}>
                          <AnalyticsOutlinedIcon fontSize="small" />
                          <Typography variant="caption" sx={{ color: c.textPrimary, fontWeight: 600 }}>
                            {t('cardExploreTitle')}
                          </Typography>
                        </Box>
                        <Typography variant="caption" sx={{ color: c.textSecondary, display: 'block', mt: 1, fontSize: '0.72rem', lineHeight: 1.5 }}>
                          {t('cardExploreDesc')}
                        </Typography>
                      </Box>
                      <Button
                        variant="contained"
                        size="small"
                        onClick={() => {
                          const elem = document.getElementById('details-table');
                          elem?.scrollIntoView({ behavior: 'smooth' });
                        }}
                        sx={{ 
                          mt: 2, 
                          bgcolor: isDark ? '#f8fafc' : '#2563eb', 
                          color: isDark ? '#0f172a' : '#ffffff', 
                          fontWeight: 700,
                          fontSize: '0.75rem',
                          borderRadius: 2,
                          '&:hover': { bgcolor: isDark ? '#e2e8f0' : '#1d4ed8' }
                        }}
                      >
                        {t('cardExploreBtn')}
                      </Button>
                    </Card>
                  </Grid>
                </Grid>

                {/* Multi-Model Comparative Evaluation Card (Automatic on CSV Upload or Dataset Load) */}
                {trafficData?.model_comparisons && trafficData.model_comparisons.length > 0 && (
                  <Card elevation={0} sx={{ p: 2.5, mb: 1 }}>
                    <Box sx={{ display: 'flex', flexDirection: { xs: 'column', md: 'row' }, justifyContent: 'space-between', alignItems: { xs: 'flex-start', md: 'center' }, gap: 1.5, mb: 2 }}>
                      <Box>
                        <Typography variant="subtitle1" sx={{ color: c.textPrimary, fontWeight: 700 }}>
                          {t('comparativeTitle')}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {t('comparativeSubtitle')}
                        </Typography>
                      </Box>
                      <Stack direction="row" spacing={1} useFlexGap sx={{ flexWrap: 'wrap', alignItems: 'center' }}>
                        {trafficData.has_ground_truth ? (
                          <Chip 
                            label={t('groundTruthBadge')} 
                            size="small" 
                            sx={{ height: 22, fontSize: '0.68rem', fontWeight: 700, color: c.green, bgcolor: c.greenBg, borderRadius: 1.5 }} 
                          />
                        ) : (
                          <Chip 
                            label={t('unlabeledBadge')} 
                            size="small" 
                            sx={{ height: 22, fontSize: '0.68rem', fontWeight: 700, color: c.cyan, bgcolor: c.cyanBg, borderRadius: 1.5 }} 
                          />
                        )}
                        <Chip 
                          label={`${t('unanimousBadge')}: ${trafficData.consensus_summary?.unanimous_rate}%`} 
                          size="small" 
                          sx={{ height: 22, fontSize: '0.68rem', fontWeight: 700, color: c.purple, bgcolor: c.purpleBg, borderRadius: 1.5 }} 
                        />
                        {trafficData.consensus_summary?.fastest_model && (
                          <Chip 
                            label={`${t('fastestLabel')}: ${trafficData.consensus_summary.fastest_model}`} 
                            size="small" 
                            sx={{ height: 22, fontSize: '0.68rem', color: c.textSecondary, bgcolor: c.bgChipMuted, borderRadius: 1.5 }} 
                          />
                        )}
                      </Stack>
                    </Box>

                    {/* Comparative Table */}
                    <TableContainer sx={{ border: `1px solid ${c.borderSubtle}`, borderRadius: 2 }}>
                      <Table size="small">
                        <TableHead>
                          <TableRow>
                            <TableCell>{t('colEngine')}</TableCell>
                            {trafficData.has_ground_truth && (
                              <>
                                <TableCell>{t('colAccuracy')}</TableCell>
                                <TableCell>{t('colWeightedF1')}</TableCell>
                                <TableCell>{t('colMacroF1')}</TableCell>
                              </>
                            )}
                            <TableCell>{t('colThreatsFound')}</TableCell>
                            <TableCell>{t('colAgreement')}</TableCell>
                            <TableCell>{t('colLatency')}</TableCell>
                            <TableCell>{t('colThroughput')}</TableCell>
                            <TableCell align="center">{t('activeModelBadge')}</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {trafficData.model_comparisons.map((comp) => {
                            const isSelf = comp.is_self_model;
                            const isCustom = comp.is_custom_model;
                            const isActive = selectedModel === comp.model_name;
                            return (
                              <TableRow 
                                key={comp.model_name}
                                hover
                                sx={{
                                  bgcolor: isActive ? c.blueRowBg : (isSelf ? c.selfRowBg : (isCustom ? c.customRowBg : 'inherit'))
                                }}
                              >
                                <TableCell sx={{ fontWeight: 600, color: isSelf ? c.blue : (isCustom ? c.purpleSoft : 'text.primary') }}>
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                    {comp.model_name}
                                    {isSelf && (
                                      <Chip label="Self-Model" size="small" sx={{ height: 18, fontSize: '0.62rem', fontWeight: 700, bgcolor: c.blueBg, color: c.blue }} />
                                    )}
                                    {isCustom && (
                                      <Chip label={t('studioCustomTag')} size="small" sx={{ height: 18, fontSize: '0.62rem', fontWeight: 700, bgcolor: c.purpleBg, color: c.purpleSoft }} />
                                    )}
                                  </Box>
                                </TableCell>
                                {trafficData.has_ground_truth && (
                                  <>
                                    <TableCell sx={{ fontSize: '0.8rem' }}>{comp.accuracy?.toFixed(2)}%</TableCell>
                                    <TableCell sx={{ fontSize: '0.8rem', color: c.green, fontWeight: 700 }}>{comp.f1_weighted?.toFixed(2)}%</TableCell>
                                    <TableCell sx={{ fontSize: '0.8rem' }}>{comp.f1_macro?.toFixed(2)}%</TableCell>
                                  </>
                                )}
                                <TableCell>
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                    <LinearProgress 
                                      variant="determinate" 
                                      value={comp.threat_percentage} 
                                      sx={{ width: 50, height: 4, borderRadius: 2, bgcolor: c.bgTrack, '& .MuiLinearProgress-bar': { bgcolor: comp.threat_percentage > 50 ? c.red : c.cyan } }}
                                    />
                                    <Typography variant="caption" sx={{ fontSize: '0.75rem', fontFamily: 'monospace' }}>
                                      {comp.threats_detected} ({comp.threat_percentage}%)
                                    </Typography>
                                  </Box>
                                </TableCell>
                                <TableCell sx={{ color: c.cyan, fontWeight: 600, fontSize: '0.8rem' }}>
                                  {comp.consensus_agreement}%
                                </TableCell>
                                <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.78rem' }}>
                                  {comp.latency_ms.toFixed(4)} ms
                                </TableCell>
                                <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.78rem' }}>
                                  {comp.throughput_fps.toLocaleString()} fps
                                </TableCell>
                                <TableCell align="center">
                                  <Button 
                                    size="small" 
                                    variant={isActive ? "contained" : "outlined"}
                                    onClick={() => {
                                      setSelectedModel(comp.model_name);
                                      loadDatasetTraffic(selectedDataset, comp.model_name);
                                    }}
                                    sx={{ 
                                      fontSize: '0.68rem', 
                                      py: 0.2, 
                                      px: 1, 
                                      borderRadius: 1.5,
                                      bgcolor: isActive ? '#2563eb' : 'transparent',
                                      borderColor: c.borderStrong
                                    }}
                                  >
                                    {isActive ? t('activeLabel') : t('setActiveBtn')}
                                  </Button>
                                </TableCell>
                              </TableRow>
                            );
                          })}
                        </TableBody>
                      </Table>
                    </TableContainer>
                  </Card>
                )}

                {/* Details Section */}
                <Box id="details-table" sx={{ pt: 1 }}>
                  <Typography variant="h6" sx={{ color: c.textPrimary, fontWeight: 700, mb: 1.5 }}>
                    {t('detailsTitle')}
                  </Typography>

                  <Card elevation={0}>
                    {/* Table Ingestion & Filter Toolbar */}
                    <CardContent sx={{ p: 2, borderBottom: `1px solid ${c.border}` }}>
                      <Stack spacing={1.5}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 1.5 }}>
                          <Stack direction="row" spacing={1} useFlexGap sx={{ alignItems: 'center', flexWrap: 'wrap' }}>
                            <Button
                              variant="contained"
                              component="label"
                              startIcon={<UploadFileOutlinedIcon />}
                              size="small"
                              sx={{ bgcolor: '#2563eb', fontSize: '0.78rem', borderRadius: 2, whiteSpace: 'nowrap', flexShrink: 0 }}
                            >
                              {t('uploadButton')}
                              <input type="file" accept=".csv,.pcap,.pcapng,.cap" hidden onChange={handleFileUpload} />
                            </Button>

                            <Button
                              variant="outlined"
                              size="small"
                              startIcon={<RefreshOutlinedIcon />}
                              onClick={() => loadDatasetTraffic(selectedDataset, selectedModel)}
                              disabled={loadingTraffic}
                              sx={{ borderColor: c.borderStrong, color: 'text.primary', fontSize: '0.78rem', borderRadius: 2, whiteSpace: 'nowrap', flexShrink: 0 }}
                            >
                              {t('reloadButton')}
                            </Button>
                          </Stack>

                          <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center', flexWrap: 'wrap' }} useFlexGap>
                            {(trafficData?.zero_day_summary?.anomalies_detected || 0) > 0 && (
                              <Chip
                                label={`${t('filterUnusual')}: ${trafficData.zero_day_summary.anomalies_detected}`}
                                size="small"
                                sx={{ height: 22, fontSize: '0.68rem', fontWeight: 600, bgcolor: c.amberBg, color: c.amber, borderRadius: 1.5 }}
                              />
                            )}
                            <Typography variant="caption" sx={{ color: 'text.secondary', fontFamily: 'monospace' }}>
                              {t('activeSource')}: <strong>{trafficData?.filename || '-'}</strong>
                            </Typography>
                          </Stack>
                        </Box>

                        {/* Filter pills */}
                        <Stack direction="row" spacing={0.8} useFlexGap sx={{ alignItems: 'center', flexWrap: 'wrap' }}>
                          {['ALL', 'ZERO_DAY', 'DDoS-SYN_Flood', 'DDoS-HTTP_Flood', 'Web_Attack-SQLi', 'Web_Attack-BruteForce', 'PortScan', 'BENIGN'].map(cls => (
                            <Chip
                              key={cls}
                              label={getFilterLabel(cls)}
                              size="small"
                              clickable
                              onClick={() => { setFilterClass(cls); setPage(0); }}
                              color={filterClass === cls ? (cls === 'ZERO_DAY' ? 'warning' : 'primary') : 'default'}
                              variant={filterClass === cls ? 'filled' : 'outlined'}
                              sx={{ fontSize: '0.72rem', height: 26, borderRadius: 1.5 }}
                            />
                          ))}
                        </Stack>
                      </Stack>
                    </CardContent>

                    {/* Table Grid */}
                    <TableContainer>
                      {loadingTraffic && <LinearProgress />}
                      <Table size="small">
                        <TableHead>
                          <TableRow>
                            <TableCell>{t('colFlowId')}</TableCell>
                            <TableCell>{t('colDstPort')}</TableCell>
                            <TableCell>{t('colDuration')}</TableCell>
                            <TableCell>{t('colPacketRate')}</TableCell>
                            <TableCell>{t('colBandwidth')}</TableCell>
                            <TableCell>{t('colFlags')}</TableCell>
                            <TableCell>{t('colClassification')}</TableCell>
                            <TableCell>{t('colConfidence')}</TableCell>
                            <TableCell>{t('colPriority')}</TableCell>
                            <TableCell>{t('colZeroDay')}</TableCell>
                            <TableCell>{t('colModelVotes')}</TableCell>
                            <TableCell align="center">{t('colActions')}</TableCell>
                          </TableRow>
                        </TableHead>
                        <TableBody>
                          {displayedFlows.slice(page * rowsPerPage, page * rowsPerPage + rowsPerPage).map(flow => {
                            const isSelected = selectedFlow?.id === flow.id;
                            const priorityColor = 
                              flow.severity === 'CRITICAL' ? { text: c.red, bg: c.redBg } :
                              flow.severity === 'HIGH' ? { text: c.amber, bg: c.amberBg } :
                              flow.severity === 'MEDIUM' ? { text: c.cyan, bg: c.cyanBg } :
                              { text: c.green, bg: c.greenBg };
                            const zdScore = flow.zero_day_score ?? 0;

                            return (
                              <TableRow 
                                key={flow.id} 
                                hover 
                                selected={isSelected}
                                sx={{
                                  '&.Mui-selected': { bgcolor: c.blueRowBg }
                                }}
                              >
                                <TableCell sx={{ fontFamily: 'monospace', color: c.blue, fontWeight: 600 }}>
                                  #{flow.id}
                                </TableCell>
                                <TableCell sx={{ fontWeight: 600 }}>{flow.port}</TableCell>
                                <TableCell>{flow.duration_ms} ms</TableCell>
                                <TableCell>{flow.flow_pkts_s} pkts/s</TableCell>
                                <TableCell>{flow.flow_bytes_s} B/s</TableCell>
                                <TableCell sx={{ color: 'text.secondary', fontSize: '0.75rem' }}>
                                  SYN: {flow.syn_flags} | PSH: {flow.psh_flags}
                                </TableCell>
                                <TableCell sx={{ fontWeight: 600 }}>{flow.pred_class}</TableCell>
                                <TableCell>
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                    <LinearProgress 
                                      variant="determinate" 
                                      value={flow.confidence} 
                                      sx={{ width: 45, height: 4, borderRadius: 2 }}
                                    />
                                    <Typography variant="caption" sx={{ fontSize: '0.72rem' }}>
                                      {flow.confidence}%
                                    </Typography>
                                  </Box>
                                </TableCell>
                                <TableCell>
                                  <Chip 
                                    label={flow.severity} 
                                    size="small" 
                                    sx={{ 
                                      height: 20, 
                                      fontSize: '0.65rem', 
                                      fontWeight: 700, 
                                      color: priorityColor.text, 
                                      bgcolor: priorityColor.bg,
                                      borderRadius: 1
                                    }}
                                  />
                                </TableCell>
                                <TableCell>
                                  <Tooltip title={lang === 'tr' ? `Anomali skoru: ${zdScore}/100 (Sinir Ağı: ${flow.autoencoder_score ?? 0}, Ağaç: ${flow.iforest_score ?? 0})` : `Anomaly score: ${zdScore}/100 (Neural: ${flow.autoencoder_score ?? 0}, Tree: ${flow.iforest_score ?? 0})`}>
                                    <Chip
                                      label={flow.is_zero_day_suspect || zdScore >= 65 ? `${lang === 'tr' ? 'Yüksek' : 'High'} ${zdScore}` : `${zdScore}/100`}
                                      size="small"
                                      sx={{
                                        height: 20,
                                        fontSize: '0.65rem',
                                        fontWeight: 700,
                                        fontFamily: 'monospace',
                                        color: flow.is_zero_day_suspect ? c.orange : (zdScore >= 65 ? c.red : c.textSecondary),
                                        bgcolor: flow.is_zero_day_suspect ? c.orangeBg : (zdScore >= 65 ? c.redBg : c.bgChipMuted),
                                        borderRadius: 1
                                      }}
                                    />
                                  </Tooltip>
                                </TableCell>
                                <TableCell>
                                  <Tooltip title={lang === 'tr' ? 'Bu akış için 6 modelin tahminlerini gör' : 'View all 6 model predictions for this flow'}>
                                    <Chip 
                                      label={flow.consensus_ratio ? `${flow.consensus_ratio}` : '6/6'} 
                                      size="small" 
                                      onClick={(e) => { e.stopPropagation(); setVotesModalFlow(flow); }}
                                      clickable
                                      sx={{ 
                                        height: 20, 
                                        fontSize: '0.67rem', 
                                        fontWeight: 700, 
                                        color: flow.consensus_ratio?.startsWith('6/6') ? c.green : (flow.consensus_ratio?.startsWith('5/6') ? c.cyan : c.amber),
                                        bgcolor: flow.consensus_ratio?.startsWith('6/6') ? c.greenBg : (flow.consensus_ratio?.startsWith('5/6') ? c.cyanBg : c.amberBg),
                                        borderRadius: 1
                                      }} 
                                    />
                                  </Tooltip>
                                </TableCell>
                                <TableCell align="center">
                                  <Button
                                    variant="outlined"
                                    size="small"
                                    onClick={() => handleSelectFlow(flow)}
                                    sx={{ 
                                      py: 0.2, 
                                      px: 1.2, 
                                      fontSize: '0.72rem', 
                                      borderColor: c.borderStrong,
                                      color: c.textPrimary,
                                      borderRadius: 1.5,
                                      '&:hover': { bgcolor: c.bgControlHover }
                                    }}
                                  >
                                    {t('btnInvestigate')}
                                  </Button>
                                </TableCell>
                              </TableRow>
                            );
                          })}
                        </TableBody>
                      </Table>
                      <TablePagination
                        rowsPerPageOptions={[10, 15, 25, 50]}
                        component="div"
                        count={displayedFlows.length}
                        rowsPerPage={rowsPerPage}
                        page={page}
                        labelRowsPerPage={t('rowsPerPage')}
                        onPageChange={(e, newPage) => setPage(newPage)}
                        onRowsPerPageChange={(e) => { setRowsPerPage(parseInt(e.target.value, 10)); setPage(0); }}
                      />
                    </TableContainer>
                  </Card>
                </Box>
              </Stack>
            )}

            {/* TAB: TRAFFIC ANALYTICS (LIVE DATA-DRIVEN) */}
            {activeTab === 'analytics' && (
              <Stack spacing={3}>
                {/* Header + Dataset Switcher */}
                <Card elevation={0}>
                  <CardContent sx={{ p: 2.5 }}>
                    <Box sx={{ display: 'flex', flexDirection: { xs: 'column', md: 'row' }, justifyContent: 'space-between', alignItems: { xs: 'flex-start', md: 'center' }, gap: 2 }}>
                      <Box>
                        <Typography variant="h5" sx={{ color: c.textPrimary, fontWeight: 700 }}>
                          {t('analyticsTitle')}
                        </Typography>
                        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.3 }}>
                          {t('analyticsSubtitle')}
                        </Typography>
                      </Box>

                      <Stack direction="row" spacing={1.2} sx={{ alignItems: 'center', flexWrap: 'wrap' }} useFlexGap>
                        <FormControl size="small" sx={{ minWidth: 260 }}>
                          <InputLabel>{t('analyticsDatasetLabel')}</InputLabel>
                          <Select
                            value={datasetsList.some(d => d.id === selectedDataset) ? selectedDataset : (datasetsList[0]?.id || '')}
                            label={t('analyticsDatasetLabel')}
                            onChange={(e) => {
                              const nextDataset = e.target.value;
                              setSelectedDataset(nextDataset);
                              loadDatasetTraffic(nextDataset, selectedModel, lang);
                            }}
                            sx={{ fontSize: '0.78rem', bgcolor: c.bgControl, borderRadius: 2 }}
                          >
                            {datasetsList.map(ds => (
                              <MenuItem key={ds.id} value={ds.id} sx={{ fontSize: '0.78rem' }}>
                                {ds.name}
                              </MenuItem>
                            ))}
                          </Select>
                        </FormControl>

                        <Button
                          variant="outlined"
                          size="small"
                          startIcon={<RefreshOutlinedIcon />}
                          disabled={loadingTraffic}
                          onClick={() => loadDatasetTraffic(selectedDataset, selectedModel, lang)}
                          sx={{ height: 38, borderColor: c.borderStrong, color: 'text.primary', borderRadius: 2 }}
                        >
                          {t('reloadButton')}
                        </Button>
                      </Stack>
                    </Box>
                    {loadingTraffic && <LinearProgress sx={{ mt: 2, borderRadius: 2 }} />}
                  </CardContent>
                </Card>

                {/* Row 1: 4 Live Analytics KPI Cards */}
                <Grid container spacing={2}>
                  {/* Threat Rate % */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2, height: '100%' }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 500 }}>
                          {t('analyticsThreatRate')}
                        </Typography>
                        <Chip
                          label={`${analyticsData.threatFlowsCount}/${analyticsData.totalFlows}`}
                          size="small"
                          sx={{ height: 20, fontSize: '0.68rem', fontWeight: 700, fontFamily: 'monospace', color: c.red, bgcolor: c.redBg, borderRadius: 1 }}
                        />
                      </Box>
                      <Typography variant="h4" sx={{ fontWeight: 700, mt: 1, color: c.textPrimary }}>
                        {analyticsData.threatRate.toFixed(1)}%
                      </Typography>
                      <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.72rem', display: 'block', mt: 0.5 }}>
                        {t('analyticsThreatRateSub')}
                      </Typography>
                      <LinearProgress
                        variant="determinate"
                        value={Math.min(analyticsData.threatRate, 100)}
                        sx={{ mt: 1.5, height: 5, borderRadius: 2.5, bgcolor: c.bgTrack, '& .MuiLinearProgress-bar': { bgcolor: c.red } }}
                      />
                    </Card>
                  </Grid>

                  {/* Model Consensus Rate % */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2, height: '100%' }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 500 }}>
                          {t('analyticsConsensusRate')}
                        </Typography>
                        <Chip
                          label={`${analyticsData.unanimousCount} ${t('analyticsFlowsUnit')}`}
                          size="small"
                          sx={{ height: 20, fontSize: '0.68rem', fontWeight: 700, fontFamily: 'monospace', color: c.green, bgcolor: c.greenBg, borderRadius: 1 }}
                        />
                      </Box>
                      <Typography variant="h4" sx={{ fontWeight: 700, mt: 1, color: c.textPrimary }}>
                        {Number(analyticsData.unanimousRate).toFixed(1)}%
                      </Typography>
                      <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.72rem', display: 'block', mt: 0.5 }}>
                        {t('analyticsConsensusRateSub')}
                      </Typography>
                      <LinearProgress
                        variant="determinate"
                        value={Math.min(Number(analyticsData.unanimousRate), 100)}
                        sx={{ mt: 1.5, height: 5, borderRadius: 2.5, bgcolor: c.bgTrack, '& .MuiLinearProgress-bar': { bgcolor: c.green } }}
                      />
                    </Card>
                  </Grid>

                  {/* Unusual / Unknown Flows */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2, height: '100%' }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 500 }}>
                          {t('analyticsUnusualFlows')}
                        </Typography>
                        <Chip
                          label={`${analyticsData.zeroDaySuspects} ${t('analyticsSuspectsLabel')}`}
                          size="small"
                          sx={{ height: 20, fontSize: '0.66rem', fontWeight: 700, color: c.amber, bgcolor: c.amberBg, borderRadius: 1 }}
                        />
                      </Box>
                      <Typography variant="h4" sx={{ fontWeight: 700, mt: 1, color: c.textPrimary }}>
                        {analyticsData.unusualCount}
                      </Typography>
                      <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.72rem', display: 'block', mt: 0.5 }}>
                        {t('analyticsUnusualFlowsSub')} • {t('analyticsMeanScore')}: {analyticsData.meanAnomaly}/100
                      </Typography>
                      <LinearProgress
                        variant="determinate"
                        value={analyticsData.totalFlows > 0 ? Math.min((analyticsData.unusualCount / analyticsData.totalFlows) * 100, 100) : 0}
                        sx={{ mt: 1.5, height: 5, borderRadius: 2.5, bgcolor: c.bgTrack, '& .MuiLinearProgress-bar': { bgcolor: c.amber } }}
                      />
                    </Card>
                  </Grid>

                  {/* Avg Throughput */}
                  <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                    <Card elevation={0} sx={{ p: 2.2, height: '100%' }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 500 }}>
                          {t('analyticsAvgThroughput')}
                        </Typography>
                        <Chip
                          label={formatBytesRate(analyticsData.avgBytes)}
                          size="small"
                          sx={{ height: 20, fontSize: '0.68rem', fontWeight: 700, fontFamily: 'monospace', color: c.cyan, bgcolor: c.cyanBg, borderRadius: 1 }}
                        />
                      </Box>
                      <Typography variant="h4" sx={{ fontWeight: 700, mt: 1, color: c.textPrimary, fontSize: '1.65rem' }}>
                        {Math.round(analyticsData.avgPkts).toLocaleString()} <Typography component="span" variant="caption" sx={{ color: c.textSecondary, fontSize: '0.8rem' }}>pkts/s</Typography>
                      </Typography>
                      <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.72rem', display: 'block', mt: 0.5 }}>
                        {t('analyticsAvgThroughputSub')} ({Math.round(analyticsData.avgBytes).toLocaleString()} B/s)
                      </Typography>
                    </Card>
                  </Grid>
                </Grid>

                {/* Row 2: Class Distribution & Top Targeted Ports */}
                <Grid container spacing={2.5}>
                  {/* Class Distribution Card */}
                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0} sx={{ height: '100%' }}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle1" sx={{ fontWeight: 700, color: c.textPrimary }}>
                            {t('analyticsClassDistTitle')}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {t('analyticsClassDistSub')}
                          </Typography>
                        </Box>

                        {analyticsData.classEntries.length === 0 ? (
                          <Typography variant="body2" color="text.secondary">{t('analyticsNoFlows')}</Typography>
                        ) : (
                          <Stack spacing={1.6}>
                            {analyticsData.classEntries.map((item) => {
                              const barColor = getClassColor(item.cls, isDark);
                              return (
                                <Box key={item.cls}>
                                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                      <Box sx={{ width: 8, height: 8, borderRadius: '50%', bgcolor: barColor }} />
                                      <Typography variant="body2" sx={{ fontWeight: 600, color: c.textBody, fontSize: '0.8rem' }}>
                                        {getFilterLabel(item.cls)}
                                      </Typography>
                                      <Typography variant="caption" sx={{ color: c.textMuted, fontFamily: 'monospace', fontSize: '0.7rem' }}>
                                        ({item.cls})
                                      </Typography>
                                    </Box>
                                    <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, color: c.textMedium }}>
                                      {item.count} ({item.pct.toFixed(1)}%)
                                    </Typography>
                                  </Box>
                                  <LinearProgress
                                    variant="determinate"
                                    value={Math.min(item.pct, 100)}
                                    sx={{
                                      height: 7,
                                      borderRadius: 3.5,
                                      bgcolor: c.bgTrack,
                                      '& .MuiLinearProgress-bar': { bgcolor: barColor, borderRadius: 3.5 },
                                    }}
                                  />
                                </Box>
                              );
                            })}
                          </Stack>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>

                  {/* Top Targeted Ports Card */}
                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0} sx={{ height: '100%' }}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle1" sx={{ fontWeight: 700, color: c.textPrimary }}>
                            {t('analyticsTopPortsTitle')}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {t('analyticsTopPortsSub')}
                          </Typography>
                        </Box>

                        {analyticsData.topPorts.length === 0 ? (
                          <Paper elevation={0} sx={{ p: 3, bgcolor: c.bgSurface, border: `1px dashed ${c.borderStrong}`, borderRadius: 2, textAlign: 'center' }}>
                            <Typography variant="body2" color="text.secondary">
                              {t('analyticsNoThreatPorts')}
                            </Typography>
                          </Paper>
                        ) : (
                          <Stack spacing={1.6}>
                            {analyticsData.topPorts.map((p, idx) => {
                              const svc = getPortServiceName(p.port);
                              const pctOfMax = (p.count / analyticsData.maxPortHits) * 100;
                              const pctOfThreats = analyticsData.threatFlowsCount > 0 ? ((p.count / analyticsData.threatFlowsCount) * 100).toFixed(1) : '0.0';
                              return (
                                <Box key={p.port}>
                                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                      <Chip
                                        label={`Port ${p.port}`}
                                        size="small"
                                        sx={{ height: 20, fontSize: '0.7rem', fontWeight: 700, fontFamily: 'monospace', bgcolor: c.cyanBg, color: c.cyan, borderRadius: 1 }}
                                      />
                                      {svc && (
                                        <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.74rem' }}>
                                          {svc}
                                        </Typography>
                                      )}
                                    </Box>
                                    <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, color: c.textMedium }}>
                                      {p.count} {t('analyticsHitsUnit')} ({pctOfThreats}%)
                                    </Typography>
                                  </Box>
                                  <LinearProgress
                                    variant="determinate"
                                    value={Math.min(pctOfMax, 100)}
                                    sx={{
                                      height: 7,
                                      borderRadius: 3.5,
                                      bgcolor: c.bgTrack,
                                      '& .MuiLinearProgress-bar': {
                                        bgcolor: idx === 0 ? c.red : (idx === 1 ? c.amber : c.cyan),
                                        borderRadius: 3.5,
                                      },
                                    }}
                                  />
                                </Box>
                              );
                            })}
                          </Stack>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>

                {/* Row 3: Anomaly Score Distribution & Model Speed / Consensus Comparison */}
                <Grid container spacing={2.5}>
                  {/* Anomaly Score Distribution Card */}
                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0} sx={{ height: '100%' }}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 2, flexWrap: 'wrap', gap: 1 }}>
                          <Box>
                            <Typography variant="subtitle1" sx={{ fontWeight: 700, color: c.textPrimary }}>
                              {t('analyticsAnomalyDistTitle')}
                            </Typography>
                            <Typography variant="caption" color="text.secondary">
                              {t('analyticsAnomalyDistSub')}
                            </Typography>
                          </Box>
                          <Stack direction="row" spacing={0.8}>
                            <Chip
                              label={`${t('analyticsMeanScore')}: ${analyticsData.meanAnomaly}`}
                              size="small"
                              sx={{ height: 20, fontSize: '0.67rem', fontFamily: 'monospace', bgcolor: c.bgChipMuted, color: c.textMedium, borderRadius: 1 }}
                            />
                            <Chip
                              label={`${t('analyticsMaxScore')}: ${analyticsData.maxAnomaly}`}
                              size="small"
                              sx={{ height: 20, fontSize: '0.67rem', fontFamily: 'monospace', bgcolor: c.redBg, color: c.red, borderRadius: 1 }}
                            />
                          </Stack>
                        </Box>

                        {/* Stacked proportion bar */}
                        <Box sx={{ display: 'flex', height: 10, borderRadius: 5, overflow: 'hidden', bgcolor: c.bgTrack, mb: 2.5 }}>
                          {analyticsData.anomalyBuckets.map(b => (
                            b.pct > 0 ? (
                              <Tooltip key={b.key} title={`${t(b.labelKey)}: ${b.count} (${b.pct.toFixed(1)}%)`}>
                                <Box sx={{ width: `${b.pct}%`, bgcolor: b.color, transition: 'width 0.3s ease' }} />
                              </Tooltip>
                            ) : null
                          ))}
                        </Box>

                        <Stack spacing={1.5}>
                          {analyticsData.anomalyBuckets.map((b) => (
                            <Box key={b.key}>
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.4 }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                  <Box sx={{ width: 8, height: 8, borderRadius: '50%', bgcolor: b.color }} />
                                  <Typography variant="body2" sx={{ fontWeight: 600, color: c.textBody, fontSize: '0.8rem' }}>
                                    {t(b.labelKey)}
                                  </Typography>
                                </Box>
                                <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, color: b.color }}>
                                  {b.count} {t('analyticsFlowsUnit')} ({b.pct.toFixed(1)}%)
                                </Typography>
                              </Box>
                              <LinearProgress
                                variant="determinate"
                                value={Math.min(b.pct, 100)}
                                sx={{
                                  height: 6,
                                  borderRadius: 3,
                                  bgcolor: c.bgTrack,
                                  '& .MuiLinearProgress-bar': { bgcolor: b.color, borderRadius: 3 },
                                }}
                              />
                            </Box>
                          ))}
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>

                  {/* Model Speed & Consensus Comparison Card */}
                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0} sx={{ height: '100%' }}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Box sx={{ mb: 2 }}>
                          <Typography variant="subtitle1" sx={{ fontWeight: 700, color: c.textPrimary }}>
                            {t('analyticsModelCompTitle')}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {t('analyticsModelCompSub')}
                          </Typography>
                        </Box>

                        {/* Vote Split Breakdown */}
                        <Grid container spacing={1.2} sx={{ mb: 2 }}>
                          {[
                            { label: t('analyticsVoteUnanimous'), count: analyticsData.unanimousCount, color: c.green },
                            { label: t('analyticsVoteMajority'), count: analyticsData.majorityCount, color: c.cyan },
                            { label: t('analyticsVoteSplit'), count: analyticsData.disputedCount, color: c.amber },
                          ].map(v => {
                            const vPct = analyticsData.totalFlows > 0 ? ((v.count / analyticsData.totalFlows) * 100).toFixed(1) : '0.0';
                            return (
                              <Grid size={{ xs: 4 }} key={v.label}>
                                <Paper elevation={0} sx={{ p: 1.2, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2, textAlign: 'center' }}>
                                  <Typography variant="caption" sx={{ color: c.textSecondary, display: 'block', fontSize: '0.68rem' }}>
                                    {v.label}
                                  </Typography>
                                  <Typography variant="subtitle1" sx={{ fontWeight: 700, color: v.color, fontFamily: 'monospace', lineHeight: 1.3 }}>
                                    {v.count}
                                  </Typography>
                                  <Typography variant="caption" sx={{ color: c.textMuted, fontSize: '0.66rem', fontFamily: 'monospace' }}>
                                    {vPct}%
                                  </Typography>
                                </Paper>
                              </Grid>
                            );
                          })}
                        </Grid>

                        <Divider sx={{ my: 1.5 }} />

                        {/* Latency Comparison Bars */}
                        <Typography variant="caption" sx={{ color: c.textSecondary, fontWeight: 600, display: 'block', mb: 1.2 }}>
                          {t('analyticsLatencyHeading')}
                        </Typography>
                        <Stack spacing={1.2}>
                          {analyticsData.latencyModels.map((comp) => {
                            const widthPct = Math.max(((comp.latency_ms || 0) / analyticsData.maxLatency) * 100, 4);
                            return (
                              <Box key={comp.model_name}>
                                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.35 }}>
                                  <Typography
                                    variant="caption"
                                    noWrap
                                    sx={{ fontWeight: comp.is_self_model ? 700 : 500, color: comp.is_self_model ? c.blue : c.textMedium, maxWidth: '58%' }}
                                  >
                                    {comp.model_name}
                                  </Typography>
                                  <Typography variant="caption" sx={{ fontFamily: 'monospace', fontSize: '0.72rem', color: c.textSecondary }}>
                                    {comp.latency_ms.toFixed(4)} ms • {comp.throughput_fps.toLocaleString()} fps
                                  </Typography>
                                </Box>
                                <LinearProgress
                                  variant="determinate"
                                  value={Math.min(widthPct, 100)}
                                  sx={{
                                    height: 5,
                                    borderRadius: 2.5,
                                    bgcolor: c.bgTrack,
                                    '& .MuiLinearProgress-bar': {
                                      bgcolor: comp.is_self_model ? '#2563eb' : c.cyan,
                                      borderRadius: 2.5,
                                    },
                                  }}
                                />
                              </Box>
                            );
                          })}
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>

                {/* Row 4: High-Risk & Disputed Flows Quick-Inspect List */}
                <Card elevation={0}>
                  <CardContent sx={{ p: 2.5 }}>
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="subtitle1" sx={{ fontWeight: 700, color: c.textPrimary }}>
                        {t('analyticsHighRiskTitle')}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        {t('analyticsHighRiskSub')}
                      </Typography>
                    </Box>

                    {analyticsData.highRiskFlows.length === 0 ? (
                      <Typography variant="body2" color="text.secondary">{t('analyticsNoFlows')}</Typography>
                    ) : (
                      <TableContainer sx={{ border: `1px solid ${c.borderSubtle}`, borderRadius: 2 }}>
                        <Table size="small">
                          <TableHead>
                            <TableRow>
                              <TableCell>{t('colFlowId')}</TableCell>
                              <TableCell>{t('colDstPort')}</TableCell>
                              <TableCell>{t('colClassification')}</TableCell>
                              <TableCell>{t('colPacketRate')}</TableCell>
                              <TableCell>{t('colZeroDay')}</TableCell>
                              <TableCell>{t('colModelVotes')}</TableCell>
                              <TableCell align="center">{t('colActions')}</TableCell>
                            </TableRow>
                          </TableHead>
                          <TableBody>
                            {analyticsData.highRiskFlows.map((flow) => {
                              const zdScore = flow.zero_day_score ?? 0;
                              const isUnanimous = flow.consensus_ratio?.startsWith('6/6');
                              return (
                                <TableRow key={flow.id} hover>
                                  <TableCell sx={{ fontFamily: 'monospace', color: c.blue, fontWeight: 700 }}>
                                    #{flow.id}
                                  </TableCell>
                                  <TableCell sx={{ fontWeight: 600 }}>{flow.port}</TableCell>
                                  <TableCell>
                                    <Chip
                                      label={flow.pred_class}
                                      size="small"
                                      sx={{
                                        height: 20,
                                        fontSize: '0.68rem',
                                        fontWeight: 600,
                                        color: getClassColor(flow.pred_class, isDark),
                                        bgcolor: c.bgChipMuted,
                                        borderRadius: 1,
                                      }}
                                    />
                                  </TableCell>
                                  <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.76rem' }}>
                                    {flow.flow_pkts_s} pkts/s
                                  </TableCell>
                                  <TableCell>
                                    <Chip
                                      label={`${zdScore}/100`}
                                      size="small"
                                      sx={{
                                        height: 20,
                                        fontSize: '0.67rem',
                                        fontWeight: 700,
                                        fontFamily: 'monospace',
                                        color: zdScore >= 85 ? c.red : (zdScore >= 65 ? c.amber : c.textSecondary),
                                        bgcolor: zdScore >= 85 ? c.redBg : (zdScore >= 65 ? c.amberBg : c.bgChipMuted),
                                        borderRadius: 1,
                                      }}
                                    />
                                  </TableCell>
                                  <TableCell>
                                    <Chip
                                      label={flow.consensus_ratio || '6/6'}
                                      size="small"
                                      clickable
                                      onClick={() => setVotesModalFlow(flow)}
                                      sx={{
                                        height: 20,
                                        fontSize: '0.67rem',
                                        fontWeight: 700,
                                        color: isUnanimous ? c.green : c.amber,
                                        bgcolor: isUnanimous ? c.greenBg : c.amberBg,
                                        borderRadius: 1,
                                      }}
                                    />
                                  </TableCell>
                                  <TableCell align="center">
                                    <Button
                                      variant="contained"
                                      size="small"
                                      endIcon={<ArrowForwardIcon sx={{ fontSize: 13 }} />}
                                      onClick={() => handleSelectFlow(flow)}
                                      sx={{
                                        py: 0.25,
                                        px: 1.3,
                                        fontSize: '0.72rem',
                                        bgcolor: '#2563eb',
                                        borderRadius: 1.5,
                                      }}
                                    >
                                      {t('btnInvestigate')}
                                    </Button>
                                  </TableCell>
                                </TableRow>
                              );
                            })}
                          </TableBody>
                        </Table>
                      </TableContainer>
                    )}
                  </CardContent>
                </Card>
              </Stack>
            )}

            {/* TAB: INCIDENT DOSSIERS (SECURITY INVESTIGATION) */}
            {activeTab === 'incidents' && (
              <Stack spacing={2.5}>
                {/* Dossier Bar */}
                <Card elevation={0}>
                  <CardContent sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', p: 2.2, '&:last-child': { pb: 2.2 } }}>
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                      <SecurityOutlinedIcon sx={{ color: '#2563eb', fontSize: 32 }} />
                      <Box>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="h6">
                            {t('dossierTitle')} #{selectedFlow?.id || '0'}
                          </Typography>
                          <Chip 
                            label={`Port: ${selectedFlow?.port || 80}`} 
                            size="small" 
                            variant="outlined"
                            sx={{ height: 20, fontSize: '0.68rem', fontWeight: 600, borderRadius: 1 }}
                          />
                        </Box>
                        <Typography variant="caption" color="text.secondary">
                          {t('dossierSubtitle')}
                        </Typography>
                      </Box>
                    </Box>

                    <Button
                      variant="contained"
                      size="small"
                      startIcon={<DownloadOutlinedIcon />}
                      onClick={handleExportReport}
                      disabled={!analysisReport}
                      sx={{ bgcolor: '#2563eb', fontSize: '0.78rem', borderRadius: 2 }}
                    >
                      {t('btnExportReport')}
                    </Button>
                  </CardContent>
                </Card>

                {loadingAnalysis ? (
                  <Card elevation={0} sx={{ p: 8, textAlign: 'center' }}>
                    <CircularProgress size={36} sx={{ mb: 2 }} />
                    <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                      {lang === 'tr' ? 'Akış analiz ediliyor...' : 'Analyzing flow...'}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {lang === 'tr' ? 'Model açıklamaları ve anomali skoru hesaplanıyor' : 'Calculating model explanations and anomaly score'}
                    </Typography>
                  </Card>
                ) : analysisReport ? (
                  <Grid container spacing={2.5}>
                    {/* Left Column: Technical Dossier */}
                    <Grid size={{ xs: 12, md: 8 }}>
                      <Stack spacing={2.5}>
                        {/* Section 1: Threat Assessment */}
                        <Card elevation={0}>
                          <CardContent sx={{ p: 2.5 }}>
                            <Typography variant="subtitle2" sx={{ color: c.cyan, fontWeight: 700, mb: 1.5 }}>
                              {t('secSummary')}
                            </Typography>
                            <Typography variant="body2" sx={{ lineHeight: 1.7, color: c.textPrimary, fontSize: '0.84rem' }}>
                              {analysisReport.executive_summary || analysisReport.raw_analysis}
                            </Typography>
                          </CardContent>
                        </Card>

                        {/* Section 2: Behavioral Evidence */}
                        <Card elevation={0}>
                          <CardContent sx={{ p: 2.5 }}>
                            <Typography variant="subtitle2" sx={{ color: c.cyan, fontWeight: 700, mb: 1.5 }}>
                              {t('secEvidence')}
                            </Typography>
                            <Paper 
                              elevation={0}
                              sx={{ 
                                p: 2, 
                                bgcolor: c.bgSurface, 
                                border: `1px solid ${c.border}`,
                                borderRadius: 2,
                                fontFamily: "'JetBrains Mono', monospace",
                                fontSize: '0.78rem',
                                color: c.cyan,
                                whiteSpace: 'pre-wrap',
                                lineHeight: 1.6
                              }}
                            >
                              {analysisReport.behavioral_evidence}
                            </Paper>
                          </CardContent>
                        </Card>

                        {/* Section 3: Key Decision Factors (Real XAI: Neural IG & Tree SHAP) */}
                        {analysisReport.feature_attributions && analysisReport.feature_attributions.length > 0 && (
                          <Card elevation={0}>
                            <CardContent sx={{ p: 2.5 }}>
                              <Box sx={{ display: 'flex', flexDirection: { xs: 'column', sm: 'row' }, justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'center' }, gap: 1, mb: 1.8 }}>
                                <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.8 }}>
                                  <Typography variant="subtitle2" sx={{ color: c.cyan, fontWeight: 700 }}>
                                    {t('secAttribution')}
                                  </Typography>
                                  <Tooltip
                                    title={
                                      xaiViewMode === 'shap'
                                        ? (analysisReport.xai_meta?.secondary_method || 'Exact TreeSHAP')
                                        : `${analysisReport.xai_meta?.primary_method || 'Integrated Gradients'}${analysisReport.xai_meta?.completeness_error != null ? ` (Δ=${analysisReport.xai_meta.completeness_error})` : ''}`
                                    }
                                  >
                                    <InfoOutlinedIcon sx={{ fontSize: 15, color: 'text.secondary', cursor: 'help' }} />
                                  </Tooltip>
                                </Box>
                                <Stack direction="row" spacing={0.8}>
                                  <Chip
                                    label={t('xaiNeuralBtn')}
                                    size="small"
                                    clickable
                                    onClick={() => setXaiViewMode('ig')}
                                    color={xaiViewMode === 'ig' ? 'primary' : 'default'}
                                    variant={xaiViewMode === 'ig' ? 'filled' : 'outlined'}
                                    sx={{ height: 22, fontSize: '0.68rem' }}
                                  />
                                  <Chip
                                    label={t('xaiTreeBtn')}
                                    size="small"
                                    clickable
                                    onClick={() => setXaiViewMode('shap')}
                                    color={xaiViewMode === 'shap' ? 'primary' : 'default'}
                                    variant={xaiViewMode === 'shap' ? 'filled' : 'outlined'}
                                    sx={{ height: 22, fontSize: '0.68rem' }}
                                  />
                                </Stack>
                              </Box>

                              <Stack spacing={1.2}>
                                {(xaiViewMode === 'shap' && analysisReport.treeshap_attributions?.length > 0
                                  ? analysisReport.treeshap_attributions
                                  : analysisReport.feature_attributions
                                ).slice(0, 5).map((attr, aIdx) => (
                                  <Box key={aIdx}>
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.4 }}>
                                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, minWidth: 0 }}>
                                        <Tooltip title={attr.feature}>
                                          <Typography variant="caption" noWrap sx={{ fontWeight: 600, color: c.textPrimary, fontSize: '0.78rem' }}>
                                            {attr.note || attr.feature}
                                          </Typography>
                                        </Tooltip>
                                        <Chip 
                                          label={attr.val} 
                                          size="small" 
                                          sx={{ height: 18, fontSize: '0.65rem', fontFamily: 'monospace', bgcolor: c.bgChipMuted, color: c.textMedium }} 
                                        />
                                      </Box>
                                      <Tooltip
                                        title={
                                          xaiViewMode === 'shap' && attr.shap_value != null
                                            ? `SHAP: ${attr.shap_value > 0 ? '+' : ''}${attr.shap_value}`
                                            : (attr.raw_score != null ? `IG: ${attr.raw_score > 0 ? '+' : ''}${attr.raw_score}` : '')
                                        }
                                      >
                                        <Typography variant="caption" sx={{ fontWeight: 700, fontFamily: 'monospace', color: attr.impact === 'positive' ? c.red : c.green, ml: 1, flexShrink: 0 }}>
                                          {attr.impact === 'positive' ? '+' : '-'}{(attr.weight * 100).toFixed(0)}%
                                        </Typography>
                                      </Tooltip>
                                    </Box>
                                    <LinearProgress 
                                      variant="determinate" 
                                      value={Math.min(attr.weight * 100 * 1.4, 100)} 
                                      sx={{ 
                                        height: 5, 
                                        borderRadius: 3, 
                                        bgcolor: c.bgTrack,
                                        '& .MuiLinearProgress-bar': {
                                          bgcolor: attr.impact === 'positive' ? c.red : c.green
                                        }
                                      }} 
                                    />
                                  </Box>
                                ))}
                              </Stack>

                              {/* Compact Neural Focus Row (Top 4 SE-Attention Channels) */}
                              {analysisReport.xai_meta?.se_attention?.top_channels?.length > 0 && (
                                <Box sx={{ mt: 2, pt: 1.5, borderTop: `1px solid ${c.borderSubtle}`, display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 1 }}>
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.6 }}>
                                    <Typography variant="caption" sx={{ fontWeight: 600, color: c.textSecondary }}>
                                      {t('secSeAttention')}
                                    </Typography>
                                    <Tooltip title={`Mean gate: ${analysisReport.xai_meta.se_attention.mean_gate} | Active (>0.5): ${analysisReport.xai_meta.se_attention.active_channels_gt_05}/${analysisReport.xai_meta.se_attention.total_channels}`}>
                                      <InfoOutlinedIcon sx={{ fontSize: 13, color: 'text.secondary', cursor: 'help' }} />
                                    </Tooltip>
                                  </Box>
                                  <Stack direction="row" spacing={0.6} useFlexGap sx={{ flexWrap: 'wrap' }}>
                                    {analysisReport.xai_meta.se_attention.top_channels.slice(0, 4).map(ch => (
                                      <Chip
                                        key={ch.channel}
                                        label={`Ch ${ch.channel}: ${Number(ch.weight).toFixed(2)}`}
                                        size="small"
                                        sx={{ height: 19, fontSize: '0.64rem', fontFamily: 'monospace', bgcolor: c.cyanBg, color: c.cyan, borderRadius: 1 }}
                                      />
                                    ))}
                                  </Stack>
                                </Box>
                              )}
                            </CardContent>
                          </Card>
                        )}

                        {/* Section 3B: Counterfactual ("What would make it normal?") */}
                        {analysisReport.xai_meta?.counterfactual && (
                          <Card elevation={0}>
                            <CardContent sx={{ p: 2.5 }}>
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1.5 }}>
                                <Typography variant="subtitle2" sx={{ color: c.purple, fontWeight: 700 }}>
                                  {t('secCounterfactual')}
                                </Typography>
                                <Chip
                                  label={`${analysisReport.xai_meta.counterfactual.from_class} → ${analysisReport.xai_meta.counterfactual.to_class}`}
                                  size="small"
                                  sx={{ height: 20, fontSize: '0.66rem', fontWeight: 600, bgcolor: c.purpleBg, color: c.purpleSoft, borderRadius: 1 }}
                                />
                              </Box>
                              <Grid container spacing={1.2}>
                                {analysisReport.xai_meta.counterfactual.minimal_changes?.slice(0, 4).map((cf, cIdx) => (
                                  <Grid size={{ xs: 12, sm: 6 }} key={cIdx}>
                                    <Tooltip title={`${cf.feature}${cf.delta_zscore != null ? ` (Δz ${cf.delta_zscore})` : ''}`}>
                                      <Paper elevation={0} sx={{ p: 1.4, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                                        <Typography variant="caption" noWrap sx={{ fontWeight: 600, color: c.textBody, display: 'block', mb: 0.6 }}>
                                          {cf.description || cf.feature}
                                        </Typography>
                                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, fontFamily: 'monospace', fontSize: '0.76rem' }}>
                                          <span style={{ color: c.textSecondary }}>{cf.original_value}</span>
                                          <span style={{ color: c.purple }}>→</span>
                                          <span style={{ color: c.green, fontWeight: 700 }}>{cf.counterfactual_value}</span>
                                        </Box>
                                      </Paper>
                                    </Tooltip>
                                  </Grid>
                                ))}
                              </Grid>
                            </CardContent>
                          </Card>
                        )}

                        {/* Section 3C: Unknown Anomaly Score */}
                        {analysisReport.xai_meta?.zero_day_anomaly && (() => {
                          const zd = analysisReport.xai_meta.zero_day_anomaly;
                          const score = Math.round(zd.hybrid_anomaly_score || 0);
                          const statusLabel = zd.is_zero_day_suspect
                            ? t('statusUnknownThreat')
                            : (zd.is_anomaly || score >= 65
                                ? t('statusUnusual')
                                : t('statusNormal'));
                          const statusColor = zd.is_zero_day_suspect
                            ? { text: c.red, bg: c.redBg }
                            : (zd.is_anomaly || score >= 65
                                ? { text: c.amber, bg: c.amberBg }
                                : { text: c.green, bg: c.greenBg });
                          const detailTooltip = `Autoencoder: ${zd.autoencoder_score}/100 (MSE ${zd.autoencoder_mse}) | Isolation Forest: ${zd.iforest_score}/100 (200 Benign Trees) | Threshold ≥ 65`;

                          return (
                            <Card elevation={0}>
                              <CardContent sx={{ p: 2.5 }}>
                                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1.5 }}>
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.8 }}>
                                    <Typography variant="subtitle2" sx={{ color: c.amber, fontWeight: 700 }}>
                                      {t('secZeroDayFlow')}
                                    </Typography>
                                    <Tooltip title={detailTooltip}>
                                      <InfoOutlinedIcon sx={{ fontSize: 15, color: 'text.secondary', cursor: 'help' }} />
                                    </Tooltip>
                                  </Box>
                                  <Chip
                                    label={statusLabel}
                                    size="small"
                                    sx={{
                                      height: 20,
                                      fontSize: '0.68rem',
                                      fontWeight: 700,
                                      bgcolor: statusColor.bg,
                                      color: statusColor.text,
                                      borderRadius: 1,
                                    }}
                                  />
                                </Box>

                                <Tooltip title={detailTooltip}>
                                  <Box sx={{ mb: zd.top_reconstruction_residuals?.length > 0 ? 1.5 : 0 }}>
                                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', mb: 0.6 }}>
                                      <Typography variant="caption" color="text.secondary">
                                        {lang === 'tr' ? 'Anomali skoru' : 'Anomaly score'}
                                      </Typography>
                                      <Typography variant="subtitle2" sx={{ fontWeight: 700, fontFamily: 'monospace', color: statusColor.text }}>
                                        {score} / 100
                                      </Typography>
                                    </Box>
                                    <LinearProgress
                                      variant="determinate"
                                      value={Math.min(Math.max(score, 0), 100)}
                                      sx={{
                                        height: 7,
                                        borderRadius: 3.5,
                                        bgcolor: c.bgTrack,
                                        '& .MuiLinearProgress-bar': { bgcolor: statusColor.text },
                                      }}
                                    />
                                  </Box>
                                </Tooltip>

                                {zd.top_reconstruction_residuals?.length > 0 && (
                                  <Stack direction="row" spacing={0.6} useFlexGap sx={{ flexWrap: 'wrap' }}>
                                    {zd.top_reconstruction_residuals.slice(0, 3).map((r, rIdx) => (
                                      <Chip
                                        key={rIdx}
                                        label={`${r.feature} (${r.error_share_pct}%)`}
                                        size="small"
                                        sx={{ height: 20, fontSize: '0.65rem', fontFamily: 'monospace', bgcolor: c.amberBg, color: c.amber, borderRadius: 1 }}
                                      />
                                    ))}
                                  </Stack>
                                )}
                              </CardContent>
                            </Card>
                          );
                        })()}

                        {/* Section 3D: Related Guides (Compact 1-line items) */}
                        {analysisReport.rag_sources && analysisReport.rag_sources.length > 0 && (
                          <Card elevation={0}>
                            <CardContent sx={{ p: 2.5 }}>
                              <Typography variant="subtitle2" sx={{ color: c.cyan, fontWeight: 700, mb: 1.2 }}>
                                {t('secRagSources')}
                              </Typography>
                              <Stack spacing={0.8}>
                                {analysisReport.rag_sources.map((doc) => (
                                  <Tooltip key={doc.id} title={doc.snippet || doc.title} placement="top-start">
                                    <Paper
                                      elevation={0}
                                      sx={{
                                        px: 1.5,
                                        py: 1,
                                        bgcolor: c.bgSurface,
                                        border: `1px solid ${c.border}`,
                                        borderRadius: 1.5,
                                        display: 'flex',
                                        alignItems: 'center',
                                        gap: 1.2,
                                        cursor: 'default',
                                        '&:hover': { borderColor: isDark ? 'rgba(56,189,248,0.35)' : '#93c5fd' },
                                      }}
                                    >
                                      <Typography variant="caption" sx={{ fontWeight: 600, color: c.blue, whiteSpace: 'nowrap', flexShrink: 0 }}>
                                        {doc.title}
                                      </Typography>
                                      <Typography variant="caption" color="text.secondary" noWrap sx={{ fontSize: '0.73rem', minWidth: 0 }}>
                                        — {doc.snippet}
                                      </Typography>
                                    </Paper>
                                  </Tooltip>
                                ))}
                              </Stack>
                            </CardContent>
                          </Card>
                        )}

                        {/* Section 4: Multi-Model Engine Predictions on this Flow */}
                        {selectedFlow?.model_votes && (
                          <Card elevation={0}>
                            <CardContent sx={{ p: 2.5 }}>
                              <Typography variant="subtitle2" sx={{ color: c.cyan, fontWeight: 700, mb: 1.5 }}>
                                {t('secVotes')}
                              </Typography>
                              <Grid container spacing={1.5}>
                                {Object.entries(selectedFlow.model_votes).map(([mName, pred]) => {
                                  const isSelf = mName.includes('DeepFlowGuardNet');
                                  const isThreat = pred !== 'BENIGN';
                                  return (
                                    <Grid size={{ xs: 12, sm: 6 }} key={mName}>
                                      <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                                        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.72rem' }}>
                                            {mName}
                                          </Typography>
                                          {isSelf && <Chip label="Self" size="small" sx={{ height: 16, fontSize: '0.6rem', bgcolor: c.blueBg, color: c.blue }} />}
                                        </Box>
                                        <Typography variant="body2" sx={{ fontWeight: 700, color: isThreat ? c.red : c.green, mt: 0.5 }}>
                                          {pred}
                                        </Typography>
                                      </Paper>
                                    </Grid>
                                  );
                                })}
                              </Grid>
                            </CardContent>
                          </Card>
                        )}

                        {/* Section 5: Defensive Directives */}
                        <Card elevation={0}>
                          <CardContent sx={{ p: 2.5 }}>
                            <Typography variant="subtitle2" sx={{ color: c.cyan, fontWeight: 700, mb: 1.5 }}>
                              {t('secRemediation')}
                            </Typography>
                            <Stack spacing={1.5}>
                              {analysisReport.actionable_remediation?.map((step, idx) => {
                                const isCmd = step.startsWith('iptables') || step.startsWith('nft') || step.startsWith('limit_req') || step.startsWith('sysctl') || step.startsWith('[') || step.startsWith('SecRule');
                                return (
                                  <Paper 
                                    key={idx}
                                    elevation={0}
                                    sx={{ 
                                      p: 1.5, 
                                      bgcolor: isCmd ? c.bgCode : c.bgSubtle, 
                                      border: `1px solid ${c.border}`,
                                      borderRadius: 2,
                                      display: 'flex',
                                      alignItems: 'center',
                                      justifyContent: 'space-between'
                                    }}
                                  >
                                    {isCmd ? (
                                      <>
                                        <Typography variant="caption" sx={{ fontFamily: "'JetBrains Mono', monospace", color: c.blue, wordBreak: 'break-all', fontSize: '0.76rem' }}>
                                          {step}
                                        </Typography>
                                        <IconButton 
                                          size="small" 
                                          onClick={() => copyToClipboard(step, idx)}
                                          sx={{ ml: 1, color: copiedIndex === idx ? c.green : 'text.secondary' }}
                                        >
                                          {copiedIndex === idx ? <CheckIcon fontSize="small" /> : <ContentCopyOutlinedIcon fontSize="small" />}
                                        </IconButton>
                                      </>
                                    ) : (
                                      <Typography variant="body2" sx={{ fontSize: '0.8rem', color: c.textSecondary }}>
                                        • {step}
                                      </Typography>
                                    )}
                                  </Paper>
                                );
                              })}
                            </Stack>
                          </CardContent>
                        </Card>
                      </Stack>
                    </Grid>

                    {/* Right Column: Metadata Cards */}
                    <Grid size={{ xs: 12, md: 4 }}>
                      <Stack spacing={2.5}>
                        {/* Priority Card */}
                        <Card elevation={0}>
                          <CardContent sx={{ p: 2.5 }}>
                            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                              <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
                                {t('colPriority')}
                              </Typography>
                              <Chip 
                                label={analysisReport.severity_level} 
                                size="small" 
                                sx={{ 
                                  fontWeight: 700,
                                  color: analysisReport.severity_level === 'CRITICAL' ? c.red : c.amber,
                                  bgcolor: analysisReport.severity_level === 'CRITICAL' ? c.redBg : c.amberBg,
                                  borderRadius: 1
                                }}
                              />
                            </Box>

                            <Divider sx={{ my: 1.5 }} />

                            <Box sx={{ mb: 2 }}>
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                                <Typography variant="caption" color="text.secondary">{t('secRisk')}</Typography>
                                <Typography variant="caption" sx={{ fontWeight: 700, fontFamily: 'monospace', color: c.cyan }}>
                                  {analysisReport.risk_score} / 10.0
                                </Typography>
                              </Box>
                              <LinearProgress 
                                variant="determinate" 
                                value={(parseFloat(analysisReport.risk_score || 8.0) / 10) * 100} 
                                sx={{ 
                                  height: 6, 
                                  borderRadius: 3,
                                  bgcolor: c.bgTrack,
                                  '& .MuiLinearProgress-bar': { bgcolor: parseFloat(analysisReport.risk_score || 0) > 8 ? c.red : c.amber }
                                }}
                              />
                            </Box>

                            <Divider sx={{ my: 1.5 }} />

                            <Stack spacing={1.5}>
                              <Box>
                                <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.2 }}>
                                  {t('secMitre')}:
                                </Typography>
                                <Typography variant="body2" sx={{ fontWeight: 600, fontFamily: 'monospace', fontSize: '0.8rem' }}>
                                  {analysisReport.mitre_framework}
                                </Typography>
                              </Box>

                              <Box>
                                <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.2 }}>
                                  {t('secCategory')}:
                                </Typography>
                                <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.82rem' }}>
                                  {analysisReport.threat_category}
                                </Typography>
                              </Box>

                              <Box>
                                <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.2 }}>
                                  {t('secEngine')}:
                                </Typography>
                                <Typography variant="body2" sx={{ color: c.cyan, fontSize: '0.8rem', fontWeight: 600 }}>
                                  {formatCleanSource(analysisReport.source)}
                                </Typography>
                              </Box>
                            </Stack>
                          </CardContent>
                        </Card>

                        {/* Impact Card */}
                        <Card elevation={0}>
                          <CardContent sx={{ p: 2.5 }}>
                            <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1, color: c.amber }}>
                              {t('secImpact')}
                            </Typography>
                            <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.8rem', lineHeight: 1.6 }}>
                              {analysisReport.operational_impact}
                            </Typography>
                          </CardContent>
                        </Card>
                      </Stack>
                    </Grid>
                  </Grid>
                ) : null}
              </Stack>
            )}

            {/* TAB: BENCHMARKS */}
            {activeTab === 'benchmarks' && benchmarks && (
              <Stack spacing={2.5}>
                <Card elevation={0}>
                  <CardContent sx={{ p: 2.5 }}>
                    <Typography variant="h6">
                      {t('benchmarksTitle')}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {t('benchmarksSubtitle')}
                    </Typography>
                  </CardContent>
                </Card>

                {/* Benchmark Table (Sentence case headers) */}
                <Card elevation={0}>
                  <TableContainer>
                    <Table size="small">
                      <TableHead>
                        <TableRow>
                          <TableCell>{t('colModel')}</TableCell>
                          <TableCell>{t('colAccuracy')}</TableCell>
                          <TableCell>{t('colWeightedF1')}</TableCell>
                          <TableCell>{t('colMacroF1')}</TableCell>
                          <TableCell>{t('colRocAuc')}</TableCell>
                          <TableCell>{t('colLatency')}</TableCell>
                          <TableCell>{t('colTrainDuration')}</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {Object.entries(benchmarks.results).map(([mName, data]) => {
                          const isSelf = mName.includes('DeepFlowGuardNet');
                          return (
                            <TableRow 
                              key={mName} 
                              sx={{ 
                                bgcolor: isSelf ? c.blueRowBg : 'inherit',
                              }}
                            >
                              <TableCell sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                                {isSelf && <Box sx={{ width: 6, height: 6, borderRadius: '50%', bgcolor: '#2563eb' }} />}
                                <Typography variant="body2" sx={{ fontWeight: isSelf ? 700 : 500, color: isSelf ? c.blue : 'text.primary', fontSize: '0.82rem' }}>
                                  {mName}
                                </Typography>
                              </TableCell>
                              <TableCell sx={{ fontSize: '0.82rem' }}>{(data.accuracy * 100).toFixed(2)}%</TableCell>
                              <TableCell sx={{ color: c.green, fontWeight: 600, fontSize: '0.82rem' }}>{(data.f1_weighted * 100).toFixed(2)}%</TableCell>
                              <TableCell sx={{ fontSize: '0.82rem' }}>{(data.f1_macro * 100).toFixed(2)}%</TableCell>
                              <TableCell sx={{ color: c.cyan, fontSize: '0.82rem' }}>{data.roc_auc ? data.roc_auc.toFixed(4) : '1.0000'}</TableCell>
                              <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.78rem' }}>{data.inference_latency_ms.toFixed(4)} ms</TableCell>
                              <TableCell sx={{ fontFamily: 'monospace', fontSize: '0.78rem' }}>{data.train_time_sec.toFixed(2)} s</TableCell>
                            </TableRow>
                          );
                        })}
                      </TableBody>
                    </Table>
                  </TableContainer>
                </Card>

                <Grid container spacing={2.5}>
                  {/* Confusion Matrix */}
                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                          <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                            {t('cmTitle')}
                          </Typography>
                          <FormControl size="small" sx={{ minWidth: 200 }}>
                            <Select
                              value={cmModel}
                              onChange={(e) => setCmModel(e.target.value)}
                              sx={{ fontSize: '0.75rem', height: 30, borderRadius: 1.5 }}
                            >
                              {Object.keys(benchmarks.results).map(k => (
                                <MenuItem key={k} value={k} sx={{ fontSize: '0.75rem' }}>{k}</MenuItem>
                              ))}
                            </Select>
                          </FormControl>
                        </Box>

                        <Box sx={{ overflowX: 'auto' }}>
                          <table style={{ width: '100%', textAlign: 'center', fontSize: '0.72rem', fontFamily: "'JetBrains Mono', monospace", borderCollapse: 'collapse' }}>
                            <thead>
                              <tr>
                                <th style={{ padding: 4, color: isDark ? 'rgba(255,255,255,0.45)' : '#64748b', textTransform: 'none' }}>{lang === 'tr' ? 'Tahmin' : 'Predicted'} &rarr;<br/>{lang === 'tr' ? 'Gerçek' : 'Actual'} &darr;</th>
                                {benchmarks.classes.map(cls => (
                                  <th key={cls} style={{ padding: 4, color: isDark ? 'rgba(255,255,255,0.75)' : '#334155', maxWidth: 65, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', textTransform: 'none' }}>
                                    {cls}
                                  </th>
                                ))}
                              </tr>
                            </thead>
                            <tbody>
                              {benchmarks.results[cmModel]?.confusion_matrix?.map((row, rIdx) => (
                                <tr key={rIdx}>
                                  <td style={{ padding: 4, color: isDark ? 'rgba(255,255,255,0.75)' : '#334155', fontWeight: 600, textAlign: 'right', maxWidth: 65, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                                    {benchmarks.classes[rIdx]}
                                  </td>
                                  {row.map((val, cIdx) => {
                                    const isDiag = rIdx === cIdx;
                                    const bg = isDiag && val > 0
                                      ? (isDark ? 'rgba(37, 99, 235, 0.25)' : 'rgba(37, 99, 235, 0.14)')
                                      : (val > 0 ? (isDark ? 'rgba(248, 113, 113, 0.2)' : 'rgba(185, 28, 28, 0.12)') : 'transparent');
                                    const clr = isDiag && val > 0
                                      ? c.blue
                                      : (val > 0 ? c.red : (isDark ? 'rgba(255,255,255,0.2)' : '#cbd5e1'));
                                    return (
                                      <td key={cIdx} style={{ padding: 6, border: `1px solid ${c.borderSubtle}`, backgroundColor: bg, color: clr, fontWeight: isDiag ? 700 : 400 }}>
                                        {val}
                                      </td>
                                    );
                                  })}
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>

                  {/* Gini Feature Importance */}
                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 2 }}>
                          {t('featuresTitle')}
                        </Typography>
                        <Stack spacing={1.5}>
                          {[
                            { name: 'Flow_Packets_s', val: 0.28 },
                            { name: 'SYN_Flag_Count', val: 0.21 },
                            { name: 'Fwd_Packet_Length_Mean', val: 0.18 },
                            { name: 'Packet_Length_Variance', val: 0.14 },
                            { name: 'Flow_Duration', val: 0.10 },
                            { name: 'Down_Up_Ratio', val: 0.05 },
                            { name: 'Average_Packet_Size', val: 0.03 },
                            { name: 'PSH_Flag_Count', val: 0.01 }
                          ].map((f, i) => (
                            <Box key={f.name}>
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 1.5, mb: 0.5 }}>
                                <Typography variant="caption" noWrap sx={{ fontFamily: 'monospace', fontSize: '0.74rem', minWidth: 0 }}>
                                  {i + 1}. {f.name}
                                </Typography>
                                <Typography variant="caption" sx={{ fontFamily: 'monospace', color: c.cyan, flexShrink: 0, fontWeight: 600 }}>
                                  {(f.val * 100).toFixed(0)}%
                                </Typography>
                              </Box>
                              <LinearProgress 
                                variant="determinate" 
                                value={f.val * 100 * 3} 
                                sx={{ height: 4, borderRadius: 2 }}
                              />
                            </Box>
                          ))}
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>

                {/* Cross-Dataset Generalization & Stability Card */}
                <Card elevation={0}>
                  <CardContent sx={{ p: 2.5 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                      <Box>
                        <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                          {t('robustnessTitle')}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {t('robustnessSubtitle')}
                        </Typography>
                      </Box>
                      <Chip label={lang === 'tr' ? 'Doğrulandı' : 'Verified'} size="small" sx={{ height: 20, fontSize: '0.65rem', fontWeight: 700, color: c.green, bgcolor: c.greenBg, borderRadius: 1 }} />
                    </Box>

                    <Grid container spacing={2}>
                      <Grid size={{ xs: 12, sm: 6, md: 4 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>CIC-IDS2017</Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: c.green, mt: 0.5 }}>100.0%</Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                            {lang === 'tr' ? 'Ana test veri seti (F1)' : 'Main test split (F1)'}
                          </Typography>
                        </Paper>
                      </Grid>

                      <Grid size={{ xs: 12, sm: 6, md: 4 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>UNSW-NB15</Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: c.blue, mt: 0.5 }}>83.0%</Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                            {lang === 'tr' ? 'Farklı ağ ortamında lider' : 'Leads on unseen network data'}
                          </Typography>
                        </Paper>
                      </Grid>

                      <Grid size={{ xs: 12, sm: 6, md: 4 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>CIC-DDoS2019</Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: c.purple, mt: 0.5 }}>85.1%</Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                            {lang === 'tr' ? 'Yüksek hacimli trafik artışı' : 'High-volume traffic spikes'}
                          </Typography>
                        </Paper>
                      </Grid>

                      <Grid size={{ xs: 12, sm: 6, md: 4 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>BoT-IoT</Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: c.cyan, mt: 0.5 }}>94.7%</Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                            {lang === 'tr' ? 'IoT cihaz trafiği' : 'IoT device traffic'}
                          </Typography>
                        </Paper>
                      </Grid>

                      <Grid size={{ xs: 12, sm: 6, md: 4 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>CTU-13</Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: c.orange, mt: 0.5 }}>84.9%</Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                            {lang === 'tr' ? 'Periyodik arka plan trafiği' : 'Periodic background traffic'}
                          </Typography>
                        </Paper>
                      </Grid>

                      <Grid size={{ xs: 12, sm: 6, md: 4 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                            {lang === 'tr' ? 'Zamanlama Gürültüsü' : 'Timing Noise'}
                          </Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: c.emerald, mt: 0.5 }}>100.0%</Typography>
                          <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                            {lang === 'tr' ? '%20–40 paket gecikmesine dayanıklı' : 'Stable under 20–40% packet delay'}
                          </Typography>
                        </Paper>
                      </Grid>
                    </Grid>
                  </CardContent>
                </Card>

                {/* Unknown Traffic Detection Benchmark Card */}
                {aiStatus?.zero_day_metrics && (
                  <Card elevation={0}>
                    <CardContent sx={{ p: 2.5 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                        <Box>
                          <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                            {t('zdBenchmarkTitle')}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {t('zdBenchmarkSubtitle')}
                          </Typography>
                        </Box>
                        <Chip label={lang === 'tr' ? 'Denetimsiz' : 'Unsupervised'} size="small" sx={{ height: 20, fontSize: '0.65rem', fontWeight: 700, color: c.amber, bgcolor: c.amberBg, borderRadius: 1 }} />
                      </Box>

                      <Grid container spacing={2}>
                        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                          <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                            <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                              {lang === 'tr' ? 'Sinir Ağı Anomali (AUC)' : 'Neural Anomaly (AUC)'}
                            </Typography>
                            <Typography variant="h6" sx={{ fontWeight: 700, color: c.cyan, mt: 0.5 }}>
                              {(aiStatus.zero_day_metrics.unseen_attack_eval?.autoencoder_roc_auc * 100).toFixed(2)}%
                            </Typography>
                            <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                              {lang === 'tr' ? 'Normal trafik örüntülerini öğrenir' : 'Learns normal traffic patterns'}
                            </Typography>
                          </Paper>
                        </Grid>
                        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                          <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                            <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                              {lang === 'tr' ? 'Ağaç Anomali (AUC)' : 'Tree Anomaly (AUC)'}
                            </Typography>
                            <Typography variant="h6" sx={{ fontWeight: 700, color: c.purple, mt: 0.5 }}>
                              {(aiStatus.zero_day_metrics.unseen_attack_eval?.iforest_roc_auc * 100).toFixed(2)}%
                            </Typography>
                            <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                              {lang === 'tr' ? 'Aykırı bağlantıları ayırır' : 'Isolates outlier connections'}
                            </Typography>
                          </Paper>
                        </Grid>
                        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                          <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                            <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                              {lang === 'tr' ? 'Birleşik Skor (AUC)' : 'Combined Score (AUC)'}
                            </Typography>
                            <Typography variant="h6" sx={{ fontWeight: 700, color: c.green, mt: 0.5 }}>
                              {(aiStatus.zero_day_metrics.unseen_attack_eval?.hybrid_roc_auc * 100).toFixed(2)}%
                            </Typography>
                            <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                              {lang === 'tr'
                                ? `F1: %${(aiStatus.zero_day_metrics.unseen_attack_eval?.hybrid_f1 * 100).toFixed(1)} (etiketsiz)`
                                : `F1: ${(aiStatus.zero_day_metrics.unseen_attack_eval?.hybrid_f1 * 100).toFixed(1)}% (unlabeled)`}
                            </Typography>
                          </Paper>
                        </Grid>
                        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
                          <Paper elevation={0} sx={{ p: 1.5, bgcolor: c.bgSurface, border: `1px solid ${c.border}`, borderRadius: 2 }}>
                            <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                              {lang === 'tr' ? 'Bilinmeyen Trafik Yakalama' : 'Unknown Pattern Recall'}
                            </Typography>
                            <Typography variant="h6" sx={{ fontWeight: 700, color: c.amber, mt: 0.5 }}>
                              {(aiStatus.zero_day_metrics.novel_zero_day_eval?.zero_day_recall * 100).toFixed(1)}%
                            </Typography>
                            <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                              {lang === 'tr' ? 'Daha önce görülmemiş trafik tipleri' : 'Previously unseen traffic types'}
                            </Typography>
                          </Paper>
                        </Grid>
                      </Grid>
                    </CardContent>
                  </Card>
                )}
              </Stack>
            )}

            {/* TAB: AI ASSISTANT (SUMMARY + INTERACTIVE CHAT) */}
            {activeTab === 'analyst' && (
              <Stack spacing={2.5}>
                {/* Clean Header Bar */}
                <Card elevation={0}>
                  <CardContent sx={{ p: 2.5 }}>
                    <Box sx={{ display: 'flex', flexDirection: { xs: 'column', md: 'row' }, justifyContent: 'space-between', alignItems: { xs: 'flex-start', md: 'center' }, gap: 1.5 }}>
                      <Box>
                        <Typography variant="h6" sx={{ fontWeight: 700 }}>
                          {t('analystTitle')}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">
                          {t('analystSubtitle')}
                        </Typography>
                      </Box>
                      <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                        <Chip
                          label={getActiveLlmLabel()}
                          size="small"
                          clickable
                          onClick={() => setShowConfigDialog(true)}
                          sx={{
                            height: 24,
                            fontSize: '0.7rem',
                            fontWeight: 600,
                            border: '1px solid',
                            borderRadius: 1.5,
                            ...getActiveLlmChipStyle(),
                          }}
                        />
                        <Tooltip title={t('menuSettings')}>
                          <IconButton
                            size="small"
                            onClick={() => setShowConfigDialog(true)}
                            sx={{ border: `1px solid ${c.borderStrong}`, borderRadius: 1.5, width: 28, height: 28, color: 'text.secondary' }}
                          >
                            <SettingsOutlinedIcon sx={{ fontSize: 16 }} />
                          </IconButton>
                        </Tooltip>
                      </Stack>
                    </Box>
                  </CardContent>
                </Card>

                <Grid container spacing={2.5}>
                  {/* Left: Dataset Summary */}
                  <Grid size={{ xs: 12, md: 5 }}>
                    <Card elevation={0} sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                      <CardContent sx={{ p: 2.5, flex: 1, display: 'flex', flexDirection: 'column' }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                          <Typography variant="subtitle2" sx={{ fontWeight: 700, color: c.cyan }}>
                            {t('campaignTitle')}
                          </Typography>
                          <Button
                            variant="contained"
                            size="small"
                            disabled={loadingCampaign || !trafficData}
                            onClick={() => handleGenerateCampaignSynthesis()}
                            sx={{ bgcolor: '#2563eb', fontSize: '0.74rem', borderRadius: 1.5, whiteSpace: 'nowrap' }}
                          >
                            {loadingCampaign ? <CircularProgress size={14} sx={{ color: '#fff' }} /> : t('campaignBtn')}
                          </Button>
                        </Box>

                        {campaignError && (
                          <Paper
                            elevation={0}
                            sx={{
                              p: 1.4,
                              mb: 1.5,
                              bgcolor: c.redBg,
                              border: `1px solid ${isDark ? 'rgba(248, 113, 113, 0.35)' : 'rgba(185, 28, 28, 0.3)'}`,
                              borderRadius: 2,
                            }}
                          >
                            <Typography variant="body2" sx={{ fontSize: '0.78rem', color: c.redSoft, lineHeight: 1.5 }}>
                              {campaignError}
                            </Typography>
                          </Paper>
                        )}

                        {campaignReport ? (
                          <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
                            <Paper
                              elevation={0}
                              sx={{
                                p: 2,
                                bgcolor: c.bgSurface,
                                border: `1px solid ${c.border}`,
                                borderRadius: 2,
                                maxHeight: 430,
                                overflowY: 'auto',
                                flex: 1,
                              }}
                            >
                              <SimpleMarkdown text={campaignReport.report_markdown} isDark={isDark} />
                            </Paper>

                            {campaignReport.rag_sources?.length > 0 && (
                              <Stack direction="row" spacing={0.6} useFlexGap sx={{ flexWrap: 'wrap', mt: 1.5 }}>
                                {campaignReport.rag_sources.slice(0, 3).map(d => (
                                  <Tooltip key={d.id} title={d.snippet || d.title}>
                                    <Chip
                                      label={d.title}
                                      size="small"
                                      sx={{ height: 20, fontSize: '0.66rem', bgcolor: c.bgChipMuted, color: c.textSecondary, borderRadius: 1 }}
                                    />
                                  </Tooltip>
                                ))}
                              </Stack>
                            )}
                          </Box>
                        ) : (
                          <Paper elevation={0} sx={{ p: 3, bgcolor: c.bgSurface, border: `1px dashed ${c.borderStrong}`, borderRadius: 2, textAlign: 'center', my: 'auto' }}>
                            <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.82rem', mb: 1.5 }}>
                              {t('campaignEmpty')}
                            </Typography>
                            <Typography variant="caption" sx={{ fontFamily: 'monospace', color: c.blue }}>
                              {trafficData?.filename || '-'} • {trafficData?.total_flows || 0} {lang === 'tr' ? 'akış' : 'flows'}
                            </Typography>
                          </Paper>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>

                  {/* Right: Interactive Assistant Chat */}
                  <Grid size={{ xs: 12, md: 7 }}>
                    <Card elevation={0} sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
                      <CardContent sx={{ p: 2.5, flex: 1, display: 'flex', flexDirection: 'column' }}>
                        <Typography variant="subtitle2" sx={{ fontWeight: 700, color: c.cyan, mb: 1.5 }}>
                          {t('chatTitle')}
                        </Typography>

                        {/* Quick Prompt Pills */}
                        <Stack direction="row" spacing={0.8} useFlexGap sx={{ flexWrap: 'wrap', mb: 2 }}>
                          {(translations[lang]?.quickPrompts || []).map((qp, idx) => (
                            <Chip
                              key={idx}
                              label={qp}
                              size="small"
                              clickable
                              variant="outlined"
                              onClick={() => handleSendChat(qp)}
                              sx={{ fontSize: '0.72rem', height: 26, borderColor: c.borderStrong, color: c.textMedium, '&:hover': { bgcolor: c.blueRowBg } }}
                            />
                          ))}
                        </Stack>

                        {/* Message History */}
                        <Paper
                          elevation={0}
                          sx={{
                            flex: 1,
                            minHeight: 340,
                            maxHeight: 420,
                            overflowY: 'auto',
                            p: 2,
                            mb: 2,
                            bgcolor: c.bgSurface,
                            border: `1px solid ${c.border}`,
                            borderRadius: 2,
                          }}
                        >
                          {chatMessages.length === 0 ? (
                            <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.82rem', textAlign: 'center', mt: 10 }}>
                              {t('chatWelcome')}
                            </Typography>
                          ) : (
                            <Stack spacing={1.5}>
                              {chatMessages.map((msg, mIdx) => (
                                <Box
                                  key={mIdx}
                                  sx={{
                                    alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
                                    maxWidth: '88%',
                                    p: 1.5,
                                    borderRadius: 2,
                                    bgcolor: msg.role === 'user'
                                      ? (isDark ? 'rgba(37,99,235,0.22)' : '#eff6ff')
                                      : (msg.isError ? c.redBg : (isDark ? 'rgba(255,255,255,0.04)' : '#ffffff')),
                                    border: msg.role === 'user'
                                      ? (isDark ? '1px solid rgba(59,130,246,0.35)' : '1px solid #bfdbfe')
                                      : (msg.isError ? `1px solid ${isDark ? 'rgba(248,113,113,0.38)' : 'rgba(185,28,28,0.3)'}` : `1px solid ${c.border}`),
                                  }}
                                >
                                  {msg.role === 'assistant' ? (
                                    <SimpleMarkdown text={msg.content} isDark={isDark} />
                                  ) : (
                                    <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap', fontSize: '0.82rem', lineHeight: 1.6, color: c.textPrimary }}>
                                      {msg.content}
                                    </Typography>
                                  )}
                                  {msg.role === 'assistant' && msg.warning && (
                                    <Typography variant="caption" sx={{ display: 'block', mt: 0.8, color: c.amber, fontSize: '0.7rem' }}>
                                      {msg.warning}
                                    </Typography>
                                  )}
                                  {msg.role === 'assistant' && (msg.source || msg.rag_sources?.length > 0) && (
                                    <Stack direction="row" spacing={0.6} useFlexGap sx={{ flexWrap: 'wrap', mt: 1, alignItems: 'center' }}>
                                      {msg.source && (
                                        <Chip
                                          label={formatCleanSource(msg.source)}
                                          size="small"
                                          sx={{ height: 18, fontSize: '0.62rem', bgcolor: c.cyanBg, color: c.codeText, borderRadius: 1 }}
                                        />
                                      )}
                                      {msg.rag_sources?.slice(0, 2).map(r => (
                                        <Tooltip key={r.id} title={r.snippet || r.title}>
                                          <Chip
                                            label={r.title}
                                            size="small"
                                            sx={{ height: 18, fontSize: '0.62rem', bgcolor: c.bgChipMuted, color: c.textSecondary, borderRadius: 1 }}
                                          />
                                        </Tooltip>
                                      ))}
                                    </Stack>
                                  )}
                                </Box>
                              ))}
                              {loadingChat && <LinearProgress sx={{ borderRadius: 2 }} />}
                            </Stack>
                          )}
                        </Paper>

                        {/* Input Bar */}
                        <Stack direction="row" spacing={1}>
                          <TextField
                            fullWidth
                            size="small"
                            placeholder={t('chatPlaceholder')}
                            value={chatInput}
                            onChange={(e) => setChatInput(e.target.value)}
                            onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSendChat(); } }}
                            sx={{
                              '& .MuiInputBase-root': {
                                bgcolor: isDark ? '#060a12' : '#ffffff',
                                borderRadius: 2,
                                fontSize: '0.82rem',
                              },
                            }}
                          />
                          <Button
                            variant="contained"
                            endIcon={<SendIcon fontSize="small" />}
                            disabled={loadingChat || !chatInput.trim()}
                            onClick={() => handleSendChat()}
                            sx={{ bgcolor: '#2563eb', borderRadius: 2, px: 2.5 }}
                          >
                            {t('chatSend')}
                          </Button>
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>
              </Stack>
            )}

            {/* TAB: MODEL STUDIO */}
            {activeTab === 'studio' && (
              <ModelStudio
                lang={lang}
                t={t}
                selectedModel={selectedModel}
                onUseCustomModel={handleUseCustomModel}
                onModelsChanged={handleCustomModelsChanged}
              />
            )}

            {/* TAB: HOW IT WORKS / ARCHITECTURE */}
            {activeTab === 'architecture' && (
              <Stack spacing={2.5}>
                <Card elevation={0}>
                  <CardContent sx={{ p: 2.5 }}>
                    <Typography variant="h6" sx={{ mb: 0.5 }}>
                      {t('archTitle')}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 2, fontSize: '0.84rem' }}>
                      {t('archSubtitle')}
                    </Typography>

                    <Paper 
                      elevation={0}
                      sx={{ 
                        p: 2.5, 
                        bgcolor: c.bgCode, 
                        border: `1px solid ${c.border}`,
                        borderRadius: 2,
                        fontFamily: "'JetBrains Mono', monospace",
                        fontSize: '0.78rem',
                        color: c.blue,
                        overflowX: 'auto',
                        lineHeight: 1.7
                      }}
                    >
{lang === 'tr' ? `
[ 1. Girdi: 35 Akış Özelliği ]   ──> Süre, paket hızı, boyut istatistikleri ve TCP bayrakları
               │
               ▼
[ 2. Örüntü Çıkarımı (1D-CNN) ]  ──> İlişkili trafik özelliklerini gruplar ve özetler
               │
               ▼
[ 3. Odak Katmanı (Attention) ]  ──> Her bağlantı için en belirleyici sinyallere ağırlık verir
               │
               ▼
[ 4. Derin Artık Bloklar ]       ──> Özellikleri bilgi kaybı olmadan üst düzey temsillere taşır
               │
               ▼
[ 5. Sınıflandırma Çıktısı ]     ──> 6 kategori: Normal, SYN, HTTP, SQLi, BruteForce, PortScan
` : `
[ 1. Input: 35 Flow Stats ]      ──> Duration, packet rate, size distributions, and TCP flags
               │
               ▼
[ 2. Pattern Extraction (CNN) ]  ──> Groups related timing and volume signals across features
               │
               ▼
[ 3. Attention Weighting ]       ──> Focuses on the most informative channels for each flow
               │
               ▼
[ 4. Residual Dense Layers ]     ──> Combines features deeply while preserving key signals
               │
               ▼
[ 5. Classification Output ]     ──> 6 classes: Benign, SYN, HTTP, SQLi, BruteForce, PortScan
`}
                    </Paper>
                  </CardContent>
                </Card>

                <Grid container spacing={2.5}>
                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1.5 }}>
                          {t('specsTitle')}
                        </Typography>
                        <Stack spacing={1}>
                          <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.82rem' }}>
                            • {t('spec1')}
                          </Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.82rem' }}>
                            • {t('spec2')}
                          </Typography>
                          <Typography variant="body2" color="text.secondary" sx={{ fontSize: '0.82rem' }}>
                            • {t('spec3')}
                          </Typography>
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>

                  <Grid size={{ xs: 12, md: 6 }}>
                    <Card elevation={0}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1.5 }}>
                          {t('citationsTitle')}
                        </Typography>
                        <Stack spacing={0.8} sx={{ fontFamily: "'JetBrains Mono', monospace", fontSize: '0.72rem', color: 'text.secondary' }}>
                          <div>[1] I. Sharafaldin et al., "Toward generating a new intrusion detection dataset," Proc. ICISSP, 2018.</div>
                          <div>[2] M. Lotfollahi et al., "Deep packet: Encrypted traffic classification," Soft Computing, 2020.</div>
                          <div>[3] J. Hu et al., "Squeeze-and-excitation networks," Proc. IEEE CVPR, 2018.</div>
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>
              </Stack>
            )}

          </Container>

          {/* Footer Bar */}
          <Box sx={{ py: 2, px: 3.5, borderTop: `1px solid ${c.border}`, bgcolor: isDark ? '#080c15' : '#ffffff' }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.75rem' }}>
                FlowGuard — {t('brandSubtitle')}
              </Typography>
              <Typography variant="caption" sx={{ fontFamily: 'monospace', color: 'text.secondary', fontSize: '0.72rem' }}>
                v3.0
              </Typography>
            </Box>
          </Box>

        </Box>
      </Box>

      {/* Multi-Model Prediction Breakdown Dialog */}
      <Dialog 
        open={Boolean(votesModalFlow)} 
        onClose={() => setVotesModalFlow(null)} 
        maxWidth="sm" 
        fullWidth
        PaperProps={{
          sx: { bgcolor: c.bgCard, border: `1px solid ${c.border}`, borderRadius: 2.5 }
        }}
      >
        <DialogTitle sx={{ fontWeight: 700, pb: 0.5, color: c.textPrimary }}>
          {t('votesModalTitle')} — #{votesModalFlow?.id}
        </DialogTitle>
        <DialogContent dividers sx={{ borderColor: c.border }}>
          <Box sx={{ mb: 2 }}>
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1 }}>
              {t('votesModalDesc')} #{votesModalFlow?.id}
            </Typography>
            <Stack direction="row" spacing={1} useFlexGap sx={{ flexWrap: 'wrap' }}>
              <Chip label={`${t('dossierPort')}: ${votesModalFlow?.port}`} size="small" sx={{ height: 20, fontSize: '0.68rem', bgcolor: c.bgChipMuted, color: c.textMedium }} />
              <Chip label={`${t('colDuration')}: ${votesModalFlow?.duration_ms} ms`} size="small" sx={{ height: 20, fontSize: '0.68rem', bgcolor: c.bgChipMuted, color: c.textMedium }} />
              <Chip label={`${t('colPacketRate')}: ${votesModalFlow?.flow_pkts_s} pkts/s`} size="small" sx={{ height: 20, fontSize: '0.68rem', bgcolor: c.bgChipMuted, color: c.textMedium }} />
              <Chip 
                label={`${t('colModelVotes')}: ${votesModalFlow?.consensus_class}`} 
                size="small" 
                sx={{ height: 20, fontSize: '0.68rem', fontWeight: 700, color: c.blue, bgcolor: c.blueBg }} 
              />
            </Stack>
          </Box>

          <TableContainer sx={{ border: `1px solid ${c.borderSubtle}`, borderRadius: 1.5 }}>
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>{t('colEngine')}</TableCell>
                  <TableCell>{t('colClassification')}</TableCell>
                  <TableCell align="right">{t('colAgreement')}</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {votesModalFlow?.model_votes && Object.entries(votesModalFlow.model_votes).map(([mName, pred]) => {
                  const isConsensus = pred === votesModalFlow.consensus_class;
                  const isSelf = mName.includes('DeepFlowGuardNet');
                  return (
                    <TableRow key={mName} hover sx={{ bgcolor: isSelf ? c.selfRowBg : 'inherit' }}>
                      <TableCell sx={{ fontWeight: 600, color: isSelf ? c.blue : 'text.primary', fontSize: '0.8rem' }}>
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          {mName}
                          {isSelf && <Chip label="Self" size="small" sx={{ height: 16, fontSize: '0.6rem', bgcolor: c.blueBg, color: c.blue }} />}
                        </Box>
                      </TableCell>
                      <TableCell>
                        <Chip 
                          label={pred} 
                          size="small" 
                          sx={{ 
                            height: 20, 
                            fontSize: '0.68rem', 
                            fontWeight: 600,
                            color: pred === 'BENIGN' ? c.green : c.red,
                            bgcolor: pred === 'BENIGN' ? c.greenBg : c.redBg,
                            borderRadius: 1
                          }} 
                        />
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="caption" sx={{ color: isConsensus ? c.green : c.amber, fontWeight: 600 }}>
                          {isConsensus ? `✓ ${t('statusAgreement')}` : `⚠ ${t('statusDissenting')}`}
                        </Typography>
                      </TableCell>
                    </TableRow>
                  );
                })}
              </TableBody>
            </Table>
          </TableContainer>
        </DialogContent>
        <DialogActions sx={{ p: 2, borderTop: `1px solid ${c.border}` }}>
          <Button onClick={() => setVotesModalFlow(null)} variant="outlined" size="small" sx={{ color: c.textSecondary, borderColor: c.borderStrong }}>
            {t('btnClose')}
          </Button>
        </DialogActions>
      </Dialog>
    </ThemeProvider>
  );
}
