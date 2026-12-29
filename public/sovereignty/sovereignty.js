// The sovereignty page's charts, slides and globe flight (src/pages/sovereignty/index.astro). Runs after art.js and globe.js.
const PALETTE = {
  ink: "#0A1021",
  blue: "#789ED6",
  blue2: "#8EB4E8",
  teal: "#00998A",
  green: "#22A75D",
  purple: "#C59BE8",
  red: "#DC3545",
  bluesoft: "#B8D4EE",
  gray: "#B0AEA5",
  deep: "#5E7BB0",
};

/* Brand colors aligned with Artificial Analysis model charts */
const COMPANY_COLORS = {
  Anthropic: "#d97757",
  "Google DeepMind": "#34A853",
  Meta: "#0668E1",
  OpenAI: "#1D1D1D",
  xAI: "#7469B6",
  Alibaba: "#FF7F27",
  Microsoft: "#4EA2E9",
  Other: "#B0AEA5",
};

const GEMINI_MODELS = [
  {
    k: "gem35f",
    label: "Gemini 3.5 Flash",
    c: "#4285F4",
    hl: true,
  },
  {
    k: "gem3f",
    label: "Gemini 3 Flash",
    c: COMPANY_COLORS["Google DeepMind"],
  },
  {
    k: "gem31p",
    label: "Gemini 3.1 Pro",
    c: COMPANY_COLORS["Google DeepMind"],
  },
  {
    k: "son46",
    label: "Claude Sonnet 4.6",
    c: COMPANY_COLORS.Anthropic,
  },
  {
    k: "op47",
    label: "Claude Opus 4.7",
    c: COMPANY_COLORS.Anthropic,
  },
  {
    k: "gpt55",
    label: "GPT-5.5",
    c: COMPANY_COLORS.OpenAI,
  },
];
const GEMINI_CATEGORIES = [
  {
    id: "coding",
    label: "Coding",
    benchmarks: [
      {
        name: "Terminal-bench 2.1",
        subtitle: "Agentic terminal coding",
        unit: "pct",
        scores: {
          gem35f: 76.2,
          gem3f: 58.0,
          gem31p: 70.3,
          op47: 66.1,
          gpt55: 78.2,
        },
      },
      {
        name: "SWE-Bench Pro (Public)",
        subtitle: "Diverse agentic coding tasks",
        unit: "pct",
        scores: {
          gem35f: 55.1,
          gem3f: 49.6,
          gem31p: 54.2,
          op47: 64.3,
          gpt55: 58.6,
        },
      },
    ],
  },
  {
    id: "agentic",
    label: "Agentic",
    benchmarks: [
      {
        name: "MCP Atlas",
        subtitle: "Multi-step workflows using MCP",
        unit: "pct",
        scores: {
          gem35f: 83.6,
          gem3f: 62.0,
          gem31p: 78.2,
          son46: 69.5,
          op47: 79.1,
          gpt55: 75.3,
        },
      },
      {
        name: "Toolathlon",
        subtitle: "Real-world general tool use",
        unit: "pct",
        scores: { gem35f: 56.5, gem3f: 49.4, gpt55: 55.6 },
      },
    ],
  },
  {
    id: "ui",
    label: "UI Control",
    benchmarks: [
      {
        name: "OSWorld-Verified",
        subtitle: "Agentic computer use",
        unit: "pct",
        scores: {
          gem35f: 78.4,
          gem3f: 65.1,
          gem31p: 76.2,
          son46: 72.5,
          op47: 78.0,
          gpt55: 78.7,
        },
      },
    ],
  },
  {
    id: "expert",
    label: "Expert",
    benchmarks: [
      {
        name: "Finance Agent v2",
        subtitle: "Financial analysis and decision-making",
        unit: "pct",
        scores: {
          gem35f: 57.9,
          gem3f: 42.6,
          gem31p: 43.0,
          son46: 51.0,
          op47: 51.5,
          gpt55: 51.8,
        },
      },
      {
        name: "GDPval-AA",
        subtitle: "Economically valuable knowledge work",
        unit: "elo",
        max: 2000,
        scores: {
          gem35f: 1656,
          gem3f: 1204,
          gem31p: 1314,
          son46: 1676,
          op47: 1753,
          gpt55: 1769,
        },
      },
    ],
  },
  {
    id: "multimodal",
    label: "Multimodal",
    benchmarks: [
      {
        name: "CharXiv Reasoning",
        subtitle: "Information synthesis from complex charts",
        unit: "pct",
        scores: {
          gem35f: 84.2,
          gem3f: 80.3,
          gem31p: 83.3,
          son46: 72.4,
          op47: 82.1,
          gpt55: 84.1,
        },
      },
      {
        name: "MMMU-Pro",
        subtitle: "Multimodal understanding and reasoning",
        unit: "pct",
        scores: {
          gem35f: 83.6,
          gem3f: 81.2,
          gem31p: 80.5,
          son46: 74.5,
          op47: 75.2,
          gpt55: 81.2,
        },
      },
    ],
  },
  {
    id: "longctx",
    label: "Long context",
    benchmarks: [
      {
        name: "MRCR v2 (8-needle)",
        subtitle: "Long context performance · 128k average",
        unit: "pct",
        scores: {
          gem35f: 77.3,
          gem3f: 67.2,
          gem31p: 84.9,
          son46: 84.9,
          op47: 59.3,
          gpt55: 94.8,
        },
      },
      {
        name: "MRCR v2 (8-needle)",
        subtitle: "Long context performance · 1M pointwise",
        unit: "pct",
        scores: {
          gem35f: 26.6,
          gem3f: 22.1,
          gem31p: 26.3,
        },
      },
    ],
  },
  {
    id: "reasoning",
    label: "Reasoning",
    benchmarks: [
      {
        name: "Humanity's Last Exam",
        subtitle: "Academic reasoning",
        unit: "pct",
        scores: {
          gem35f: 40.2,
          gem3f: 33.7,
          gem31p: 44.4,
          son46: 33.2,
          op47: 46.9,
          gpt55: 41.4,
        },
      },
      {
        name: "ARC-AGI-2",
        subtitle: "Abstract reasoning puzzles",
        unit: "pct",
        scores: {
          gem35f: 72.1,
          gem3f: 33.6,
          gem31p: 77.1,
          son46: 58.3,
          op47: 75.8,
          gpt55: 84.6,
        },
      },
    ],
  },
];
let geminiBenchCat = "coding";

