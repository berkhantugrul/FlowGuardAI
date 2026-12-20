import React, { useState, useEffect, useMemo } from 'react';
import {
  Box, Grid, Card, CardContent, Typography, Stack, Button,
  TextField, Select, MenuItem, FormControl, InputLabel, Slider,
  Switch, FormControlLabel, Chip, Paper, Divider, Tooltip,
  LinearProgress, CircularProgress, Collapse, IconButton, Alert,
  useTheme
} from '@mui/material';

import PlayArrowRoundedIcon from '@mui/icons-material/PlayArrowRounded';
import RestartAltRoundedIcon from '@mui/icons-material/RestartAltRounded';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import DeleteOutlinedIcon from '@mui/icons-material/DeleteOutlined';
import DashboardOutlinedIcon from '@mui/icons-material/DashboardOutlined';
import LockOutlinedIcon from '@mui/icons-material/LockOutlined';
import LockOpenOutlinedIcon from '@mui/icons-material/LockOpenOutlined';
import AutoAwesomeOutlinedIcon from '@mui/icons-material/AutoAwesomeOutlined';
import MemoryOutlinedIcon from '@mui/icons-material/MemoryOutlined';
import CheckCircleOutlinedIcon from '@mui/icons-material/CheckCircleOutlined';

const DEFAULT_FEATURE_GROUPS = [
  {
    id: 'rate_throughput',
    features: ['Flow_Packets_s', 'Fwd_Packets_s', 'Bwd_Packets_s', 'Flow_Bytes_s'],
  },
  {
    id: 'tcp_flags',
    features: ['FIN_Flag_Count', 'SYN_Flag_Count', 'RST_Flag_Count', 'PSH_Flag_Count', 'ACK_Flag_Count', 'URG_Flag_Count'],
  },
  {
    id: 'packet_sizes',
    features: [
      'Total_Length_of_Fwd_Packets', 'Total_Length_of_Bwd_Packets',
      'Fwd_Packet_Length_Max', 'Fwd_Packet_Length_Min', 'Fwd_Packet_Length_Mean', 'Fwd_Packet_Length_Std',
      'Bwd_Packet_Length_Max', 'Bwd_Packet_Length_Min', 'Bwd_Packet_Length_Mean', 'Bwd_Packet_Length_Std',
      'Packet_Length_Variance', 'Average_Packet_Size',
    ],
  },
  {
    id: 'timing_iat',
    features: ['Flow_Duration', 'Flow_IAT_Mean', 'Flow_IAT_Std', 'Flow_IAT_Max', 'Flow_IAT_Min', 'Fwd_IAT_Total', 'Bwd_IAT_Total'],
  },
  {
    id: 'port_structure',
    features: ['Destination_Port', 'Total_Fwd_Packets', 'Total_Backward_Packets', 'Fwd_Header_Length', 'Bwd_Header_Length', 'Down_Up_Ratio'],
  },
];

const GROUP_COLORS_DARK = {
  rate_throughput: '#38bdf8',
  tcp_flags: '#f87171',
  packet_sizes: '#a78bfa',
  timing_iat: '#fbbf24',
  port_structure: '#4ade80',
};

const GROUP_COLORS_LIGHT = {
  rate_throughput: '#0284c7',
  tcp_flags: '#b91c1c',
  packet_sizes: '#6d28d9',
  timing_iat: '#b45309',
  port_structure: '#15803d',
};

function getGroupColor(groupId, isDark) {
  const palette = isDark ? GROUP_COLORS_DARK : GROUP_COLORS_LIGHT;
  return palette[groupId] || (isDark ? '#38bdf8' : '#2563eb');
}

function getStudioPalette(isDark) {
  return {
    innerBg: isDark ? '#060a12' : '#f8fafc',
    elevatedInnerBg: isDark ? '#0d1526' : '#ffffff',
    disabledNodeBg: isDark ? '#0b101d' : '#f1f5f9',
    border: isDark ? 'rgba(255, 255, 255, 0.08)' : '#e2e8f0',
    borderSubtle: isDark ? 'rgba(255, 255, 255, 0.07)' : '#e2e8f0',
    borderDashed: isDark ? 'rgba(255, 255, 255, 0.1)' : '#cbd5e1',
    hoverBg: isDark ? 'rgba(255, 255, 255, 0.02)' : 'rgba(15, 23, 42, 0.03)',
    chipNeutralBg: isDark ? 'rgba(255, 255, 255, 0.05)' : '#f1f5f9',
    chipNeutralBorder: isDark ? 'rgba(255, 255, 255, 0.1)' : '#cbd5e1',
    chipActiveNeutralBg: isDark ? 'rgba(255, 255, 255, 0.07)' : '#e2e8f0',
    trackBg: isDark ? 'rgba(255, 255, 255, 0.06)' : '#e2e8f0',
    trackBgStrong: isDark ? 'rgba(255, 255, 255, 0.08)' : '#cbd5e1',
    baselineTick: isDark ? 'rgba(255, 255, 255, 0.28)' : 'rgba(15, 23, 42, 0.35)',
    textPrimary: isDark ? '#f8fafc' : '#0f172a',
    textBody: isDark ? '#e2e8f0' : '#1e293b',
    textSecondary: isDark ? '#cbd5e1' : '#334155',
    textMuted: isDark ? '#94a3b8' : '#475569',
    textFaint: '#64748b',
    blue: isDark ? '#60a5fa' : '#1d4ed8',
    blueSolid: '#2563eb',
    blueHover: '#1d4ed8',
    blueBg: isDark ? 'rgba(37, 99, 235, 0.16)' : 'rgba(37, 99, 235, 0.09)',
    blueBgStrong: isDark ? 'rgba(37, 99, 235, 0.22)' : 'rgba(37, 99, 235, 0.12)',
    blueBorder: isDark ? 'rgba(59, 130, 246, 0.32)' : 'rgba(37, 99, 235, 0.28)',
    blueInspectBorder: isDark ? 'rgba(59, 130, 246, 0.45)' : '#2563eb',
    blueHoverBorder: isDark ? 'rgba(59, 130, 246, 0.4)' : '#3b82f6',
    cyan: isDark ? '#38bdf8' : '#0284c7',
    cyanLight: isDark ? '#7dd3fc' : '#0369a1',
    cyanBg: isDark ? 'rgba(56, 189, 248, 0.16)' : 'rgba(2, 132, 199, 0.1)',
    green: isDark ? '#4ade80' : '#15803d',
    greenBg: isDark ? 'rgba(74, 222, 128, 0.14)' : 'rgba(21, 128, 61, 0.1)',
    red: isDark ? '#f87171' : '#b91c1c',
    redBg: isDark ? 'rgba(248, 113, 113, 0.12)' : 'rgba(185, 28, 28, 0.09)',
    redBorder: isDark ? 'rgba(248, 113, 113, 0.35)' : 'rgba(185, 28, 28, 0.35)',
    amber: isDark ? '#fbbf24' : '#b45309',
    amberBg: isDark ? 'rgba(251, 191, 36, 0.14)' : 'rgba(180, 83, 9, 0.1)',
    purple: isDark ? '#a78bfa' : '#6d28d9',
    purpleLight: isDark ? '#c4b5fd' : '#6d28d9',
    purpleBg: isDark ? 'rgba(167, 139, 250, 0.16)' : 'rgba(109, 40, 217, 0.1)',
    rose: isDark ? '#fb7185' : '#b91c1c',
    neutralBar: isDark ? '#475569' : '#64748b',
    initialWeightBar: isDark ? 'rgba(148, 163, 184, 0.45)' : '#94a3b8',
  };
}

const DEFAULT_CLASSES = [
  'BENIGN',
  'DDoS-HTTP_Flood',
  'DDoS-SYN_Flood',
  'PortScan',
  'Web_Attack-BruteForce',
  'Web_Attack-SQLi',
];

const DEFAULT_TRAINING_DATASETS = [
  { id: 'cic_50k', label: 'CIC-IDS2017 (50k)' },
  { id: 'unsw_nb15', label: 'UNSW-NB15' },
  { id: 'cic_ddos2019', label: 'CIC-DDoS2019' },
  { id: 'botiot', label: 'BoT-IoT' },
];

const SHORT_CLASS_LABELS = {
  'BENIGN': 'Benign',
  'DDoS-HTTP_Flood': 'HTTP',
  'DDoS-SYN_Flood': 'SYN',
  'PortScan': 'Scan',
  'Web_Attack-BruteForce': 'Brute',
  'Web_Attack-SQLi': 'SQLi',
};

function getGroupLabel(groupId, t) {
  switch (groupId) {
    case 'rate_throughput': return t('studioGroupRateThroughput');
    case 'tcp_flags': return t('studioGroupTcpFlags');
    case 'packet_sizes': return t('studioGroupPacketSizes');
    case 'timing_iat': return t('studioGroupTimingIat');
    case 'port_structure': return t('studioGroupPortStructure');
    default: return groupId;
  }
}

function getGroupShortLabel(groupId, lang) {
  if (lang === 'tr') {
    switch (groupId) {
      case 'rate_throughput': return 'Hız';
      case 'tcp_flags': return 'TCP';
      case 'packet_sizes': return 'Boyut';
      case 'timing_iat': return 'Zaman';
      case 'port_structure': return 'Port';
      default: return groupId.slice(0, 5);
    }
  }
  switch (groupId) {
    case 'rate_throughput': return 'Rate';
    case 'tcp_flags': return 'Flags';
    case 'packet_sizes': return 'Size';
    case 'timing_iat': return 'Time';
    case 'port_structure': return 'Port';
    default: return groupId.slice(0, 5);
  }
}