const GLM_MODELS = [
  {
    k: "glm52",
    label: "GLM-5.2",
    c: "#0066FF",
    hl: true,
  },
  {
    k: "glm51",
    label: "GLM-5.1",
    c: "#4B93FF",
  },
  {
    k: "op48",
    label: "Claude Opus 4.8",
    c: COMPANY_COLORS.Anthropic,
  },
  {
    k: "gpt55",
    label: "GPT-5.5",
    c: COMPANY_COLORS.OpenAI,
  },
  {
    k: "gem31p",
    label: "Gemini 3.1 Pro",
    c: COMPANY_COLORS["Google DeepMind"],
  },
];
const GLM_CATEGORIES = [
  {
    id: "coding",
    label: "Coding",
    benchmarks: [
      {
        name: "Terminal-bench 2.1",
        subtitle: "Agentic terminal coding",
        unit: "pct",
        scores: {
          glm52: 81.0,
          glm51: 63.5,
          op48: 85.0,
          gpt55: 84.0,
          gem31p: 74.0,
        },
      },
      {
        name: "SWE-Bench Pro",
        subtitle: "Diverse agentic coding tasks",
        unit: "pct",
        scores: {
          glm52: 62.1,
          glm51: 58.4,
          op48: 69.2,
          gpt55: 58.6,
          gem31p: 54.2,
        },
      },
      {
        name: "NL2Repo",
        subtitle: "Natural language to repository",
        unit: "pct",
        scores: {
          glm52: 48.9,
          glm51: 42.7,
          op48: 69.7,
          gpt55: 50.7,
          gem31p: 33.4,
        },
      },
      {
        name: "DeepSWE",
        subtitle: "Deep software engineering",
        unit: "pct",
        scores: {
          glm52: 46.2,
          glm51: 18.0,
          op48: 58.0,
          gpt55: 70.0,
          gem31p: 10.0,
        },
      },
      {
        name: "ProgramBench",
        subtitle: "Program synthesis and repair",
        unit: "pct",
        scores: {
          glm52: 63.7,
          glm51: 50.9,
          op48: 71.9,
          gpt55: 70.8,
          gem31p: 39.5,
        },
      },
    ],
  },
  {
    id: "agentic",
    label: "Agentic",
    benchmarks: [
      {
        name: "MCP Atlas",
        subtitle: "Multi-step workflows using MCP",
        unit: "pct",
        scores: {
          glm52: 77.0,
          glm51: 71.8,
          op48: 77.8,
          gpt55: 75.3,
          gem31p: 69.2,
        },
      },
      {
        name: "Tool-Decathlon",
        subtitle: "Real-world general tool use",
        unit: "pct",
        scores: {
          glm52: 48.2,
          glm51: 40.7,
          op48: 59.9,
          gpt55: 55.6,
          gem31p: 48.8,
        },
      },
    ],
  },
  {
    id: "reasoning",
    label: "Reasoning",
    benchmarks: [
      {
        name: "Humanity's Last Exam",
        subtitle: "Academic reasoning · w/ tools",
        unit: "pct",
        scores: {
          glm52: 54.7,
          glm51: 52.3,
          op48: 57.9,
          gpt55: 52.2,
          gem31p: 51.4,
        },
      },
    ],
  },
];
let glmBenchCat = "coding";

const NVIDIA_LOGO_PATH =
  "M11.6925 17.7697V15.8762C11.8738 15.8633 12.0563 15.8528 12.2422 15.847C17.3372 15.6837 20.68 20.2978 20.68 20.2978C20.68 20.2978 17.0699 25.3962 13.1992 25.3962C12.6415 25.3962 12.1423 25.3052 11.6925 25.1511V19.4077C13.6766 19.6515 14.0748 20.5417 15.2671 22.5623L17.919 20.2885C17.919 20.2885 15.9831 17.7067 12.7195 17.7067C12.3649 17.7067 12.0253 17.7323 11.6913 17.7685L11.6925 17.7697ZM11.6913 11.5128V14.342C11.8738 14.3268 12.0574 14.3152 12.241 14.3082C19.3259 14.0655 23.9425 20.2162 23.9425 20.2162C23.9425 20.2162 18.6408 26.7705 13.1166 26.7705C12.6105 26.7705 12.1366 26.7227 11.6913 26.6433V28.3922C12.0723 28.4412 12.4671 28.4703 12.8779 28.4703C18.0177 28.4703 21.7358 25.8021 25.3356 22.6428C25.9323 23.1281 28.3754 24.31 28.8781 24.828C25.4549 27.7412 17.4795 30.0885 12.9571 30.0885C12.521 30.0885 12.1022 30.0617 11.6913 30.022V32.479H31.2282V11.514H11.6925L11.6913 11.5128ZM11.6913 25.15V26.6433C6.93708 25.7812 5.6174 20.7575 5.6174 20.7575C5.6174 20.7575 7.89986 18.1862 11.6913 17.7697V19.4077C11.6913 19.4077 11.6867 19.4077 11.6845 19.4077C9.69462 19.165 8.14085 21.055 8.14085 21.055C8.14085 21.055 9.01183 24.2365 11.6925 25.1523L11.6913 25.15ZM3.24888 20.5417C3.24888 20.5417 6.06609 16.3148 11.6925 15.8773V14.3443C5.46134 14.853 0.0644531 20.2185 0.0644531 20.2185C0.0644531 20.2185 3.12036 29.2018 11.6925 30.0243V28.3945C5.40167 27.5895 3.24888 20.5417 3.24888 20.5417Z";

const HAUSA_MODELS = [
  {
    id: 0,
    label: "MiniMax M3 + Omni",
    accuracy: 0.67,
    latency: 14.93,
    logo: "https://www.google.com/s2/favicons?domain=minimax.io&sz=64",
    anchor: "bl",
  },
  {
    id: 1,
    label: "Kimi K2.6 + Omni",
    accuracy: 0.54,
    latency: 20.55,
    logo: "https://www.google.com/s2/favicons?domain=moonshot.cn&sz=64",
    ox: -18,
    oy: 18,
  },
  {
    id: 2,
    label: "Nemotron 3 Ultra + Omni",
    accuracy: 0.3,
    latency: 10.38,
    logoPath: NVIDIA_LOGO_PATH,
    logoViewBox: "0 10 32 24",
    logoPad: 2,
    ox: -16,
    oy: -16,
  },
  {
    id: 3,
    label: "DeepSeek V4 + Omni",
    accuracy: 0.65,
    latency: 12.18,
    logo: "https://www.google.com/s2/favicons?domain=deepseek.com&sz=64",
    anchor: "tr",
    logoPad: 2,
  },
  {
    id: 4,
    label: "GLM-5.1 + Omni",
    accuracy: 0.61,
    latency: 20.95,
    logo: "assets/zhipu-logo.svg",
    ox: 22,
    oy: -20,
  },
  {
    id: 5,
    label: "Qwen 3.7 Max + Omni",
    accuracy: 0.69,
    latency: 29.98,
    logo: "https://www.google.com/s2/favicons?domain=qwen.ai&sz=64",
    badge: "Most Accurate",
    ox: 6,
    oy: -4,
  },
  {
    id: 6,
    label: "GPT-OSS 120b + Meta",
    accuracy: 0.57,
    latency: 10.01,
    logo: "https://www.google.com/s2/favicons?domain=meta.com&sz=64",
    badge: "Fastest",
    ox: -18,
    oy: 14,
  },
  {
    id: 7,
    label: "Gemma 4 26B + Omni",
    accuracy: 0.41,
    latency: 14.54,
    logo: "https://www.google.com/s2/favicons?domain=google.com&sz=64",
    ox: -16,
    oy: 16,
  },
];

/* ---------- data ---------- */
const DC_USERS = COMPANY_COLORS;
const DC = [
  {
    name: "xAI Colossus 1 (Memphis)",
    user: "xAI",
    year: 2024.6,
    cost: 4,
    power: 300,
    date: "Jul 2024",
  },
  {
    name: "Anthropic–Amazon, New Carlisle (Rainier)",
    user: "Anthropic",
    year: 2025.3,
    cost: 11,
    power: 1000,
    date: "Apr 2025",
  },
  {
    name: "xAI Colossus 2",
    user: "xAI",
    year: 2025.8,
    cost: 18,
    power: 1200,
    date: "Oct 2025",
  },
  {
    name: "QTS Richmond",
    user: "Other",
    year: 2025.5,
    cost: 8,
    power: 500,
    date: "Jun 2025",
  },
  {
    name: "Meta Prometheus (Ohio)",
    user: "Meta",
    year: 2026.0,
    cost: 25,
    power: 1000,
    date: "Jan 2026",
  },
  {
    name: "OpenAI Stargate Abilene",
    user: "OpenAI",
    year: 2026.2,
    cost: 45,
    power: 1200,
    date: "Mar 2026",
  },
  {
    name: "Microsoft Goodyear",
    user: "Microsoft",
    year: 2026.4,
    cost: 16,
    power: 600,
    date: "May 2026",
  },
  {
    name: "Google DeepMind (multi-site)",
    user: "Google DeepMind",
    year: 2026.6,
    cost: 35,
    power: 1300,
    date: "Aug 2026",
  },
  {
    name: "Microsoft Fairwater Atlanta",
    user: "Microsoft",
    year: 2026.8,
    cost: 30,
    power: 1100,
    date: "Oct 2026",
  },
  {
    name: "Meta Hyperion (Louisiana)",
    user: "Meta",
    year: 2027.0,
    cost: 50,
    power: 2000,
    date: "Jan 2027",
  },
  {
    name: "OpenAI Stargate Wisconsin",
    user: "OpenAI",
    year: 2027.2,
    cost: 38,
    power: 1500,
    date: "Mar 2027",
  },
  {
    name: "Alibaba (China comparison)",
    user: "Alibaba",
    year: 2027.4,
    cost: 28,
    power: 1000,
    date: "Jun 2027",
  },
  {
    name: "Microsoft Fairwater Wisconsin",
    user: "Microsoft",
    year: 2027.7,
    cost: 42,
    power: 3328,
    date: "Sep 17, 2027",
    note: "Owner: Microsoft · Primary user: OpenAI (Likely)",
  },
  {
    name: "OpenAI Stargate Shackelford",
    user: "OpenAI",
    year: 2027.9,
    cost: 55,
    power: 1800,
    date: "Nov 2027",
  },
  {
    name: "xAI Colossus 3",
    user: "xAI",
    year: 2028.2,
    cost: 60,
    power: 2000,
    date: "Mar 2028",
  },
  {
    name: "Anthropic (next-gen)",
    user: "Anthropic",
    year: 2028.5,
    cost: 48,
    power: 1600,
    date: "Jul 2028",
  },
];
const PUB_YEARS = [
  2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026,
];
const PUB = [
  {
    n: "China",
    c: PALETTE.ink,
    on: true,
    d: [19.0, 20.8, 22.6, 24.6, 27.0, 28.6, 31.4, 30.6, 33.2, 34.0, 36.0],
  },
  {
    n: "United States",
    c: PALETTE.red,
    on: true,
    d: [17.6, 17.2, 16.7, 16.2, 15.8, 15.6, 15.2, 14.9, 14.8, 14.8, 15.0],
  },
  {
    n: "EU27",
    c: PALETTE.blue,
    on: true,
    d: [22.0, 21.0, 19.6, 18.1, 16.6, 15.2, 14.0, 13.1, 12.4, 11.8, 11.3],
  },
  {
    n: "India",
    c: PALETTE.teal,
    on: true,
    d: [4.0, 4.3, 4.7, 5.2, 5.8, 6.4, 6.9, 7.4, 7.8, 8.1, 8.4],
  },
  {
    n: "Japan",
    c: PALETTE.purple,
    on: false,
    d: [5.6, 5.3, 5.0, 4.7, 4.4, 4.1, 3.9, 3.7, 3.6, 3.5, 3.4],
  },
  {
    n: "United Kingdom",
    c: PALETTE.green,
    on: false,
    d: [5.0, 4.8, 4.6, 4.4, 4.2, 4.0, 3.9, 3.8, 3.7, 3.6, 3.6],
  },
  {
    n: "Germany",
    c: PALETTE.blue2,
    on: false,
    d: [4.3, 4.1, 3.9, 3.7, 3.6, 3.4, 3.3, 3.2, 3.1, 3.0, 3.0],
  },
  {
    n: "Korea",
    c: PALETTE.deep,
    on: false,
    d: [3.2, 3.2, 3.1, 3.1, 3.0, 3.0, 3.1, 3.1, 3.2, 3.3, 3.4],
  },
];
const CLAUDE_COLS = [
  { k: "op48", label: "Opus 4.8", hl: true, c: PALETTE.teal },
  { k: "op47", label: "Opus 4.7", c: PALETTE.blue2 },
  { k: "gpt55", label: "GPT-5.5", c: PALETTE.green },
  { k: "gem31", label: "Gemini 3.1 Pro", c: PALETTE.blue },
];
const CLAUDE = [
  {
    bench: "Agentic coding",
    set: "SWE-Bench Pro",
    unit: "%",
    v: { op48: 69.2, op47: 64.3, gpt55: 58.6, gem31: 54.2 },
  },
  {
    bench: "Agentic terminal coding",
    set: "Terminal-Bench 2.1",
    unit: "%",
    v: { op48: 74.6, op47: 66.1, gpt55: 78.2, gem31: 70.3 },
  },
  {
    bench: "Reasoning · no tools",
    set: "Humanity's Last Exam",
    unit: "%",
    v: { op48: 49.8, op47: 46.9, gpt55: 41.4, gem31: 44.4 },
  },
  {
    bench: "Reasoning · with tools",
    set: "Humanity's Last Exam",
    unit: "%",
    v: { op48: 57.9, op47: 54.7, gpt55: 52.2, gem31: 51.4 },
  },
  {
    bench: "Agentic computer use",
    set: "OSWorld-Verified",
    unit: "%",
    v: { op48: 83.4, op47: 82.8, gpt55: 78.7, gem31: 76.2 },
  },
  {
    bench: "Knowledge work",
    set: "GDPval-AA (Elo)",
    unit: "elo",
    v: { op48: 1890, op47: 1753, gpt55: 1769, gem31: 1314 },
  },
  {
    bench: "Agentic financial analysis",
    set: "Finance Agent v2",
    unit: "%",
    v: { op48: 53.9, op47: 51.5, gpt55: 51.8, gem31: 43.0 },
  },
];

/* ---------- tooltip ---------- */
const tip = document.getElementById("tip");
function showTip(h, e) {
  tip.innerHTML = h;
  tip.classList.add("on");
  moveTip(e);
}
function moveTip(e) {
  const p = 14;
  let x = e.clientX + p,
    y = e.clientY + p;
  const r = tip.getBoundingClientRect();
  if (x + r.width > innerWidth - 8) x = e.clientX - r.width - p;
  if (y + r.height > innerHeight - 8) y = e.clientY - r.height - p;
  tip.style.left = x + "px";
  tip.style.top = y + "px";
}
function hideTip() {
  tip.classList.remove("on");
}