function estimateTrainableParams({ hidden1, hidden2, useConv1d, useAttention, lockWeights }) {
  // Exact-ish parameter estimate matching CustomWeightedFlowNet structure
  let params = lockWeights ? 0 : 35; // feature_weights vector
  let inDim = 35;
  if (useConv1d) {
    // Conv1d(1 -> 16, k=3) + BN(16) + Linear(16*35 -> hidden1) or channel pooling
    params += (1 * 16 * 3 + 16) + (16 * 2);
    if (useAttention) {
      params += 16 * 4 + 4 * 16; // SE squeeze-excitation
    }
    params += (16 * 35 + 35) * hidden1 + hidden1 * 3;
  } else {
    if (useAttention) {
      params += 35 * 8 + 8 * 35;
    }
    params += inDim * hidden1 + hidden1 * 3;
  }
  // Hidden 1 -> Hidden 2 + LayerNorm/BatchNorm + Output(6)
  params += hidden1 * hidden2 + hidden2 * 3;
  params += hidden2 * 6 + 6;
  return params;
}

// Live Interactive SVG Neural Architecture & Weight Diagram
function LiveArchitectureDiagram({
  featureWeights,
  lockWeights,
  useConv1d,
  useAttention,
  hidden1,
  hidden2,
  activation,
  dropout,
  estParams,
  isDark,
  t,
  lang,
}) {
  const p = getStudioPalette(isDark);
  const mode = isDark ? 'dark' : 'light';
  const groups = ['rate_throughput', 'tcp_flags', 'packet_sizes', 'timing_iat', 'port_structure'];
  const cnnAttnActive = useConv1d || useAttention;
  const cnnAttnTitle = useConv1d && useAttention
    ? t('studioCnnAttnBlock')
    : useConv1d
      ? t('studioCnnOnlyBlock')
      : useAttention
        ? t('studioAttnOnlyBlock')
        : t('studioCnnAttnBlock');

  const actLabel = activation === 'leaky_relu' ? 'LeakyReLU' : activation.toUpperCase();
  const arrowActiveColor = isDark ? '#3b82f6' : '#2563eb';
  const arrowGreenColor = isDark ? '#4ade80' : '#15803d';
  const arrowDimColor = isDark ? '#475569' : '#94a3b8';

  return (
    <Box
      sx={{
        width: '100%',
        overflowX: 'auto',
        bgcolor: p.innerBg,
        border: `1px solid ${p.border}`,
        borderRadius: 2,
        p: 1.5,
      }}
    >
      <svg
        viewBox="0 0 1060 190"
        width="100%"
        style={{ minWidth: 780, display: 'block', height: 'auto' }}
        role="img"
        aria-label={t('studioArchCardTitle')}
      >
        <defs>
          <marker id={`arrow-active-${mode}`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill={arrowActiveColor} />
          </marker>
          <marker id={`arrow-green-${mode}`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill={arrowGreenColor} />
          </marker>
          <marker id={`arrow-dim-${mode}`} viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill={arrowDimColor} />
          </marker>
          <linearGradient id={`studio-node-blue-${mode}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={isDark ? '#1e3a8a' : '#dbeafe'} stopOpacity={isDark ? '0.45' : '0.9'} />
            <stop offset="100%" stopColor={isDark ? '#0f172a' : '#ffffff'} stopOpacity={isDark ? '0.92' : '1'} />
          </linearGradient>
          <linearGradient id={`studio-node-cyan-${mode}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={isDark ? '#0e7490' : '#e0f2fe'} stopOpacity={isDark ? '0.38' : '0.95'} />
            <stop offset="100%" stopColor={isDark ? '#0f172a' : '#ffffff'} stopOpacity={isDark ? '0.92' : '1'} />
          </linearGradient>
          <linearGradient id={`studio-node-purple-${mode}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={isDark ? '#5b21b6' : '#ede9fe'} stopOpacity={isDark ? '0.38' : '0.92'} />
            <stop offset="100%" stopColor={isDark ? '#0f172a' : '#ffffff'} stopOpacity={isDark ? '0.92' : '1'} />
          </linearGradient>
          <linearGradient id={`studio-node-green-${mode}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={isDark ? '#14532d' : '#dcfce7'} stopOpacity={isDark ? '0.45' : '0.92'} />
            <stop offset="100%" stopColor={isDark ? '#0f172a' : '#ffffff'} stopOpacity={isDark ? '0.92' : '1'} />
          </linearGradient>
        </defs>

        {/* Subtle grid dots */}
        <pattern id={`arch-dots-${mode}`} x="0" y="0" width="24" height="24" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="0.85" fill={isDark ? 'rgba(148,163,184,0.12)' : 'rgba(100,116,139,0.2)'} />
        </pattern>
        <rect x="0" y="0" width="1060" height="190" fill={`url(#arch-dots-${mode})`} rx="8" />

        {/* Node 1: Input (35 features) */}
        <g transform="translate(16, 42)">
          <rect width="128" height="106" rx="12" fill={`url(#studio-node-cyan-${mode})`} stroke={p.cyan} strokeWidth="1.4" />
          <text x="64" y="34" textAnchor="middle" fill={p.cyanLight} fontSize="11" fontWeight="700">
            {t('studioInputNode')}
          </text>
          <text x="64" y="60" textAnchor="middle" fill={p.textPrimary} fontSize="15" fontWeight="700">
            35
          </text>
          <text x="64" y="79" textAnchor="middle" fill={p.textMuted} fontSize="10.5">
            {t('studioFeaturesUnit')}
          </text>
          <text x="64" y="95" textAnchor="middle" fill={p.textFaint} fontSize="9">
            StandardScaler
          </text>
        </g>

        {/* Connector 1 -> 2 */}
        <line x1="144" y1="95" x2="176" y2="95" stroke={arrowActiveColor} strokeWidth="2" markerEnd={`url(#arrow-active-${mode})`} />

        {/* Node 2: Feature Weight Gates (5 live weighted bars) */}
        <g transform="translate(182, 20)">
          <rect
            width="206"
            height="150"
            rx="12"
            fill={p.elevatedInnerBg}
            stroke={lockWeights ? p.amber : arrowActiveColor}
            strokeWidth="1.5"
          />
          <text x="14" y="22" fill={p.textPrimary} fontSize="11" fontWeight="700">
            {t('studioWeightGateNode')}
          </text>
          <rect x="134" y="10" width="60" height="17" rx="5" fill={lockWeights ? p.amberBg : p.blueBg} />
          <text x="164" y="21.5" textAnchor="middle" fill={lockWeights ? p.amber : p.blue} fontSize="8.8" fontWeight="700">
            {lockWeights ? t('studioWeightsLocked') : t('studioWeightsTrainable')}
          </text>

          {groups.map((gid, idx) => {
            const val = Number(featureWeights[gid] ?? 1.0);
            const barMaxW = 104;
            const barW = Math.max(2, Math.min(barMaxW, (val / 3.0) * barMaxW));
            const y = 38 + idx * 21;
            const color = getGroupColor(gid, isDark);
            return (
              <g key={gid} transform={`translate(12, ${y})`}>
                <text x="0" y="10" fill={val === 0 ? p.textFaint : p.textSecondary} fontSize="9.5" fontWeight="600">
                  {getGroupShortLabel(gid, lang)}
                </text>
                <rect x="44" y="2" width={barMaxW} height="9" rx="4.5" fill={p.trackBg} />
                <rect
                  x="44"
                  y="2"
                  width={val === 0 ? 0 : barW}
                  height="9"
                  rx="4.5"
                  fill={color}
                  opacity={val === 0 ? 0.2 : 0.92}
                />
                {/* 1.0x baseline tick */}
                <line x1={44 + barMaxW / 3} y1="1" x2={44 + barMaxW / 3} y2="12" stroke={p.baselineTick} strokeWidth="1" />
                <text x="182" y="10" textAnchor="end" fill={val === 0 ? p.textFaint : p.textPrimary} fontSize="9.5" fontFamily="monospace" fontWeight="700">
                  {val.toFixed(1)}x
                </text>
              </g>
            );
          })}
        </g>

        {/* Connector 2 -> 3 */}
        <line
          x1="388"
          y1="95"
          x2="420"
          y2="95"
          stroke={cnnAttnActive ? arrowActiveColor : arrowDimColor}
          strokeWidth="2"
          strokeDasharray={cnnAttnActive ? 'none' : '4 3'}
          markerEnd={cnnAttnActive ? `url(#arrow-active-${mode})` : `url(#arrow-dim-${mode})`}
        />

        {/* Node 3: Optional 1D-CNN & Attention */}
        <g transform="translate(426, 38)" opacity={cnnAttnActive ? 1 : (isDark ? 0.45 : 0.62)}>
          <rect
            width="148"
            height="114"
            rx="12"
            fill={cnnAttnActive ? `url(#studio-node-purple-${mode})` : p.disabledNodeBg}
            stroke={cnnAttnActive ? p.purple : arrowDimColor}
            strokeWidth="1.4"
            strokeDasharray={cnnAttnActive ? 'none' : '5 4'}
          />
          <text x="74" y="30" textAnchor="middle" fill={cnnAttnActive ? p.purpleLight : p.textMuted} fontSize="10.8" fontWeight="700">
            {cnnAttnTitle}
          </text>
          {/* Pill for 1D-CNN */}
          <rect
            x="16"
            y="42"
            width="116"
            height="24"
            rx="6"
            fill={useConv1d ? (isDark ? 'rgba(167,139,250,0.22)' : 'rgba(109,40,217,0.12)') : p.chipNeutralBg}
            stroke={useConv1d ? p.purple : p.border}
          />
          <text x="74" y="57.5" textAnchor="middle" fill={useConv1d ? (isDark ? '#f8fafc' : '#4c1d95') : p.textFaint} fontSize="9.8" fontWeight="600">
            1D-CNN {useConv1d ? '✓' : '—'}
          </text>
          {/* Pill for Attention */}
          <rect
            x="16"
            y="74"
            width="116"
            height="24"
            rx="6"
            fill={useAttention ? (isDark ? 'rgba(56,189,248,0.2)' : 'rgba(2,132,199,0.12)') : p.chipNeutralBg}
            stroke={useAttention ? p.cyan : p.border}
          />
          <text x="74" y="89.5" textAnchor="middle" fill={useAttention ? (isDark ? '#f8fafc' : '#075985') : p.textFaint} fontSize="9.8" fontWeight="600">
            SE-Attention {useAttention ? '✓' : '—'}
          </text>
        </g>

        {/* Connector 3 -> 4 */}
        <line x1="574" y1="95" x2="606" y2="95" stroke={arrowActiveColor} strokeWidth="2" markerEnd={`url(#arrow-active-${mode})`} />

        {/* Node 4: Hidden Layer 1 */}
        <g transform="translate(612, 40)">
          <rect width="128" height="110" rx="12" fill={`url(#studio-node-blue-${mode})`} stroke={arrowActiveColor} strokeWidth="1.4" />
          <text x="64" y="28" textAnchor="middle" fill={isDark ? '#93c5fd' : '#1d4ed8'} fontSize="10.8" fontWeight="700">
            {t('studioHidden1Node')}
          </text>
          <text x="64" y="57" textAnchor="middle" fill={p.textPrimary} fontSize="18" fontWeight="700" fontFamily="monospace">
            {hidden1}
          </text>
          <text x="64" y="76" textAnchor="middle" fill={p.textMuted} fontSize="10">
            {actLabel} · BN
          </text>
          {/* Relative width bar */}
          <rect x="20" y="87" width="88" height="7" rx="3.5" fill={p.trackBgStrong} />
          <rect x="20" y="87" width={Math.max(12, (hidden1 / 256) * 88)} height="7" rx="3.5" fill={arrowActiveColor} />
        </g>

        {/* Connector 4 -> 5 */}
        <line x1="740" y1="95" x2="770" y2="95" stroke={arrowActiveColor} strokeWidth="2" markerEnd={`url(#arrow-active-${mode})`} />

        {/* Node 5: Hidden Layer 2 */}
        <g transform="translate(776, 40)">
          <rect width="124" height="110" rx="12" fill={`url(#studio-node-blue-${mode})`} stroke={isDark ? '#60a5fa' : '#3b82f6'} strokeWidth="1.4" />
          <text x="62" y="28" textAnchor="middle" fill={isDark ? '#93c5fd' : '#1d4ed8'} fontSize="10.8" fontWeight="700">
            {t('studioHidden2Node')}
          </text>
          <text x="62" y="57" textAnchor="middle" fill={p.textPrimary} fontSize="18" fontWeight="700" fontFamily="monospace">
            {hidden2}
          </text>
          <text x="62" y="76" textAnchor="middle" fill={p.textMuted} fontSize="10">
            Dropout {Math.round(dropout * 100)}%
          </text>
          <rect x="18" y="87" width="88" height="7" rx="3.5" fill={p.trackBgStrong} />
          <rect x="18" y="87" width={Math.max(12, (hidden2 / 128) * 88)} height="7" rx="3.5" fill={isDark ? '#60a5fa' : '#3b82f6'} />
        </g>

        {/* Connector 5 -> 6 */}
        <line x1="900" y1="95" x2="928" y2="95" stroke={arrowGreenColor} strokeWidth="2" markerEnd={`url(#arrow-green-${mode})`} />

        {/* Node 6: Output (6 traffic classes) */}
        <g transform="translate(934, 42)">
          <rect width="112" height="106" rx="12" fill={`url(#studio-node-green-${mode})`} stroke={p.green} strokeWidth="1.4" />
          <text x="56" y="34" textAnchor="middle" fill={isDark ? '#86efac' : '#15803d'} fontSize="11" fontWeight="700">
            {t('studioOutputNode')}
          </text>
          <text x="56" y="60" textAnchor="middle" fill={p.textPrimary} fontSize="18" fontWeight="700" fontFamily="monospace">
            6
          </text>
          <text x="56" y="79" textAnchor="middle" fill={p.textSecondary} fontSize="9.8">
            {t('studioClassesUnit')}
          </text>
          <text x="56" y="95" textAnchor="middle" fill={p.textFaint} fontSize="9">
            Softmax
          </text>
        </g>

        {/* Bottom parameter indicator */}
        <text x="1044" y="180" textAnchor="end" fill={p.textMuted} fontSize="9.5" fontFamily="monospace">
          ~{estParams.toLocaleString()} {t('studioParamsLabel')}
        </text>
      </svg>
    </Box>
  );
}

// Reusable Live SVG Training Curve Chart (Loss or Accuracy)
function TrainingCurveSvg({
  title,
  history,
  trainKey,
  valKey,
  isPercent = false,
  trainColor,
  valColor,
  isDark = true,
  t,
}) {
  const safeHistory = Array.isArray(history) ? history : [];
  if (safeHistory.length === 0) return null;

  const p = getStudioPalette(isDark);
  const resolvedTrainColor = trainColor || p.cyan;
  const resolvedValColor = valColor || p.amber;
  const gridStroke = isDark ? 'rgba(255,255,255,0.07)' : 'rgba(15,23,42,0.08)';
  const axisStroke = isDark ? 'rgba(255,255,255,0.16)' : '#cbd5e1';

  const width = 340;
  const height = 175;
  const padL = 42;
  const padR = 14;
  const padT = 16;
  const padB = 30;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const rawTrain = safeHistory.map(h => Number(h[trainKey] ?? 0));
  const rawVal = safeHistory.map(h => Number(h[valKey] ?? 0));
  const allVals = [...rawTrain, ...rawVal];

  let minY = isPercent ? Math.max(0, Math.floor((Math.min(...allVals) - 5) / 10) * 10) : 0;
  let maxY = isPercent ? 100 : Math.max(0.2, Math.max(...allVals) * 1.12);
  if (maxY <= minY) maxY = isPercent ? 100 : minY + 0.1;

  const xForIdx = (i) =>
    safeHistory.length === 1 ? padL + plotW / 2 : padL + (i / (safeHistory.length - 1)) * plotW;
  const yForVal = (v) => padT + plotH - ((v - minY) / (maxY - minY)) * plotH;

  const trainPoints = rawTrain.map((v, i) => `${xForIdx(i).toFixed(1)},${yForVal(v).toFixed(1)}`).join(' ');
  const valPoints = rawVal.map((v, i) => `${xForIdx(i).toFixed(1)},${yForVal(v).toFixed(1)}`).join(' ');

  const yTicks = [0, 0.33, 0.66, 1].map(frac => {
    const val = minY + frac * (maxY - minY);
    return {
      val,
      y: yForVal(val),
      label: isPercent ? `${Math.round(val)}%` : val.toFixed(2),
    };
  });

  const lastTrain = rawTrain[rawTrain.length - 1];
  const lastVal = rawVal[rawVal.length - 1];

  return (
    <Paper
      elevation={0}
      sx={{
        p: 1.8,
        bgcolor: p.innerBg,
        border: `1px solid ${p.border}`,
        borderRadius: 2,
        height: '100%',
      }}
    >
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1, flexWrap: 'wrap', gap: 1 }}>
        <Typography variant="subtitle2" sx={{ fontWeight: 600, fontSize: '0.82rem', color: p.textPrimary }}>
          {title}
        </Typography>
        <Stack direction="row" spacing={1.2} sx={{ alignItems: 'center' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <Box sx={{ width: 9, height: 2.5, bgcolor: resolvedTrainColor, borderRadius: 1 }} />
            <Typography variant="caption" sx={{ fontSize: '0.68rem', color: p.textSecondary, fontFamily: 'monospace' }}>
              {t('studioLegendTrain')}: {isPercent ? `${lastTrain.toFixed(1)}%` : lastTrain.toFixed(3)}
            </Typography>
          </Box>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <Box sx={{ width: 9, height: 2.5, bgcolor: resolvedValColor, borderRadius: 1 }} />
            <Typography variant="caption" sx={{ fontSize: '0.68rem', color: p.textSecondary, fontFamily: 'monospace' }}>
              {t('studioLegendVal')}: {isPercent ? `${lastVal.toFixed(1)}%` : lastVal.toFixed(3)}
            </Typography>
          </Box>
        </Stack>
      </Box>

      <svg viewBox={`0 0 ${width} ${height}`} width="100%" style={{ display: 'block', height: 'auto' }}>
        {/* Horizontal grid lines */}
        {yTicks.map((tk, i) => (
          <g key={i}>
            <line
              x1={padL}
              y1={tk.y}
              x2={width - padR}
              y2={tk.y}
              stroke={gridStroke}
              strokeDasharray="3 3"
            />
            <text x={padL - 6} y={tk.y + 3} textAnchor="end" fill={p.textMuted} fontSize="9.5" fontFamily="monospace">
              {tk.label}
            </text>
          </g>
        ))}

        {/* Axes */}
        <line x1={padL} y1={padT} x2={padL} y2={padT + plotH} stroke={axisStroke} />
        <line x1={padL} y1={padT + plotH} x2={width - padR} y2={padT + plotH} stroke={axisStroke} />

        {/* X axis epoch labels */}
        <text x={padL} y={height - 10} textAnchor="start" fill={p.textMuted} fontSize="9.5" fontFamily="monospace">
          1
        </text>
        <text x={padL + plotW / 2} y={height - 10} textAnchor="middle" fill={p.textSecondary} fontSize="9.5">
          {t('studioEpochAxis')}
        </text>
        <text x={width - padR} y={height - 10} textAnchor="end" fill={p.textMuted} fontSize="9.5" fontFamily="monospace">
          {safeHistory[safeHistory.length - 1]?.epoch ?? safeHistory.length}
        </text>

        {/* Polylines */}
        <polyline
          fill="none"
          stroke={resolvedTrainColor}
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
          points={trainPoints}
        />
        <polyline
          fill="none"
          stroke={resolvedValColor}
          strokeWidth="2.2"
          strokeDasharray="5 3"
          strokeLinecap="round"
          strokeLinejoin="round"
          points={valPoints}
        />

        {/* End dots */}
        <circle
          cx={xForIdx(rawTrain.length - 1)}
          cy={yForVal(lastTrain)}
          r="3.2"
          fill={resolvedTrainColor}
        />
        <circle
          cx={xForIdx(rawVal.length - 1)}
          cy={yForVal(lastVal)}
          r="3.2"
          fill={resolvedValColor}
        />
      </svg>
    </Paper>
  );
}

export default function ModelStudio({
  lang,
  t,
  selectedModel,
  onUseCustomModel,
  onModelsChanged,
}) {
  const theme = useTheme();
  const isDark = theme.palette.mode === 'dark';
  const p = useMemo(() => getStudioPalette(isDark), [isDark]);

  // Studio metadata from GET /api/custom-models
  const [featureGroupsMeta, setFeatureGroupsMeta] = useState(DEFAULT_FEATURE_GROUPS);
  const [classesList, setClassesList] = useState(DEFAULT_CLASSES);
  const [trainingDatasets, setTrainingDatasets] = useState(DEFAULT_TRAINING_DATASETS);
  const [savedModels, setSavedModels] = useState([]);
  const [baselineBenchmarks, setBaselineBenchmarks] = useState({});
  const [loadingStudio, setLoadingStudio] = useState(false);

  // Builder controls
  const [modelName, setModelName] = useState('MyFlowNet-1');
  const [datasetId, setDatasetId] = useState('cic_50k');
  const [featureWeights, setFeatureWeights] = useState({
    rate_throughput: 1.0,
    tcp_flags: 1.0,
    packet_sizes: 1.0,
    timing_iat: 1.0,
    port_structure: 1.0,
  });
  const [lockFeatureWeights, setLockFeatureWeights] = useState(false);

  const [hidden1, setHidden1] = useState(128);
  const [hidden2, setHidden2] = useState(64);
  const [dropout, setDropout] = useState(0.2);
  const [activation, setActivation] = useState('gelu');
  const [weightInit, setWeightInit] = useState('kaiming');
  const [useConv1d, setUseConv1d] = useState(true);
  const [useAttention, setUseAttention] = useState(true);

  const [epochs, setEpochs] = useState(12);
  const [lr, setLr] = useState(0.001);
  const [batchSize, setBatchSize] = useState(128);
  const [optimizer, setOptimizer] = useState('adamw');

  const [showClassWeights, setShowClassWeights] = useState(false);
  const [classWeights, setClassWeights] = useState({
    BENIGN: 1.0,
    'DDoS-HTTP_Flood': 1.0,
    'DDoS-SYN_Flood': 1.0,
    PortScan: 1.0,
    'Web_Attack-BruteForce': 1.0,
    'Web_Attack-SQLi': 1.0,
  });

  // Active training / inspected model state
  const [training, setTraining] = useState(false);
  const [trainError, setTrainError] = useState(null);
  const [activeModelMeta, setActiveModelMeta] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  const fetchStudioData = (selectLatestIfNone = true) => {
    setLoadingStudio(true);
    fetch('/api/custom-models')
      .then(res => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return res.json();
      })
      .then(data => {
        if (Array.isArray(data.feature_groups) && data.feature_groups.length > 0) {
          setFeatureGroupsMeta(
            data.feature_groups.map(fg => ({
              id: fg.id || fg.group_id,
              features: fg.features || [],
              label_tr: fg.label_tr,
              label_en: fg.label_en,
            }))
          );
        }
        if (Array.isArray(data.classes) && data.classes.length > 0) {
          setClassesList(data.classes);
          setClassWeights(prev => {
            const next = { ...prev };
            data.classes.forEach(c => {
              if (next[c] === undefined) next[c] = 1.0;
            });
            return next;
          });
        }
        if (Array.isArray(data.training_datasets) && data.training_datasets.length > 0) {
          setTrainingDatasets(
            data.training_datasets.map(d =>
              typeof d === 'string'
                ? { id: d, label: d }
                : { id: d.id || d.dataset_id, label: d.label || d.name || d.id }
            )
          );
        }
        if (data.baseline_benchmarks) {
          setBaselineBenchmarks(data.baseline_benchmarks);
        }
        const saved = Array.isArray(data.saved_models) ? data.saved_models : [];
        setSavedModels(saved);
        if (selectLatestIfNone && saved.length > 0) {
          setActiveModelMeta(prev => prev || saved[0]);
        }
        setLoadingStudio(false);
      })
      .catch(err => {
        console.error('Failed to load custom studio metadata:', err);
        setLoadingStudio(false);
      });
  };

  useEffect(() => {
    fetchStudioData(true);
  }, []);

  const estParams = useMemo(
    () =>
      estimateTrainableParams({
        hidden1,
        hidden2,
        useConv1d,
        useAttention,
        lockWeights: lockFeatureWeights,
      }),
    [hidden1, hidden2, useConv1d, useAttention, lockFeatureWeights]
  );

  const handleResetWeights = () => {
    setFeatureWeights({
      rate_throughput: 1.0,
      tcp_flags: 1.0,
      packet_sizes: 1.0,
      timing_iat: 1.0,
      port_structure: 1.0,
    });
  };

  const handleTrainModel = () => {
    const cleanName = (modelName || '').trim() || 'MyFlowNet-1';
    setTraining(true);
    setTrainError(null);

    const payload = {
      model_name: cleanName,
      dataset_id: datasetId,
      hidden_dim_1: Number(hidden1),
      hidden_dim_2: Number(hidden2),
      activation,
      dropout: Number(dropout),
      use_conv1d: Boolean(useConv1d),
      use_attention: Boolean(useAttention),
      weight_init: weightInit,
      epochs: Number(epochs),
      lr: Number(lr),
      batch_size: Number(batchSize),
      optimizer,
      feature_weights: featureWeights,
      lock_feature_weights: Boolean(lockFeatureWeights),
      class_weights: classWeights,
    };

    fetch('/api/custom-models/train', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
      .then(async res => {
        const body = await res.json().catch(() => ({}));
        if (!res.ok) {
          throw new Error(body.detail || body.message || `Training failed (HTTP ${res.status})`);
        }
        return body;
      })
      .then(data => {
        const meta = data.model || data;
        setActiveModelMeta(meta);
        if (data.baseline_benchmarks) {
          setBaselineBenchmarks(data.baseline_benchmarks);
        }
        fetchStudioData(false);
        if (onModelsChanged) onModelsChanged(null, data.models_loaded);
        setTraining(false);
      })
      .catch(err => {
        setTrainError(err.message || String(err));
        setTraining(false);
      });
  };

  const handleDeleteModel = (modelId, displayName) => {
    setDeletingId(modelId);
    fetch(`/api/custom-models/${encodeURIComponent(modelId)}`, { method: 'DELETE' })
      .then(res => {
        if (!res.ok) throw new Error(`Delete failed (${res.status})`);
        return res.json();
      })
      .then((data) => {
        setSavedModels(prev => {
          const remaining = prev.filter(m => m.model_id !== modelId);
          if (activeModelMeta?.model_id === modelId) {
            setActiveModelMeta(remaining[0] || null);
          }
          return remaining;
        });
        if (onModelsChanged) onModelsChanged(displayName, data?.models_loaded);
        setDeletingId(null);
      })
      .catch(err => {
        console.error('Delete custom model error:', err);
        setDeletingId(null);
      });
  };

  // Extract normalized metrics from activeModelMeta
  const activeMetrics = useMemo(() => {
    if (!activeModelMeta) return null;
    const m = activeModelMeta.metrics || activeModelMeta;
    const history = activeModelMeta.training_history || activeModelMeta.history || [];
    const weightComp = activeModelMeta.weight_comparison || [];
    const cm = m.confusion_matrix || activeModelMeta.confusion_matrix || [];
    const displayName = activeModelMeta.display_name || activeModelMeta.model_name || 'Custom Model';
    return {
      modelId: activeModelMeta.model_id,
      displayName,
      datasetId: activeModelMeta.dataset_id || activeModelMeta.config?.dataset_id,
      accuracy: Number(m.accuracy ?? 0),
      f1Weighted: Number(m.f1_weighted ?? 0),
      f1Macro: Number(m.f1_macro ?? 0),
      latencyMs: Number(m.inference_latency_ms ?? 0),
      trainTimeS: Number(activeModelMeta.train_time_sec ?? activeModelMeta.train_time_s ?? m.train_time_sec ?? 0),
      totalParams: Number(activeModelMeta.total_params ?? 0),
      datasetName: activeModelMeta.dataset_name || activeModelMeta.dataset_id || activeModelMeta.config?.dataset_id,
      history,
      weightComparison: weightComp,
      confusionMatrix: cm,
      config: activeModelMeta.config || {},
    };
  }, [activeModelMeta]);

  // Build ranked baseline + custom comparison array
  const rankedComparison = useMemo(() => {
    if (!activeMetrics) return [];
    const items = [];

    if (baselineBenchmarks && typeof baselineBenchmarks === 'object') {
      Object.entries(baselineBenchmarks).forEach(([name, vals]) => {
        if (!vals || typeof vals !== 'object') return;
        const f1 = Number(vals.f1_weighted ?? vals.weighted_f1 ?? vals.accuracy ?? 0);
        const acc = Number(vals.accuracy ?? 0);
        const lat = Number(vals.inference_latency_ms ?? vals.latency_ms ?? 0);
        items.push({
          name,
          f1Weighted: f1,
          accuracy: acc,
          latencyMs: lat,
          isCustom: false,
        });
      });
    }

    items.push({
      name: activeMetrics.displayName,
      f1Weighted: activeMetrics.f1Weighted,
      accuracy: activeMetrics.accuracy,
      latencyMs: activeMetrics.latencyMs,
      isCustom: true,
    });

    return items.sort((a, b) => b.f1Weighted - a.f1Weighted);
  }, [activeMetrics, baselineBenchmarks]);

  const cmMax = useMemo(() => {
    if (!activeMetrics?.confusionMatrix?.length) return 1;
    let mx = 1;
    for (const row of activeMetrics.confusionMatrix) {
      if (Array.isArray(row)) {
        for (const v of row) {
          if (Number(v) > mx) mx = Number(v);
        }
      }
    }
    return mx;
  }, [activeMetrics]);

  return (
    <Stack spacing={2.5}>
      {/* Header Banner */}
      <Card elevation={0}>
        <CardContent sx={{ p: 2.5 }}>
          <Box sx={{ display: 'flex', flexDirection: { xs: 'column', md: 'row' }, justifyContent: 'space-between', alignItems: { xs: 'flex-start', md: 'center' }, gap: 1.5 }}>
            <Box>
              <Typography variant="h6" sx={{ fontWeight: 700, color: p.textPrimary }}>
                {t('studioTitle')}
              </Typography>
              <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.78rem' }}>
                {t('studioSubtitle')}
              </Typography>
            </Box>
            <Stack direction="row" spacing={1} sx={{ alignItems: 'center', flexWrap: 'wrap' }}>
              <Chip
                icon={<MemoryOutlinedIcon sx={{ fontSize: 14, color: `${p.blue} !important` }} />}
                label={t('studioActiveBadge')}
                size="small"
                sx={{
                  height: 24,
                  fontSize: '0.7rem',
                  fontWeight: 600,
                  color: p.blue,
                  bgcolor: p.blueBg,
                  border: `1px solid ${p.blueBorder}`,
                  borderRadius: 1.5,
                }}
              />
              <Chip
                label={`${t('studioEstParams')}: ~${estParams.toLocaleString()}`}
                size="small"
                sx={{
                  height: 24,
                  fontSize: '0.7rem',
                  fontFamily: 'monospace',
                  color: p.textSecondary,
                  bgcolor: p.chipNeutralBg,
                  border: `1px solid ${p.chipNeutralBorder}`,
                  borderRadius: 1.5,
                }}
              />
            </Stack>
          </Box>
        </CardContent>
      </Card>

      {/* Top Full-Width Card: Live Interactive SVG Neural Architecture & Weight Diagram */}
      <Card elevation={0}>
        <CardContent sx={{ p: 2.5 }}>
          <Box sx={{ display: 'flex', flexDirection: { xs: 'column', sm: 'row' }, justifyContent: 'space-between', alignItems: { xs: 'flex-start', sm: 'center' }, gap: 1, mb: 1.8 }}>
            <Box>
              <Typography variant="subtitle2" sx={{ fontWeight: 700, color: p.textPrimary }}>
                {t('studioArchCardTitle')}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {t('studioArchCardSub')}
              </Typography>
            </Box>
            <Stack direction="row" spacing={0.8} useFlexGap sx={{ flexWrap: 'wrap' }}>
              <Chip
                label={`1D-CNN: ${useConv1d ? 'ON' : 'OFF'}`}
                size="small"
                sx={{
                  height: 20,
                  fontSize: '0.66rem',
                  fontWeight: 600,
                  color: useConv1d ? p.purpleLight : p.textFaint,
                  bgcolor: useConv1d ? p.purpleBg : p.chipNeutralBg,
                  borderRadius: 1,
                }}
              />
              <Chip
                label={`Attention: ${useAttention ? 'ON' : 'OFF'}`}
                size="small"
                sx={{
                  height: 20,
                  fontSize: '0.66rem',
                  fontWeight: 600,
                  color: useAttention ? p.cyanLight : p.textFaint,
                  bgcolor: useAttention ? p.cyanBg : p.chipNeutralBg,
                  borderRadius: 1,
                }}
              />
              <Chip
                label={lockFeatureWeights ? t('studioWeightsLocked') : t('studioWeightsTrainable')}
                size="small"
                sx={{
                  height: 20,
                  fontSize: '0.66rem',
                  fontWeight: 600,
                  color: lockFeatureWeights ? p.amber : p.green,
                  bgcolor: lockFeatureWeights ? p.amberBg : p.greenBg,
                  borderRadius: 1,
                }}
              />
            </Stack>
          </Box>

          <LiveArchitectureDiagram
            featureWeights={featureWeights}
            lockWeights={lockFeatureWeights}
            useConv1d={useConv1d}
            useAttention={useAttention}
            hidden1={hidden1}
            hidden2={hidden2}
            activation={activation}
            dropout={dropout}
            estParams={estParams}
            isDark={isDark}
            t={t}
            lang={lang}
          />
        </CardContent>
      </Card>

      {/* Main 2-Column Builder & Results Workspace */}
      <Grid container spacing={2.5} alignItems="flex-start">
        {/* LEFT COLUMN: Interactive Builder & Weight Controls */}
        <Grid size={{ xs: 12, lg: 5 }}>
          <Card elevation={0}>
            <CardContent sx={{ p: 2.5 }}>
              <Typography variant="subtitle1" sx={{ fontWeight: 700, mb: 2, color: p.textPrimary }}>
                {t('studioConfigTitle')}
              </Typography>

              <Stack spacing={2.2}>
                {/* Name & Dataset */}
                <Grid container spacing={1.5}>
                  <Grid size={{ xs: 12, sm: 6 }}>
                    <TextField
                      fullWidth
                      size="small"
                      label={t('studioModelName')}
                      value={modelName}
                      onChange={(e) => setModelName(e.target.value)}
                      placeholder="MyFlowNet-1"
                    />
                  </Grid>
                  <Grid size={{ xs: 12, sm: 6 }}>
                    <FormControl fullWidth size="small">
                      <InputLabel>{t('studioTrainDataset')}</InputLabel>
                      <Select
                        value={datasetId}
                        label={t('studioTrainDataset')}
                        onChange={(e) => setDatasetId(e.target.value)}
                      >
                        {trainingDatasets.map(ds => (
                          <MenuItem key={ds.id} value={ds.id} sx={{ fontSize: '0.82rem' }}>
                            {ds.label}
                          </MenuItem>
                        ))}
                      </Select>
                    </FormControl>
                  </Grid>
                </Grid>

                <Divider sx={{ borderColor: p.borderSubtle }} />

                {/* Feature-Group Weights (5 Sliders 0.0x - 3.0x) */}
                <Box>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                    <Typography variant="subtitle2" sx={{ fontWeight: 700, color: p.cyan }}>
                      {t('studioFeatureWeightsTitle')}
                    </Typography>
                    <Button
                      size="small"
                      startIcon={<RestartAltRoundedIcon sx={{ fontSize: 15 }} />}
                      onClick={handleResetWeights}
                      sx={{ fontSize: '0.72rem', color: p.textMuted, py: 0.2, px: 0.8 }}
                    >
                      {t('studioResetWeights')}
                    </Button>
                  </Box>
                  <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1.5, lineHeight: 1.45 }}>
                    {t('studioFeatureWeightsSub')}
                  </Typography>

                  <Stack spacing={1.2}>
                    {featureGroupsMeta.map(group => {
                      const val = Number(featureWeights[group.id] ?? 1.0);
                      const color = getGroupColor(group.id, isDark);
                      return (
                        <Paper
                          key={group.id}
                          elevation={0}
                          sx={{
                            px: 1.5,
                            py: 1,
                            bgcolor: p.innerBg,
                            border: `1px solid ${p.borderSubtle}`,
                            borderRadius: 1.8,
                          }}
                        >
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                            <Tooltip
                              title={(group.features || []).join(', ')}
                              placement="top"
                              arrow
                            >
                              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.8, cursor: 'help' }}>
                                <Box sx={{ width: 8, height: 8, borderRadius: '50%', bgcolor: color }} />
                                <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '0.78rem', color: p.textBody }}>
                                  {getGroupLabel(group.id, t)}
                                </Typography>
                                <Typography variant="caption" sx={{ color: p.textFaint, fontSize: '0.68rem' }}>
                                  ({group.features?.length || 0})
                                </Typography>
                              </Box>
                            </Tooltip>
                            <Chip
                              label={`${val.toFixed(1)}x`}
                              size="small"
                              sx={{
                                height: 20,
                                minWidth: 46,
                                fontFamily: 'monospace',
                                fontWeight: 700,
                                fontSize: '0.7rem',
                                color: val === 0 ? p.textFaint : val > 1.2 ? color : p.textPrimary,
                                bgcolor: val === 0 ? p.chipNeutralBg : p.chipActiveNeutralBg,
                                borderRadius: 1,
                              }}
                            />
                          </Box>
                          <Slider
                            size="small"
                            value={val}
                            min={0}
                            max={3}
                            step={0.1}
                            onChange={(_, v) =>
                              setFeatureWeights(prev => ({ ...prev, [group.id]: Number(v) }))
                            }
                            sx={{
                              color,
                              py: 0.6,
                              '& .MuiSlider-thumb': { width: 13, height: 13 },
                            }}
                          />
                        </Paper>
                      );
                    })}
                  </Stack>

                  <Box sx={{ mt: 1.2, px: 0.5 }}>
                    <FormControlLabel
                      control={
                        <Switch
                          size="small"
                          checked={lockFeatureWeights}
                          onChange={(e) => setLockFeatureWeights(e.target.checked)}
                          color="warning"
                        />
                      }
                      label={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.6 }}>
                          {lockFeatureWeights ? (
                            <LockOutlinedIcon sx={{ fontSize: 14, color: p.amber }} />
                          ) : (
                            <LockOpenOutlinedIcon sx={{ fontSize: 14, color: p.textMuted }} />
                          )}
                          <Typography variant="caption" sx={{ fontSize: '0.76rem', color: p.textSecondary }}>
                            {t('studioLockWeights')}
                          </Typography>
                        </Box>
                      }
                    />
                  </Box>
                </Box>

                <Divider sx={{ borderColor: p.borderSubtle }} />

                {/* Architecture & Hyperparameters */}
                <Box>
                  <Typography variant="subtitle2" sx={{ fontWeight: 700, color: p.purple, mb: 1.5 }}>
                    {t('studioArchSectionTitle')}
                  </Typography>

                  <Stack spacing={1.6}>
                    {/* 1D-CNN & Attention toggles */}
                    <Stack direction="row" spacing={2} sx={{ flexWrap: 'wrap' }}>
                      <FormControlLabel
                        control={
                          <Switch
                            size="small"
                            checked={useConv1d}
                            onChange={(e) => setUseConv1d(e.target.checked)}
                          />
                        }
                        label={<Typography variant="caption" sx={{ fontSize: '0.78rem', fontWeight: 600, color: p.textBody }}>{t('studioUseConv1d')}</Typography>}
                      />
                      <FormControlLabel
                        control={
                          <Switch
                            size="small"
                            checked={useAttention}
                            onChange={(e) => setUseAttention(e.target.checked)}
                          />
                        }
                        label={<Typography variant="caption" sx={{ fontSize: '0.78rem', fontWeight: 600, color: p.textBody }}>{t('studioUseAttention')}</Typography>}
                      />
                    </Stack>

                    {/* Hidden 1 & Hidden 2 Sliders */}
                    <Grid container spacing={1.5}>
                      <Grid size={{ xs: 12, sm: 6 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                          <Typography variant="caption" color="text.secondary">{t('studioHidden1')}</Typography>
                          <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, color: p.blue }}>{hidden1}</Typography>
                        </Box>
                        <Slider
                          size="small"
                          value={hidden1}
                          min={32}
                          max={256}
                          step={16}
                          onChange={(_, v) => setHidden1(Number(v))}
                        />
                      </Grid>
                      <Grid size={{ xs: 12, sm: 6 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                          <Typography variant="caption" color="text.secondary">{t('studioHidden2')}</Typography>
                          <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, color: p.blue }}>{hidden2}</Typography>
                        </Box>
                        <Slider
                          size="small"
                          value={hidden2}
                          min={16}
                          max={128}
                          step={8}
                          onChange={(_, v) => setHidden2(Number(v))}
                        />
                      </Grid>
                    </Grid>

                    {/* Dropout & Epochs Sliders */}
                    <Grid container spacing={1.5}>
                      <Grid size={{ xs: 12, sm: 6 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                          <Typography variant="caption" color="text.secondary">{t('studioDropout')}</Typography>
                          <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, color: p.textSecondary }}>{dropout.toFixed(2)}</Typography>
                        </Box>
                        <Slider
                          size="small"
                          value={dropout}
                          min={0}
                          max={0.5}
                          step={0.05}
                          onChange={(_, v) => setDropout(Number(v))}
                        />
                      </Grid>
                      <Grid size={{ xs: 12, sm: 6 }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between' }}>
                          <Typography variant="caption" color="text.secondary">{t('studioEpochs')}</Typography>
                          <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, color: p.green }}>{epochs}</Typography>
                        </Box>
                        <Slider
                          size="small"
                          value={epochs}
                          min={5}
                          max={25}
                          step={1}
                          onChange={(_, v) => setEpochs(Number(v))}
                        />
                      </Grid>
                    </Grid>

                    {/* Selects: Activation, Weight Init, LR, Batch Size, Optimizer */}
                    <Grid container spacing={1.5}>
                      <Grid size={{ xs: 6 }}>
                        <FormControl fullWidth size="small">
                          <InputLabel>{t('studioActivation')}</InputLabel>
                          <Select value={activation} label={t('studioActivation')} onChange={(e) => setActivation(e.target.value)}>
                            <MenuItem value="relu">ReLU</MenuItem>
                            <MenuItem value="leaky_relu">LeakyReLU</MenuItem>
                            <MenuItem value="gelu">GELU</MenuItem>
                            <MenuItem value="silu">SiLU (Swish)</MenuItem>
                          </Select>
                        </FormControl>
                      </Grid>
                      <Grid size={{ xs: 6 }}>
                        <FormControl fullWidth size="small">
                          <InputLabel>{t('studioWeightInit')}</InputLabel>
                          <Select value={weightInit} label={t('studioWeightInit')} onChange={(e) => setWeightInit(e.target.value)}>
                            <MenuItem value="xavier">Xavier</MenuItem>
                            <MenuItem value="kaiming">Kaiming (He)</MenuItem>
                            <MenuItem value="normal">Normal</MenuItem>
                          </Select>
                        </FormControl>
                      </Grid>
                      <Grid size={{ xs: 4 }}>
                        <FormControl fullWidth size="small">
                          <InputLabel>{t('studioLr')}</InputLabel>
                          <Select value={lr} label={t('studioLr')} onChange={(e) => setLr(Number(e.target.value))}>
                            <MenuItem value={0.0005}>0.0005</MenuItem>
                            <MenuItem value={0.001}>0.001</MenuItem>
                            <MenuItem value={0.003}>0.003</MenuItem>
                            <MenuItem value={0.005}>0.005</MenuItem>
                          </Select>
                        </FormControl>
                      </Grid>
                      <Grid size={{ xs: 4 }}>
                        <FormControl fullWidth size="small">
                          <InputLabel>{t('studioBatchSize')}</InputLabel>
                          <Select value={batchSize} label={t('studioBatchSize')} onChange={(e) => setBatchSize(Number(e.target.value))}>
                            <MenuItem value={64}>64</MenuItem>
                            <MenuItem value={128}>128</MenuItem>
                            <MenuItem value={256}>256</MenuItem>
                          </Select>
                        </FormControl>
                      </Grid>
                      <Grid size={{ xs: 4 }}>
                        <FormControl fullWidth size="small">
                          <InputLabel>{t('studioOptimizer')}</InputLabel>
                          <Select value={optimizer} label={t('studioOptimizer')} onChange={(e) => setOptimizer(e.target.value)}>
                            <MenuItem value="adam">Adam</MenuItem>
                            <MenuItem value="adamw">AdamW</MenuItem>
                            <MenuItem value="sgd">SGD</MenuItem>
                          </Select>
                        </FormControl>
                      </Grid>
                    </Grid>
                  </Stack>
                </Box>

                {/* Collapsible Class Loss Weights */}
                <Paper
                  elevation={0}
                  sx={{
                    bgcolor: p.innerBg,
                    border: `1px solid ${p.border}`,
                    borderRadius: 2,
                    overflow: 'hidden',
                  }}
                >
                  <Box
                    onClick={() => setShowClassWeights(v => !v)}
                    sx={{
                      px: 1.6,
                      py: 1.1,
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      cursor: 'pointer',
                      '&:hover': { bgcolor: p.hoverBg },
                    }}
                  >
                    <Typography variant="caption" sx={{ fontWeight: 700, color: p.textSecondary, fontSize: '0.76rem' }}>
                      {t('studioClassWeightsTitle')}
                    </Typography>
                    <IconButton size="small" sx={{ p: 0.2, color: p.textMuted }}>
                      {showClassWeights ? <ExpandLessIcon fontSize="small" /> : <ExpandMoreIcon fontSize="small" />}
                    </IconButton>
                  </Box>
                  <Collapse in={showClassWeights}>
                    <Box sx={{ px: 1.6, pb: 1.5 }}>
                      <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1.2, fontSize: '0.7rem' }}>
                        {t('studioClassWeightsSub')}
                      </Typography>
                      <Stack spacing={0.8}>
                        {classesList.map(cls => {
                          const cw = Number(classWeights[cls] ?? 1.0);
                          return (
                            <Box key={cls}>
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <Typography variant="caption" sx={{ fontSize: '0.72rem', color: p.textBody }}>
                                  {cls}
                                </Typography>
                                <Typography variant="caption" sx={{ fontFamily: 'monospace', fontWeight: 700, fontSize: '0.7rem', color: cw > 1 ? p.amber : p.textMuted }}>
                                  {cw.toFixed(1)}x
                                </Typography>
                              </Box>
                              <Slider
                                size="small"
                                value={cw}
                                min={0.5}
                                max={3.0}
                                step={0.1}
                                onChange={(_, v) =>
                                  setClassWeights(prev => ({ ...prev, [cls]: Number(v) }))
                                }
                                sx={{ py: 0.4, color: cls === 'BENIGN' ? p.green : p.amber }}
                              />
                            </Box>
                          );
                        })}
                      </Stack>
                    </Box>
                  </Collapse>
                </Paper>

                {trainError && (
                  <Alert severity="error" variant="outlined" sx={{ fontSize: '0.78rem' }}>
                    {trainError}
                  </Alert>
                )}

                {/* Train Primary Action */}
                <Box>
                  <Button
                    fullWidth
                    variant="contained"
                    size="large"
                    disabled={training}
                    startIcon={training ? <CircularProgress size={16} sx={{ color: '#fff' }} /> : <PlayArrowRoundedIcon />}
                    onClick={handleTrainModel}
                    sx={{
                      bgcolor: p.blueSolid,
                      color: '#ffffff',
                      '&:hover': { bgcolor: p.blueHover },
                      py: 1.2,
                      borderRadius: 2,
                      fontWeight: 700,
                      fontSize: '0.86rem',
                    }}
                  >
                    {training ? t('studioTrainingBtn') : t('studioTrainBtn')}
                  </Button>
                  {training && (
                    <Box sx={{ mt: 1.2 }}>
                      <LinearProgress sx={{ borderRadius: 2, mb: 0.6 }} />
                      <Typography variant="caption" color="text.secondary" sx={{ fontSize: '0.7rem' }}>
                        {t('studioTrainProgressHint')}
                      </Typography>
                    </Box>
                  )}
                </Box>
              </Stack>
            </CardContent>
          </Card>
        </Grid>

        {/* RIGHT COLUMN: Training Curves, Learned Weights, Comparison & Saved Models */}
        <Grid size={{ xs: 12, lg: 7 }}>
          <Stack spacing={2.5}>
            {!activeMetrics ? (
              /* Clean Empty State before first training */
              <Card elevation={0}>
                <CardContent sx={{ p: 3.5, textAlign: 'center' }}>
                  <Box
                    sx={{
                      width: 48,
                      height: 48,
                      borderRadius: 2.5,
                      bgcolor: p.blueBg,
                      border: `1px solid ${p.blueBorder}`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      mx: 'auto',
                      mb: 2,
                    }}
                  >
                    <AutoAwesomeOutlinedIcon sx={{ color: p.blue, fontSize: 24 }} />
                  </Box>
                  <Typography variant="h6" sx={{ fontWeight: 700, mb: 1, color: p.textPrimary }}>
                    {t('studioEmptyTitle')}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ maxWidth: 520, mx: 'auto', mb: 2.5, lineHeight: 1.6 }}>
                    {t('studioEmptyDesc')}
                  </Typography>
                  <Grid container spacing={1.5} sx={{ textAlign: 'left', maxWidth: 620, mx: 'auto' }}>
                    {[t('studioStep1'), t('studioStep2'), t('studioStep3')].map((step, i) => (
                      <Grid key={i} size={{ xs: 12, sm: 4 }}>
                        <Paper
                          elevation={0}
                          sx={{
                            p: 1.5,
                            height: '100%',
                            bgcolor: p.innerBg,
                            border: `1px solid ${p.border}`,
                            borderRadius: 2,
                          }}
                        >
                          <Chip
                            label={`0${i + 1}`}
                            size="small"
                            sx={{ height: 20, fontSize: '0.68rem', fontWeight: 700, color: p.blue, bgcolor: p.blueBgStrong, mb: 1 }}
                          />
                          <Typography variant="caption" sx={{ display: 'block', color: p.textSecondary, lineHeight: 1.5 }}>
                            {step}
                          </Typography>
                        </Paper>
                      </Grid>
                    ))}
                  </Grid>
                </CardContent>
              </Card>
            ) : (
              <>
                {/* Active Trained Model Banner + 4 KPI Metric Cards */}
                <Card elevation={0}>
                  <CardContent sx={{ p: 2.5 }}>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 1, mb: 2 }}>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <CheckCircleOutlinedIcon sx={{ color: p.green, fontSize: 20 }} />
                        <Typography variant="subtitle1" sx={{ fontWeight: 700, color: p.textPrimary }}>
                          {activeMetrics.displayName}
                        </Typography>
                        <Chip
                          label={t('studioCustomTag')}
                          size="small"
                          sx={{ height: 20, fontSize: '0.66rem', fontWeight: 700, color: p.blue, bgcolor: p.blueBgStrong }}
                        />
                      </Box>
                      <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                        {activeMetrics.totalParams > 0 && (
                          <Typography variant="caption" sx={{ fontFamily: 'monospace', color: p.textMuted }}>
                            {activeMetrics.totalParams.toLocaleString()} {t('studioParamsLabel')}
                          </Typography>
                        )}
                        <Button
                          variant="contained"
                          size="small"
                          startIcon={<DashboardOutlinedIcon sx={{ fontSize: 15 }} />}
                          onClick={() => onUseCustomModel && onUseCustomModel(activeMetrics.displayName)}
                          sx={{ bgcolor: p.blueSolid, color: '#ffffff', '&:hover': { bgcolor: p.blueHover }, fontSize: '0.74rem', borderRadius: 1.5 }}
                        >
                          {t('studioUseInDashboard')}
                        </Button>
                      </Stack>
                    </Box>

                    {/* 4 KPI Metric Cards */}
                    <Grid container spacing={1.5}>
                      <Grid size={{ xs: 6, sm: 3 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: p.innerBg, border: `1px solid ${p.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                            {t('studioKpiAcc')}
                          </Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: p.green, mt: 0.4, fontFamily: 'monospace' }}>
                            {activeMetrics.accuracy.toFixed(2)}%
                          </Typography>
                        </Paper>
                      </Grid>
                      <Grid size={{ xs: 6, sm: 3 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: p.innerBg, border: `1px solid ${p.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                            {t('studioKpiWeightedF1')}
                          </Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: p.cyan, mt: 0.4, fontFamily: 'monospace' }}>
                            {activeMetrics.f1Weighted.toFixed(2)}%
                          </Typography>
                        </Paper>
                      </Grid>
                      <Grid size={{ xs: 6, sm: 3 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: p.innerBg, border: `1px solid ${p.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                            {t('studioKpiMacroF1')}
                          </Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: p.purple, mt: 0.4, fontFamily: 'monospace' }}>
                            {activeMetrics.f1Macro.toFixed(2)}%
                          </Typography>
                        </Paper>
                      </Grid>
                      <Grid size={{ xs: 6, sm: 3 }}>
                        <Paper elevation={0} sx={{ p: 1.5, bgcolor: p.innerBg, border: `1px solid ${p.border}`, borderRadius: 2 }}>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                            {t('studioKpiLatency')}
                          </Typography>
                          <Typography variant="h6" sx={{ fontWeight: 700, color: p.amber, mt: 0.4, fontFamily: 'monospace' }}>
                            {activeMetrics.latencyMs.toFixed(4)} ms
                          </Typography>
                        </Paper>
                      </Grid>
                    </Grid>

                    {/* Dual Live SVG Training Charts */}
                    {activeMetrics.history.length > 0 && (
                      <Grid container spacing={1.8} sx={{ mt: 1.5 }}>
                        <Grid size={{ xs: 12, md: 6 }}>
                          <TrainingCurveSvg
                            title={t('studioLossCurveTitle')}
                            history={activeMetrics.history}
                            trainKey="train_loss"
                            valKey="val_loss"
                            isPercent={false}
                            trainColor={p.cyan}
                            valColor={p.rose}
                            isDark={isDark}
                            t={t}
                          />
                        </Grid>
                        <Grid size={{ xs: 12, md: 6 }}>
                          <TrainingCurveSvg
                            title={t('studioAccCurveTitle')}
                            history={activeMetrics.history}
                            trainKey="train_acc"
                            valKey="val_acc"
                            isPercent={true}
                            trainColor={p.green}
                            valColor={p.amber}
                            isDark={isDark}
                            t={t}
                          />
                        </Grid>
                      </Grid>
                    )}
                  </CardContent>
                </Card>

                {/* Initial vs Learned Feature-Group Weights Chart */}
                {activeMetrics.weightComparison.length > 0 && (
                  <Card elevation={0}>
                    <CardContent sx={{ p: 2.5 }}>
                      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 1, mb: 1.8 }}>
                        <Box>
                          <Typography variant="subtitle2" sx={{ fontWeight: 700, color: p.textPrimary }}>
                            {t('studioWeightCompareTitle')}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {t('studioWeightCompareSub')}
                          </Typography>
                        </Box>
                        <Stack direction="row" spacing={1.5}>
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.6 }}>
                            <Box sx={{ width: 10, height: 10, borderRadius: 0.6, bgcolor: p.initialWeightBar }} />
                            <Typography variant="caption" color="text.secondary">{t('studioInitialWeight')}</Typography>
                          </Box>
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.6 }}>
                            <Box sx={{ width: 10, height: 10, borderRadius: 0.6, bgcolor: p.blueSolid }} />
                            <Typography variant="caption" color="text.secondary">{t('studioLearnedWeight')}</Typography>
                          </Box>
                        </Stack>
                      </Box>

                      <Stack spacing={1.5}>
                        {activeMetrics.weightComparison.map(item => {
                          const gid = item.group_id || item.id;
                          const initW = Number(item.initial_weight ?? 1.0);
                          const learnedW = Number(item.learned_weight ?? initW);
                          const delta = Number(item.delta ?? (learnedW - initW));
                          const color = getGroupColor(gid, isDark);
                          const maxScale = Math.max(3.0, initW, Math.abs(learnedW));
                          const initPct = Math.min(100, (Math.abs(initW) / maxScale) * 100);
                          const learnedPct = Math.min(100, (Math.abs(learnedW) / maxScale) * 100);

                          return (
                            <Box key={gid}>
                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5 }}>
                                <Typography variant="caption" sx={{ fontWeight: 600, color: p.textBody, fontSize: '0.78rem' }}>
                                  {getGroupLabel(gid, t)}
                                </Typography>
                                <Stack direction="row" spacing={1} sx={{ alignItems: 'center' }}>
                                  <Typography variant="caption" sx={{ fontFamily: 'monospace', color: p.textMuted, fontSize: '0.72rem' }}>
                                    {initW.toFixed(2)}x → <Box component="span" sx={{ color: p.textPrimary, fontWeight: 700 }}>{learnedW.toFixed(2)}x</Box>
                                  </Typography>
                                  <Chip
                                    label={`${delta >= 0 ? '+' : ''}${delta.toFixed(3)}`}
                                    size="small"
                                    sx={{
                                      height: 18,
                                      fontSize: '0.64rem',
                                      fontFamily: 'monospace',
                                      fontWeight: 700,
                                      color: Math.abs(delta) < 0.001 ? p.textMuted : delta > 0 ? p.green : p.red,
                                      bgcolor: Math.abs(delta) < 0.001 ? p.chipNeutralBg : delta > 0 ? p.greenBg : p.redBg,
                                      borderRadius: 1,
                                    }}
                                  />
                                </Stack>
                              </Box>
                              <Stack spacing={0.45}>
                                <Box sx={{ width: '100%', height: 6, bgcolor: p.trackBg, borderRadius: 1, overflow: 'hidden' }}>
                                  <Box sx={{ width: `${initPct}%`, height: '100%', bgcolor: p.initialWeightBar, borderRadius: 1 }} />
                                </Box>
                                <Box sx={{ width: '100%', height: 7, bgcolor: p.trackBg, borderRadius: 1, overflow: 'hidden' }}>
                                  <Box sx={{ width: `${learnedPct}%`, height: '100%', bgcolor: color, borderRadius: 1 }} />
                                </Box>
                              </Stack>
                            </Box>
                          );
                        })}
                      </Stack>
                    </CardContent>
                  </Card>
                )}

                {/* Comparison Against Built-in Models + Compact Confusion Matrix */}
                <Grid container spacing={2.5}>
                  <Grid size={{ xs: 12, xl: 6 }}>
                    <Card elevation={0} sx={{ height: '100%' }}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Typography variant="subtitle2" sx={{ fontWeight: 700, color: p.textPrimary, mb: 0.4 }}>
                          {t('studioBaselineCompareTitle')}
                        </Typography>
                        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 2 }}>
                          {t('studioBaselineCompareSub')}
                        </Typography>

                        <Stack spacing={1.2}>
                          {rankedComparison.map((row, idx) => {
                            const pct = Math.max(0, Math.min(100, row.f1Weighted));
                            return (
                              <Box key={`${row.name}-${idx}`}>
                                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.35 }}>
                                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.7, minWidth: 0 }}>
                                    <Typography variant="caption" sx={{ fontFamily: 'monospace', color: p.textFaint, width: 18 }}>
                                      #{idx + 1}
                                    </Typography>
                                    <Typography
                                      variant="caption"
                                      noWrap
                                      sx={{
                                        fontWeight: row.isCustom ? 700 : 500,
                                        color: row.isCustom ? p.blue : p.textBody,
                                        fontSize: '0.76rem',
                                      }}
                                    >
                                      {row.name}
                                    </Typography>
                                    {row.isCustom && (
                                      <Chip
                                        label={t('studioCustomTag')}
                                        size="small"
                                        sx={{ height: 16, fontSize: '0.6rem', fontWeight: 700, color: '#ffffff', bgcolor: p.blueSolid }}
                                      />
                                    )}
                                  </Box>
                                  <Typography
                                    variant="caption"
                                    sx={{
                                      fontFamily: 'monospace',
                                      fontWeight: 700,
                                      color: row.isCustom ? p.blue : p.textSecondary,
                                      fontSize: '0.74rem',
                                      ml: 1,
                                    }}
                                  >
                                    {pct.toFixed(2)}%
                                  </Typography>
                                </Box>
                                <Box sx={{ width: '100%', height: 7, bgcolor: p.trackBg, borderRadius: 1, overflow: 'hidden' }}>
                                  <Box
                                    sx={{
                                      width: `${pct}%`,
                                      height: '100%',
                                      bgcolor: row.isCustom ? p.blueSolid : row.name.includes('DeepFlowGuardNet') ? p.cyan : p.neutralBar,
                                      borderRadius: 1,
                                    }}
                                  />
                                </Box>
                              </Box>
                            );
                          })}
                        </Stack>
                      </CardContent>
                    </Card>
                  </Grid>

                  {/* Compact 6x6 Confusion Matrix */}
                  <Grid size={{ xs: 12, xl: 6 }}>
                    <Card elevation={0} sx={{ height: '100%' }}>
                      <CardContent sx={{ p: 2.5 }}>
                        <Typography variant="subtitle2" sx={{ fontWeight: 700, color: p.textPrimary, mb: 0.4 }}>
                          {t('studioCmTitle')}
                        </Typography>
                        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1.8 }}>
                          {t('studioCmSub')}
                        </Typography>

                        {activeMetrics.confusionMatrix.length > 0 ? (
                          <Box sx={{ overflowX: 'auto' }}>
                            <Box
                              component="table"
                              sx={{
                                width: '100%',
                                borderCollapse: 'separate',
                                borderSpacing: '3px',
                                fontSize: '0.68rem',
                                fontFamily: 'monospace',
                              }}
                            >
                              <thead>
                                <tr>
                                  <th style={{ textAlign: 'left', color: p.textFaint, padding: '2px 4px' }}>T \ P</th>
                                  {classesList.map(cls => (
                                    <th key={cls} style={{ color: p.textMuted, fontWeight: 600, padding: '2px 4px', textAlign: 'center' }}>
                                      {SHORT_CLASS_LABELS[cls] || cls.slice(0, 5)}
                                    </th>
                                  ))}
                                </tr>
                              </thead>
                              <tbody>
                                {activeMetrics.confusionMatrix.map((row, rIdx) => (
                                  <tr key={rIdx}>
                                    <td style={{ color: p.textMuted, fontWeight: 600, padding: '3px 4px', whiteSpace: 'nowrap' }}>
                                      {SHORT_CLASS_LABELS[classesList[rIdx]] || classesList[rIdx]?.slice(0, 5) || rIdx}
                                    </td>
                                    {(Array.isArray(row) ? row : []).map((val, cIdx) => {
                                      const num = Number(val) || 0;
                                      const intensity = Math.min(1, num / cmMax);
                                      const isDiag = rIdx === cIdx;
                                      const bg = num === 0
                                        ? (isDark ? 'rgba(255,255,255,0.03)' : '#f1f5f9')
                                        : isDiag
                                          ? (isDark
                                              ? `rgba(37, 99, 235, ${0.22 + intensity * 0.68})`
                                              : `rgba(37, 99, 235, ${0.14 + intensity * 0.74})`)
                                          : (isDark
                                              ? `rgba(248, 113, 113, ${0.18 + intensity * 0.55})`
                                              : `rgba(185, 28, 28, ${0.12 + intensity * 0.65})`);
                                      const cellColor = num === 0
                                        ? (isDark ? '#475569' : '#94a3b8')
                                        : isDark
                                          ? '#f8fafc'
                                          : intensity > 0.45
                                            ? '#ffffff'
                                            : isDiag
                                              ? '#1e3a8a'
                                              : '#991b1b';
                                      const cellBorder = num === 0
                                        ? (isDark ? '1px solid rgba(255,255,255,0.04)' : '1px solid #e2e8f0')
                                        : isDiag
                                          ? (isDark ? '1px solid rgba(59,130,246,0.35)' : '1px solid rgba(37,99,235,0.28)')
                                          : (isDark ? '1px solid rgba(248,113,113,0.3)' : '1px solid rgba(185,28,28,0.28)');
                                      return (
                                        <td
                                          key={cIdx}
                                          style={{
                                            backgroundColor: bg,
                                            color: cellColor,
                                            border: cellBorder,
                                            textAlign: 'center',
                                            padding: '5px 4px',
                                            borderRadius: 4,
                                            fontWeight: isDiag && num > 0 ? 700 : 500,
                                          }}
                                        >
                                          {num}
                                        </td>
                                      );
                                    })}
                                  </tr>
                                ))}
                              </tbody>
                            </Box>
                          </Box>
                        ) : (
                          <Typography variant="caption" color="text.secondary">—</Typography>
                        )}
                      </CardContent>
                    </Card>
                  </Grid>
                </Grid>
              </>
            )}

            {/* Saved Custom Models Card */}
            <Card elevation={0}>
              <CardContent sx={{ p: 2.5 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1.5 }}>
                  <Box>
                    <Typography variant="subtitle2" sx={{ fontWeight: 700, color: p.textPrimary }}>
                      {t('studioSavedTitle')}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {t('studioSavedSub')}
                    </Typography>
                  </Box>
                  <Chip
                    label={savedModels.length}
                    size="small"
                    sx={{ height: 20, fontSize: '0.68rem', fontWeight: 700, bgcolor: p.chipNeutralBg, color: p.textSecondary }}
                  />
                </Box>

                {loadingStudio && savedModels.length === 0 ? (
                  <LinearProgress sx={{ borderRadius: 1 }} />
                ) : savedModels.length === 0 ? (
                  <Paper elevation={0} sx={{ p: 2, bgcolor: p.innerBg, border: `1px dashed ${p.borderDashed}`, borderRadius: 2, textAlign: 'center' }}>
                    <Typography variant="caption" color="text.secondary">
                      {t('studioNoSaved')}
                    </Typography>
                  </Paper>
                ) : (
                  <Stack spacing={1}>
                    {savedModels.map(sm => {
                      const smMetrics = sm.metrics || sm;
                      const isInspected = activeModelMeta?.model_id === sm.model_id;
                      const dispName = sm.display_name || sm.model_name;
                      const isDashboardActive = selectedModel === dispName;
                      return (
                        <Paper
                          key={sm.model_id}
                          elevation={0}
                          onClick={() => setActiveModelMeta(sm)}
                          sx={{
                            p: 1.5,
                            bgcolor: isInspected ? p.blueBg : p.innerBg,
                            border: isInspected ? `1px solid ${p.blueInspectBorder}` : `1px solid ${p.border}`,
                            borderRadius: 2,
                            cursor: 'pointer',
                            transition: 'border-color 0.15s ease',
                            '&:hover': { borderColor: p.blueHoverBorder },
                          }}
                        >
                          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 1 }}>
                            <Box>
                              <Stack direction="row" spacing={0.8} sx={{ alignItems: 'center', flexWrap: 'wrap' }}>
                                <Typography variant="body2" sx={{ fontWeight: 700, color: p.textPrimary, fontSize: '0.82rem' }}>
                                  {dispName}
                                </Typography>
                                {isDashboardActive && (
                                  <Chip
                                    label={t('activeLabel')}
                                    size="small"
                                    sx={{ height: 18, fontSize: '0.62rem', fontWeight: 700, color: p.green, bgcolor: p.greenBg }}
                                  />
                                )}
                              </Stack>
                              <Typography variant="caption" color="text.secondary" sx={{ fontFamily: 'monospace', fontSize: '0.7rem' }}>
                                Acc {Number(smMetrics.accuracy ?? 0).toFixed(1)}% · F1 {Number(smMetrics.f1_weighted ?? 0).toFixed(1)}% · {Number(smMetrics.inference_latency_ms ?? 0).toFixed(4)} ms · {sm.dataset_name || sm.dataset_id || sm.config?.dataset_id || 'cic_50k'}
                              </Typography>
                            </Box>
                            <Stack direction="row" spacing={0.8} onClick={(e) => e.stopPropagation()}>
                              <Button
                                size="small"
                                variant={isDashboardActive ? 'outlined' : 'contained'}
                                onClick={() => onUseCustomModel && onUseCustomModel(dispName)}
                                sx={{
                                  fontSize: '0.72rem',
                                  py: 0.35,
                                  px: 1.2,
                                  bgcolor: isDashboardActive ? 'transparent' : p.blueSolid,
                                  color: isDashboardActive ? p.blue : '#ffffff',
                                  '&:hover': { bgcolor: isDashboardActive ? p.blueBg : p.blueHover },
                                  borderRadius: 1.5,
                                }}
                              >
                                {t('studioUseInDashboard')}
                              </Button>
                              <Button
                                size="small"
                                variant="outlined"
                                color="error"
                                disabled={deletingId === sm.model_id}
                                startIcon={<DeleteOutlinedIcon sx={{ fontSize: 15 }} />}
                                onClick={() => handleDeleteModel(sm.model_id, dispName)}
                                sx={{ fontSize: '0.72rem', py: 0.35, px: 1, borderRadius: 1.5, borderColor: p.redBorder }}
                              >
                                {t('studioDeleteBtn')}
                              </Button>
                            </Stack>
                          </Box>
                        </Paper>
                      );
                    })}
                  </Stack>
                )}
              </CardContent>
            </Card>
          </Stack>
        </Grid>
      </Grid>
    </Stack>
  );
}