/* ---------- charts ---------- */
function renderDC() {
  const svg = document.getElementById("dcChart");
  const W = 760,
    H = 560,
    m = { l: 58, r: 14, t: 16, b: 48 };
  const x0 = 2024,
    x1 = 2029,
    y0 = 0,
    y1 = 100;
  const px = (v) => m.l + ((v - x0) / (x1 - x0)) * (W - m.l - m.r);
  const py = (v) => H - m.b - ((v - y0) / (y1 - y0)) * (H - m.t - m.b);
  let s = `<rect x="${px(2026)}" y="${m.t}" width="${px(x1) - px(2026)}" height="${H - m.t - m.b}" fill="rgba(0,153,138,0.05)"/>`;
  s += `<text class="tick" x="${px(2027.4)}" y="${m.t + 14}" text-anchor="middle" fill="${PALETTE.teal}" style="font-weight:600">Future plans →</text>`;
  for (let v = 0; v <= 100; v += 25) {
    const y = py(v);
    s += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="var(--gooey-line-soft)"/><text class="tick" x="${m.l - 8}" y="${y + 4}" text-anchor="end">$${v}B</text>`;
  }
  for (let v = 2024; v <= 2029; v++) {
    const x = px(v);
    s += `<text class="tick" x="${x}" y="${H - m.b + 18}" text-anchor="middle">${v}</text>`;
  }
  s += `<text class="axlbl" x="${m.l + (W - m.l - m.r) / 2}" y="${H - 4}" text-anchor="middle">Operational date</text>`;
  DC.forEach((d, i) => {
    const r = 5 + Math.sqrt(d.power) / 10;
    s += `<circle class="dot" data-i="${i}" cx="${px(d.year)}" cy="${py(d.cost)}" r="${r}" fill="${DC_USERS[d.user]}" fill-opacity="0.82" stroke="#fff" stroke-width="1.4"/>`;
  });
  svg.innerHTML = s;
  svg.querySelectorAll(".dot").forEach((c) => {
    const br = +c.getAttribute("r");
    c.addEventListener("mouseenter", (e) => {
      const d = DC[+c.dataset.i];
      showTip(
        `<b>${d.name}</b><div class="tt-row"><span class="tt-k">Date</span><span>${d.date}</span></div><div class="tt-row"><span class="tt-k">Est. cost</span><span>$${d.cost}B</span></div><div class="tt-row"><span class="tt-k">Power</span><span>${d.power.toLocaleString()} MW</span></div><div class="tt-row"><span class="tt-k">User</span><span>${d.user}</span></div>${d.note ? `<div class="muted" style="margin-top:4px">${d.note}</div>` : ""}`,
        e,
      );
      c.setAttribute("r", br + 2);
    });
    c.addEventListener("mousemove", moveTip);
    c.addEventListener("mouseleave", () => {
      hideTip();
      c.setAttribute("r", br);
    });
  });
  document.getElementById("dcLegend").innerHTML = Object.entries(DC_USERS)
    .map(
      ([k, v]) =>
        `<span class="li"><span class="sw" style="background:${v}"></span>${k}</span>`,
    )
    .join("");
}
function renderPub() {
  const svg = document.getElementById("pubChart");
  const W = 760,
    H = 520,
    m = { l: 42, r: 14, t: 14, b: 42 };
  const px = (i) => m.l + (i / (PUB_YEARS.length - 1)) * (W - m.l - m.r);
  const py = (v) => H - m.b - (v / 40) * (H - m.t - m.b);
  let s = "";
  for (let v = 0; v <= 40; v += 10) {
    const y = py(v);
    s += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="var(--gooey-line-soft)"/><text class="tick" x="${m.l - 8}" y="${y + 4}" text-anchor="end">${v}%</text>`;
  }
  PUB_YEARS.forEach((yr, i) => {
    s += `<text class="tick" x="${px(i)}" y="${H - m.b + 17}" text-anchor="middle">'${("" + yr).slice(2)}</text>`;
  });
  PUB.forEach((ser, si) => {
    if (!ser.on) return;
    let p = "";
    ser.d.forEach((v, i) => {
      p += (i ? "L" : "M") + px(i) + " " + py(v) + " ";
    });
    const strong = ["China", "United States", "EU27", "India"].includes(
      ser.n,
    );
    s += `<path class="linepath" d="${p}" stroke="${ser.c}" stroke-width="${strong ? 3 : 2}"/>`;
    ser.d.forEach((v, i) => {
      s += `<circle class="linedot" data-s="${si}" data-i="${i}" cx="${px(i)}" cy="${py(v)}" r="3" fill="${ser.c}"/>`;
    });
    const ly = py(ser.d[ser.d.length - 1]);
    s += `<text x="${px(PUB_YEARS.length - 1) - 3}" y="${ly - 7}" text-anchor="end" style="font-size:14px;font-weight:700;fill:${ser.c}">${ser.n} ${ser.d[ser.d.length - 1]}%</text>`;
  });
  s += `<line class="pub-vline" x1="${m.l}" y1="${m.t}" x2="${m.l}" y2="${H - m.b}" stroke="var(--gooey-ink-soft)" stroke-width="1" stroke-dasharray="4 3" opacity="0"/>`;
  s += `<rect class="pub-hit" x="${m.l}" y="${m.t}" width="${W - m.l - m.r}" height="${H - m.t - m.b}" fill="transparent"/>`;
  svg.innerHTML = s;
  const hit = svg.querySelector(".pub-hit");
  const vline = svg.querySelector(".pub-vline");
  function pubYearIdx(x) {
    let best = 0,
      bestDist = Infinity;
    PUB_YEARS.forEach((_, i) => {
      const d = Math.abs(x - px(i));
      if (d < bestDist) {
        bestDist = d;
        best = i;
      }
    });
    return best;
  }
  function showPubTip(e, yearIdx) {
    const rows = PUB.filter((ser) => ser.on)
      .map(
        (ser) =>
          `<div class="tt-row"><span class="tt-k">${ser.n}</span><span>${ser.d[yearIdx]}%</span></div>`,
      )
      .join("");
    if (!rows) {
      hideTip();
      return;
    }
    showTip(`<b>${PUB_YEARS[yearIdx]}</b>${rows}`, e);
    const x = px(yearIdx);
    vline.setAttribute("x1", x);
    vline.setAttribute("x2", x);
    vline.setAttribute("opacity", "0.55");
    svg
      .querySelectorAll(".linedot")
      .forEach((c) =>
        c.setAttribute("r", +c.dataset.i === yearIdx ? "6" : "3"),
      );
  }
  function hidePubTip() {
    hideTip();
    vline.setAttribute("opacity", "0");
    svg
      .querySelectorAll(".linedot")
      .forEach((c) => c.setAttribute("r", "3"));
  }
  hit.addEventListener("mousemove", (e) => {
    const box = svg.getBoundingClientRect();
    showPubTip(e, pubYearIdx(((e.clientX - box.left) / box.width) * W));
    moveTip(e);
  });
  hit.addEventListener("mouseleave", hidePubTip);
  const leg = document.getElementById("pubLegend");
  leg.innerHTML = PUB.map(
    (s, i) =>
      `<span class="li ${s.on ? "" : "off"}" data-i="${i}"><span class="sw line" style="background:${s.c}"></span>${s.n}</span>`,
  ).join("");
  leg.querySelectorAll(".li").forEach(
    (li) =>
      (li.onclick = () => {
        PUB[+li.dataset.i].on = !PUB[+li.dataset.i].on;
        renderPub();
      }),
  );
}
function renderBenchSvg(svg, bench, models) {
  const mobile = isMobileLayout();
  const W = 700;
  const labelW = mobile ? 148 : 138;
  const scoreW = mobile ? 60 : 56;
  const rowH = mobile ? 30 : 26;
  const barH = mobile ? 22 : 18;
  const fontSize = mobile ? 15 : 13.5;
  const barX = labelW + 10;
  const barMax = W - barX - scoreW - 12;
  const isElo = bench.unit === "elo";
  const max = bench.max || (isElo ? 2000 : 100);
  const entries = models
    .map((m) => ({
      ...m,
      score: bench.scores[m.k],
    }))
    .filter((e) => e.score != null)
    .sort((a, b) => b.score - a.score);
  const titleH = mobile ? 34 : 32;
  const rowGap = mobile ? 8 : 7;
  const H = titleH + entries.length * (rowH + rowGap) + 6;
  let s = `<text x="0" y="17" style="font-size:15px;fill:var(--gooey-ink)"><tspan font-weight="700">${bench.name}</tspan><tspan dx="8" style="font-size:${fontSize}px;fill:var(--gooey-ink-soft)">${bench.subtitle}</tspan></text>`;
  entries.forEach((e, i) => {
    const y = titleH + i * (rowH + rowGap);
    const norm = e.score / max;
    const w = Math.max(norm * barMax, e.score > 0 ? 2 : 0);
    const fmt = isElo ? e.score : `${e.score}%`;
    const barY = y + (rowH - barH) / 2;
    const textY = y + (mobile ? 18 : 17);
    s += `<text x="0" y="${textY}" style="font-size:${fontSize}px;font-weight:${e.hl ? 700 : 500};fill:var(--gooey-ink)">${e.label}</text>`;
    s += `<rect class="barseg" data-model="${e.k}" x="${barX}" y="${barY}" width="${w}" height="${barH}" rx="3" fill="${e.c}" fill-opacity="${e.hl ? 0.95 : 0.82}"/>`;
    s += `<text x="${barX + w + 6}" y="${textY}" style="font-size:${fontSize}px;font-weight:${e.hl ? 700 : 400};fill:var(--gooey-ink)">${fmt}</text>`;
  });
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.innerHTML = s;
  svg.querySelectorAll(".barseg").forEach((b) => {
    const model = models.find((m) => m.k === b.dataset.model);
    b.addEventListener("mouseenter", (ev) => {
      showTip(
        `<b>${model.label}</b><div class="muted">${bench.name} · ${bench.subtitle}</div><div class="tt-row" style="margin-top:3px"><span class="tt-k">Score</span><span>${isElo ? bench.scores[model.k] : bench.scores[model.k] + "%"}</span></div>`,
        ev,
      );
      b.setAttribute("fill-opacity", 1);
    });
    b.addEventListener("mousemove", moveTip);
    b.addEventListener("mouseleave", () => {
      hideTip();
      b.setAttribute("fill-opacity", model.hl ? 0.95 : 0.82);
    });
  });
}
function renderBenchPanels(panelsEl, cat, models) {
  if (!panelsEl || !cat) return;
  panelsEl.innerHTML = cat.benchmarks
    .slice(0, 2)
    .map(
      (bench, bi) =>
        `<div class="bench-panel"><svg class="bench-svg" data-bench="${bi}" viewBox="0 0 700 0" role="img" aria-label="${bench.name}"></svg></div>`,
    )
    .join("");
  cat.benchmarks.slice(0, 2).forEach((bench, bi) => {
    const svg = panelsEl.querySelector(`svg[data-bench="${bi}"]`);
    if (svg) renderBenchSvg(svg, bench, models);
  });
}
function updateBenchChips(chipsSelector, activeCat) {
  document.querySelectorAll(`${chipsSelector} .bench-chip`).forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.cat === activeCat);
  });
}
function initBenchChart({
  chipsId,
  panelsId,
  models,
  categories,
  getCat,
  setCat,
}) {
  const chipsEl = document.getElementById(chipsId);
  const panelsEl = document.getElementById(panelsId);
  if (!chipsEl || !panelsEl) return;
  if (!chipsEl.dataset.ready) {
    chipsEl.innerHTML = categories
      .map(
        (c) =>
          `<button type="button" class="bench-chip${c.id === getCat() ? " active" : ""}" data-cat="${c.id}">${c.label}</button>`,
      )
      .join("");
    chipsEl.querySelectorAll(".bench-chip").forEach((btn) => {
      btn.onclick = () => {
        setCat(btn.dataset.cat);
        updateBenchChips(`#${chipsId}`, getCat());
        const cat =
          categories.find((c) => c.id === getCat()) || categories[0];
        renderBenchPanels(panelsEl, cat, models);
      };
    });
    chipsEl.dataset.ready = "1";
  }
  updateBenchChips(`#${chipsId}`, getCat());
  const cat =
    categories.find((c) => c.id === getCat()) || categories[0];
  renderBenchPanels(panelsEl, cat, models);
}
function renderGeminiBenchPanels() {
  const panelsEl = document.getElementById("geminiBenchPanels");
  const cat =
    GEMINI_CATEGORIES.find((c) => c.id === geminiBenchCat) ||
    GEMINI_CATEGORIES[0];
  renderBenchPanels(panelsEl, cat, GEMINI_MODELS);
}
function initGeminiBench() {
  initBenchChart({
    chipsId: "geminiBenchChips",
    panelsId: "geminiBenchPanels",
    models: GEMINI_MODELS,
    categories: GEMINI_CATEGORIES,
    getCat: () => geminiBenchCat,
    setCat: (id) => {
      geminiBenchCat = id;
    },
  });
}
function renderGlmBenchPanels() {
  const panelsEl = document.getElementById("glmBenchPanels");
  const cat =
    GLM_CATEGORIES.find((c) => c.id === glmBenchCat) || GLM_CATEGORIES[0];
  renderBenchPanels(panelsEl, cat, GLM_MODELS);
}
function initGlmBench() {
  initBenchChart({
    chipsId: "glmBenchChips",
    panelsId: "glmBenchPanels",
    models: GLM_MODELS,
    categories: GLM_CATEGORIES,
    getCat: () => glmBenchCat,
    setCat: (id) => {
      glmBenchCat = id;
    },
  });
}
function renderHausaScatter(svg) {
  const W = 560,
    H = 327;
  const m = { l: 52, r: 18, t: 0, b: 50 };
  const plotW = W - m.l - m.r;
  const plotH = H - m.t - m.b;
  const x0 = 0.25,
    x1 = 0.8;
  const y0 = 0,
    y1 = 32;
  const px = (v) => m.l + ((v - x0) / (x1 - x0)) * plotW;
  const py = (v) => m.t + plotH - ((v - y0) / (y1 - y0)) * plotH;
  const logoSize = 24;
  const logoR = logoSize / 2;
  const logoRx = 4;
  function logoBox(d) {
    const ax = px(d.accuracy),
      ay = py(d.latency);
    let lx, ly;
    if (d.anchor === "tr") {
      lx = ax - logoSize;
      ly = ay;
    } else if (d.anchor === "bl") {
      lx = ax;
      ly = ay - logoSize;
    } else {
      lx = ax + (d.ox || 0) - logoR;
      ly = ay + (d.oy || 0) - logoR;
    }
    return { lx, ly, cx: lx + logoR, cy: ly + logoR };
  }
  let s = `<rect x="${m.l}" y="${m.t}" width="${plotW}" height="${plotH}" rx="10" fill="#fff" fill-opacity="0.55"/>`;
  for (let v = 0; v <= 30; v += 5) {
    const y = py(v);
    s += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="rgba(10,16,33,0.08)" stroke-width="1" stroke-dasharray="3 4"/>`;
    if (v % 10 === 0 || v === 5) {
      s += `<text class="tick" x="${m.l - 8}" y="${y + 4}" text-anchor="end" style="font-size:13.5px;fill:var(--gooey-ink-soft)">${v}</text>`;
    }
  }
  for (let v = 0.3; v <= 0.8; v += 0.1) {
    const x = px(v);
    s += `<line x1="${x}" y1="${m.t}" x2="${x}" y2="${H - m.b}" stroke="rgba(10,16,33,0.08)" stroke-width="1" stroke-dasharray="3 4"/>`;
    s += `<text class="tick" x="${x}" y="${H - m.b + 18}" text-anchor="middle" style="font-size:13.5px;fill:var(--gooey-ink-soft)">${v.toFixed(1)}</text>`;
  }
  s += `<text x="${m.l + plotW / 2}" y="${H - 8}" text-anchor="middle" style="font-size:13.5px;font-weight:600;fill:var(--gooey-ink)">🧠 Accuracy (mean)</text>`;
  const brandLineY = H - 8;
  const brandWordH = 16;
  const brandWordW = (550 / 102) * brandWordH;
  const brandImgX = W - m.r - brandWordW;
  const brandImgY = brandLineY - brandWordH + 1;
  s += `<text x="${brandImgX - 5}" y="${brandLineY}" text-anchor="end" style="font-size:12px;fill:var(--gooey-ink)">©</text>`;
  s += `<image class="hausa-scatter-brand-logo" href="assets/gooey-wordmark.png" x="${brandImgX}" y="${brandImgY}" width="${brandWordW}" height="${brandWordH}" aria-label="Gooey.AI"/>`;
  s += `<text x="${W - m.r - 10}" y="${m.t + plotH - 10}" text-anchor="end" style="font-size:13.5px;fill:var(--gooey-ink-soft)">More accurate →</text>`;
  s += `<text transform="translate(16 ${m.t + plotH / 2}) rotate(-90)" text-anchor="middle" style="font-size:13.5px;font-weight:600;fill:var(--gooey-ink)">🐇 Latency (median)</text>`;
  s += `<text x="${m.l + 10}" y="${m.t + 18}" style="font-size:13.5px;fill:var(--gooey-ink-soft)">↓ Lower is better</text>`;
  let defs = "";
  HAUSA_MODELS.forEach((d) => {
    const { lx, ly, cx, cy } = logoBox(d);
    const clipId = `hausalogo-${d.id}`;
    const pad = d.logoPad || 0;
    const inner = logoSize - pad * 2;
    const ix = lx + pad;
    const iy = ly + pad;
    defs += `<clipPath id="${clipId}"><rect x="${lx}" y="${ly}" width="${logoSize}" height="${logoSize}" rx="${logoRx}"/></clipPath>`;
    s += `<g class="dot-hit" data-id="${d.id}">`;
    s += `<rect class="dot-box" x="${lx}" y="${ly}" width="${logoSize}" height="${logoSize}" rx="${logoRx}" fill="#fff" stroke="var(--gooey-line-soft)" stroke-width="1"/>`;
    s += `<g clip-path="url(#${clipId})">`;
    if (d.logoPath) {
      s += `<svg class="dot-logo" x="${ix}" y="${iy}" width="${inner}" height="${inner}" viewBox="${d.logoViewBox || "0 0 32 32"}"><path d="${d.logoPath}" fill="#76B900"/></svg>`;
    } else {
      s += `<image class="dot-logo" href="${d.logo}" x="${ix}" y="${iy}" width="${inner}" height="${inner}" preserveAspectRatio="xMidYMid meet"/>`;
    }
    s += `</g>`;
    s += `<rect x="${lx - 2}" y="${ly - 2}" width="${logoSize + 4}" height="${logoSize + 4}" fill="transparent"/>`;
    if (d.badge) {
      const badgePadL = 12;
      const badgePadR = 12;
      const badgeLabel =
        (d.badge === "Most Accurate" ? "🧠 " : "🐇 ") + d.badge;
      const bw = badgePadL + badgeLabel.length * 7.2 + badgePadR;
      const bx = cx - bw / 2;
      const by = cy + logoR + 6;
      s += `<rect x="${bx}" y="${by}" width="${bw}" height="22" rx="11" fill="#E8F6F4" stroke="#99D5CC" stroke-width="1"/>`;
      s += `<text x="${bx + badgePadL}" y="${by + 15}" style="font-size:13.5px;font-weight:600;fill:var(--gooey-teal-700)">${badgeLabel}</text>`;
    }
    s += `</g>`;
  });
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.innerHTML = `<defs>${defs}</defs>${s}`;
  svg.querySelectorAll(".dot-hit").forEach((g) => {
    const d = HAUSA_MODELS[+g.dataset.id];
    g.addEventListener("mouseenter", (e) => {
      showTip(
        `<b>${d.label}</b><div class="tt-row"><span class="tt-k">Accuracy</span><span>${d.accuracy.toFixed(2)}</span></div><div class="tt-row"><span class="tt-k">Latency</span><span>${d.latency.toFixed(2)}</span></div>`,
        e,
      );
      g.querySelector(".dot-box")?.setAttribute("stroke", "var(--gooey-teal-700)");
    });
    g.addEventListener("mousemove", moveTip);
    g.addEventListener("mouseleave", () => {
      hideTip();
      g.querySelector(".dot-box")?.setAttribute(
        "stroke",
        "var(--gooey-line-soft)",
      );
    });
  });
}
function initHausaScatter() {
  document.querySelectorAll("[data-hausa-scatter]").forEach(renderHausaScatter);
}
function renderClaude() {
  const svg = document.getElementById("claudeChart");
  const W = 600,
    H = 660,
    m = { l: 14, r: 14, t: 10, b: 8 };
  const gh = (H - m.t - m.b) / CLAUDE.length;
  const labW = 0;
  const barMax = W - 150;
  const eloMax = 2000;
  let s = "";
  CLAUDE.forEach((row, gi) => {
    const gy = m.t + gi * gh;
    const isElo = row.unit === "elo";
    s += `<text x="0" y="${gy + 13}" style="font-size:12.5px;font-weight:600;fill:var(--gooey-ink)">${row.bench}</text>`;
    s += `<text x="0" y="${gy + 27}" style="font-size:12px;fill:var(--gooey-ink-soft)">${row.set}</text>`;
    CLAUDE_COLS.forEach((col, ci) => {
      const raw = row.v[col.k];
      const norm = isElo ? raw / eloMax : raw / 100;
      const w = norm * barMax;
      const by = gy + 34 + ci * ((gh - 40) / 4);
      const bh = (gh - 40) / 4 - 3;
      s += `<rect class="barseg" data-g="${gi}" data-c="${ci}" x="120" y="${by}" width="${w}" height="${bh}" rx="2.5" fill="${col.c}" fill-opacity="${col.hl ? 0.95 : 0.8}"/>`;
      s += `<text x="${120 + w + 5}" y="${by + bh - 1}" style="font-size:12px;font-weight:${col.hl ? 700 : 400};fill:var(--gooey-ink)">${isElo ? raw : raw + "%"}</text>`;
    });
  });
  svg.innerHTML = s;
  svg.querySelectorAll(".barseg").forEach((b) => {
    b.addEventListener("mouseenter", (e) => {
      const row = CLAUDE[+b.dataset.g],
        col = CLAUDE_COLS[+b.dataset.c];
      showTip(
        `<b>${col.label}</b><div class="muted">${row.bench} · ${row.set}</div><div class="tt-row" style="margin-top:3px"><span class="tt-k">Score</span><span>${row.v[col.k]}${row.unit === "elo" ? " Elo" : "%"}</span></div>`,
        e,
      );
      b.setAttribute("fill-opacity", 1);
    });
    b.addEventListener("mousemove", moveTip);
    b.addEventListener("mouseleave", () => {
      hideTip();
      const col = CLAUDE_COLS[+b.dataset.c];
      b.setAttribute("fill-opacity", col.hl ? 0.95 : 0.8);
    });
  });
  document.getElementById("claudeLegend").innerHTML = CLAUDE_COLS.map(
    (c) =>
      `<span class="li"><span class="sw" style="background:${c.c}"></span>${c.label}${c.hl ? " ★" : ""}</span>`,
  ).join("");
}
function initHScrollSections() {
  document.querySelectorAll(".scrolly-hscroll").forEach((section) => {
    const track = section.querySelector(".hscroll-track");
    const header = section.querySelector(".hscroll-header");
    const spacer = section.querySelector(".hscroll-spacer");
    if (!track || !header || !spacer) return;

    function measure() {
      const maxScroll = Math.max(0, track.scrollWidth - innerWidth);
      spacer.style.height = maxScroll + "px";
      return maxScroll;
    }

    function update() {
      const maxScroll = measure();
      const start = section.offsetTop + header.offsetHeight;
      const y = window.scrollY;
      if (y <= start) {
        track.style.transform = "translateX(0)";
        return;
      }
      if (y >= start + maxScroll) {
        track.style.transform = `translateX(-${maxScroll}px)`;
        return;
      }
      track.style.transform = `translateX(-${y - start}px)`;
    }

    addEventListener("scroll", update, { passive: true });
    addEventListener("resize", () => {
      measure();
      update();
    });
    if (typeof ResizeObserver !== "undefined") {
      new ResizeObserver(() => {
        measure();
        update();
      }).observe(track);
    }
    update();
  });
}

function heroGlobeRect() {
  const gs = Math.min(640, innerWidth * 0.56);
  const hero = document.getElementById("top").getBoundingClientRect();
  return {
    left: hero.right - gs + gs * 0.13,
    top: hero.bottom - gs + gs * 0.13,
    width: gs,
    height: gs,
  };
}

function updateMediaDock() {
  if (document.documentElement.classList.contains("mobile-flow")) return;
  document
    .querySelectorAll(".scrolly:not(.scrolly-hscroll)")
    .forEach((scrolly) => {
      const media = scrolly.querySelector(".media");
      const anchor = scrolly.querySelector(".step");
      if (!media || !anchor) return;

      const scrollY = window.scrollY;
      const scrollyTop = scrolly.offsetTop;
      const scrollyBottom = scrollyTop + scrolly.offsetHeight;
      if (scrollY + innerHeight < scrollyTop || scrollY > scrollyBottom) {
        media.classList.remove("media-docked");
        media.style.removeProperty("--media-y");
        return;
      }

      const rect = anchor.getBoundingClientRect();
      const stageMid = innerHeight * 0.5;
      const anchorY = rect.top + Math.min(rect.height * 0.22, 180);
      const offset = Math.max(0, anchorY - stageMid);

      if (offset > 4) {
        media.classList.remove("media-docked");
        media.style.setProperty("--media-y", `${offset}px`);
        return;
      }

      media.classList.add("media-docked");
      media.style.removeProperty("--media-y");
    });
}

function updateDesireFly() {
  if (document.documentElement.classList.contains("mobile-flow")) return;
  const scrolly = document.querySelector(".scrolly-01");
  const layer = scrolly?.querySelector(
    '.figlayer[data-vis="img-desire"]',
  );
  const step = document.getElementById("section-sovereign-desire");
  if (!layer || !step || !scrolly) return;
  const rect = step.getBoundingClientRect();
  const inSection = rect.top < innerHeight && rect.bottom > 0;
  if (!inSection) {
    layer.classList.remove("fly-in");
    layer.style.removeProperty("--fly-y");
    return;
  }
  layer.classList.add("active");
  const stageMid = innerHeight * 0.46;
  const stepAnchor = rect.top + Math.min(rect.height * 0.22, 180);
  const offset = Math.max(0, stepAnchor - stageMid);
  if (offset > 4) {
    layer.classList.add("fly-in");
    layer.style.setProperty("--fly-y", `translateY(${offset}px)`);
  } else {
    layer.classList.remove("fly-in");
    layer.style.removeProperty("--fly-y");
  }
}

/* ---------- art injection ---------- */
function injectArt() {
  if (typeof window.ART === "undefined") return;
  document.querySelectorAll(".figlayer .artbox").forEach((box) => {
    const name = box.closest(".figlayer").dataset.vis;
    if (
      name === "art-abstract" ||
      name === "hcards-goals" ||
      name === "hcards-recs"
    )
      return;
    if (window.ART[name]) {
      box.innerHTML = window.ART[name];
    }
  });
}

const MOBILE_BP = 991; // the page's max-width: 991px rules
const stageOrders = new WeakMap();
let geminiBenchMobile = null;
let glmBenchMobile = null;

function isMobileLayout() {
  return innerWidth <= MOBILE_BP;
}

function rememberStageOrders() {
  document
    .querySelectorAll(".scrolly:not(.scrolly-hscroll) .stage")
    .forEach((stage) => {
      if (stageOrders.has(stage)) return;
      const order = [...stage.children]
        .filter((el) => el.classList.contains("figlayer"))
        .map((el) => el.dataset.vis);
      stageOrders.set(stage, order);
    });
}

function ensureInlineSlot(step, vis) {
  let slot = step.nextElementSibling;
  if (slot?.classList?.contains("inline-vis") && slot.dataset.vis === vis)
    return slot;
  slot = document.createElement("div");
  slot.className = "inline-vis";
  slot.dataset.vis = vis;
  step.insertAdjacentElement("afterend", slot);
  return slot;
}

function restoreStageFiglayers(stage) {
  const meta = stage.querySelector(".stage-meta");
  const scrolly = stage.closest(".scrolly");
  const order = stageOrders.get(stage) || [];
  order.forEach((vis) => {
    const layer = scrolly?.querySelector(`.figlayer[data-vis="${vis}"]`);
    if (layer) stage.insertBefore(layer, meta);
  });
}

function syncGlobeHost(mobile) {
  const canvas = document.getElementById("globe");
  const anchor = document.getElementById("globeHeroAnchor");
  if (!canvas || !anchor) return;
  if (mobile) {
    anchor.appendChild(canvas);
    canvas.classList.add("globe-in-hero");
    canvas.style.left = "";
    canvas.style.top = "";
    canvas.style.width = "";
    canvas.style.height = "";
    if (window.sovereignGlobeCtrl) {
      window.sovereignGlobeCtrl.setVisible(true);
      window.sovereignGlobeCtrl.draw();
    }
    return;
  }
  document.body.appendChild(canvas);
  canvas.classList.remove("globe-in-hero");
}

function resetFiglayerForInline(layer) {
  layer.classList.add("active");
  layer.classList.remove("fly-in");
  layer.style.removeProperty("--fly-y");
  layer.style.removeProperty("left");
  layer.style.removeProperty("top");
  layer.style.removeProperty("right");
  layer.style.removeProperty("bottom");
  layer.style.removeProperty("width");
  layer.style.removeProperty("height");
  layer.style.removeProperty("transform");
}

function syncMobileLayout(reactivate) {
  rememberStageOrders();
  const mobile = isMobileLayout();
  document.documentElement.classList.toggle("mobile-flow", mobile);
  document
    .querySelectorAll(".scrolly:not(.scrolly-hscroll)")
    .forEach((scrolly) => {
      const stage = scrolly.querySelector(".stage");
      if (!stage) return;
      scrolly
        .querySelectorAll(".col-text .step[data-vis]")
        .forEach((step) => {
          const vis = step.dataset.vis;
          if (mobile && vis === "art-abstract") {
            const slot = step.nextElementSibling;
            if (slot?.classList.contains("inline-vis")) slot.remove();
            return;
          }
          const layer = scrolly.querySelector(
            `.figlayer[data-vis="${vis}"]`,
          );
          if (!layer) return;
          const slot = ensureInlineSlot(step, vis);
          if (mobile) {
            slot.appendChild(layer);
            resetFiglayerForInline(layer);
          }
        });
      if (!mobile) restoreStageFiglayers(stage);
    });
  syncGlobeHost(mobile);
  if (mobile !== geminiBenchMobile) {
    geminiBenchMobile = mobile;
    renderGeminiBenchPanels();
  }
  if (mobile !== glmBenchMobile) {
    glmBenchMobile = mobile;
    renderGlmBenchPanels();
  }
  if (reactivate && window.sovereignReactivateStep)
    window.sovereignReactivateStep();
  if (window.sovereignGlobeReady) window.sovereignGlobeReady();
}

function initMobileFlow() {
  rememberStageOrders();
  let resizeTimer;
  addEventListener("resize", () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => syncMobileLayout(true), 150);
  });
  syncMobileLayout(false);
}

function computeGlobeRects() {
  const hero = document.getElementById("top");
  const scrolly = document.querySelector(".scrolly-abstract");
  const media = scrolly.querySelector(".media").getBoundingClientRect();
  const stageW = Math.min(600, media.width);
  const size = Math.min(420, stageW * 0.88, innerHeight * 0.84 * 0.72);
  const heroGs = Math.min(640, innerWidth * 0.56);
  const from = {
    left: innerWidth - heroGs + heroGs * 0.13,
    top: hero.offsetHeight - heroGs + heroGs * 0.13,
    width: heroGs,
    height: heroGs,
  };
  // The middle of the abstract's figure column. Phones don't use it: the globe stays in the hero there.
  const to = {
    left: media.left + media.width / 2 - size / 2,
    top: (innerHeight - size) / 2,
    width: size,
    height: size,
  };
  return { from, to, tEnd: scrolly.offsetTop };
}

function lerp(a, b, t) {
  return a + (b - a) * t;
}
function lerpRect(a, b, t) {
  return {
    left: lerp(a.left, b.left, t),
    top: lerp(a.top, b.top, t),
    width: lerp(a.width, b.width, t),
    height: lerp(a.height, b.height, t),
  };
}

function initGlobeFlight(globeCtrl) {
  let layout = computeGlobeRects();

  function updateGlobeFlight() {
    if (!globeCtrl || !globeCtrl.isReady()) return;
    if (!document.documentElement.classList.contains("mobile-flow"))
      updateMediaDock();
    const scrollY = window.scrollY;
    const tStart = 1;
    const tEnd = layout.tEnd;

    if (isMobileLayout()) {
      globeCtrl.setVisible(true);
      return;
    }

    if (scrollY < tStart) {
      globeCtrl.setVisible(true);
      globeCtrl.setLayout(heroGlobeRect());
      return;
    }

    const exitStart = tEnd;
    if (scrollY >= exitStart) {
      const gs = layout.to.width;
      const drift = scrollY - exitStart;
      const top = layout.to.top - drift;
      if (top + gs <= 0) {
        globeCtrl.setVisible(false);
        return;
      }
      globeCtrl.setVisible(true);
      globeCtrl.setLayout({
        left: layout.to.left,
        top,
        width: gs,
        height: gs,
      });
      return;
    }

    if (scrollY >= tStart) {
      globeCtrl.setVisible(true);
      const t = Math.max(
        0,
        Math.min(1, (scrollY - tStart) / (tEnd - tStart)),
      );
      globeCtrl.setLayout(lerpRect(layout.from, layout.to, t));
      return;
    }

    globeCtrl.setVisible(true);
    globeCtrl.setLayout(heroGlobeRect());
  }

  window.sovereignGlobeReady = () => {
    layout = computeGlobeRects();
    updateGlobeFlight();
  };
  addEventListener("scroll", updateGlobeFlight, { passive: true });
  addEventListener("resize", () => {
    layout = computeGlobeRects();
    updateGlobeFlight();
    updateMediaDock();
    updateDesireFly();
  });
  updateGlobeFlight();
  return updateGlobeFlight;
}

/* ---------- scrollytelling controller ---------- */
function initScrolly(globeCtrl, updateGlobeFlight) {
  const steps = [
    ...document.querySelectorAll(
      ".scrolly:not(.scrolly-hscroll) .step, .scrolly-hscroll .hscroll-header.step",
    ),
  ];
  const total = steps.length;
  document.querySelectorAll(".step-total").forEach((el) => {
    el.textContent = String(total).padStart(2, "0");
  });
  let current = null;
  function stepVis(step) {
    if (
      !document.documentElement.classList.contains("mobile-flow") &&
      step.dataset.visDesktop
    ) {
      return step.dataset.visDesktop;
    }
    return step.dataset.vis;
  }
  function activate(step) {
    const vis = stepVis(step);
    if (vis === current) return;
    current = vis;
    window.sovereignCurrentVis = vis;
    const scrolly = step.closest(".scrolly");
    if (!document.documentElement.classList.contains("mobile-flow")) {
      document
        .querySelectorAll(".figlayer.active")
        .forEach((l) => l.classList.remove("active"));
      const layer = scrolly?.querySelector(
        `.figlayer[data-vis="${vis}"]`,
      );
      if (layer) layer.classList.add("active");
    }
    const countEl =
      step.querySelector(".step-count") ||
      scrolly?.querySelector(".step-count");
    if (countEl)
      countEl.textContent = String(steps.indexOf(step) + 1).padStart(
        2,
        "0",
      );
    updateMediaDock();
    updateDesireFly();
    if (globeCtrl && updateGlobeFlight) updateGlobeFlight();
  }
  window.sovereignReactivateStep = () => {
    current = null;
    activate(
      steps.find((s) => {
        const r = s.getBoundingClientRect();
        return (
          r.top < innerHeight * 0.52 && r.bottom > innerHeight * 0.48
        );
      }) || steps[0],
    );
  };
  const io = new IntersectionObserver(
    (es) => {
      es.forEach((en) => {
        if (en.isIntersecting) activate(en.target);
      });
    },
    { rootMargin: "-48% 0px -48% 0px", threshold: 0 },
  );
  steps.forEach((s) => io.observe(s));
  activate(steps[0]);
  addEventListener(
    "scroll",
    () => {
      updateMediaDock();
      updateDesireFly();
    },
    { passive: true },
  );
}

/* ---------- reading progress ---------- */
function initProgress() {
  const bar = document.getElementById("progbar");
  const on = () => {
    const h = document.documentElement;
    const max = h.scrollHeight - h.clientHeight;
    bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + "%";
  };
  addEventListener("scroll", on, { passive: true });
  on();
}

document.addEventListener("DOMContentLoaded", () => {
  const globeCtrl =
    typeof initGlobe === "function"
      ? initGlobe(document.getElementById("globe"))
      : null;
  window.sovereignGlobeCtrl = globeCtrl;
  const updateGlobeFlight = globeCtrl ? initGlobeFlight(globeCtrl) : null;
  renderDC();
  renderPub();
  initGeminiBench();
  initGlmBench();
  initHausaScatter();
  injectArt();
  initMobileFlow();
  initScrolly(globeCtrl, updateGlobeFlight);
  initHScrollSections();
  initProgress();
});
