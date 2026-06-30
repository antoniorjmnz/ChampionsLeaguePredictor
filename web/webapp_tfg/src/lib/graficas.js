import { Chart, registerables } from 'chart.js';

Chart.register(...registerables);

const COLORS = {
  cyan: '#0ea5e9',
  orange: '#f59e0b',
  magenta: '#ec4899',
  green: '#10b981',
  purple: '#7c3aed',
  red: '#ef4444',
  cyanAlpha: (value) => `rgba(14,165,233,${value})`,
  orangeAlpha: (value) => `rgba(245,158,11,${value})`,
  magentaAlpha: (value) => `rgba(236,72,153,${value})`,
  purpleAlpha: (value) => `rgba(124,58,237,${value})`,
  greenAlpha: (value) => `rgba(16,185,129,${value})`,
};

Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = 'rgba(255,255,255,0.04)';
Chart.defaults.font.family = "'Inter', system-ui, sans-serif";

function histogramEntries(raw = {}, minPct = 0) {
  const entries = Object.entries(raw).map(([key, count]) => ({
    key: Number(key),
    count: Number(count),
  }));
  const total = entries.reduce((sum, entry) => sum + entry.count, 0);

  return entries
    .map((entry) => ({
      ...entry,
      pct: total > 0 ? (entry.count / total) * 100 : 0,
    }))
    .filter((entry) => entry.pct >= minPct)
    .sort((a, b) => a.key - b.key);
}

function translucent(color, alpha) {
  if (color.startsWith('#0ea5e9')) return COLORS.cyanAlpha(alpha);
  if (color.startsWith('#f59e0b')) return COLORS.orangeAlpha(alpha);
  if (color.startsWith('#ec4899')) return COLORS.magentaAlpha(alpha);
  if (color.startsWith('#7c3aed')) return COLORS.purpleAlpha(alpha);
  if (color.startsWith('#10b981')) return COLORS.greenAlpha(alpha);
  return `rgba(255,255,255,${alpha})`;
}

export function calculateTop24TieRate(raw = {}) {
  const entries = histogramEntries(raw);
  const total = entries.reduce((sum, entry) => sum + entry.count, 0);
  const ties = entries.filter((entry) => entry.key >= 2).reduce((sum, entry) => sum + entry.count, 0);
  return total > 0 ? (ties / total) * 100 : 0;
}

export function buildDistributionHistogramChart(canvas, distributions = {}) {
  const labels = Array.from({ length: 19 }, (_, index) => index + 6);
  const data8 = labels.map((label) => distributions.rank8_histogram?.[label] || 0);
  const data24 = labels.map((label) => distributions.rank24_histogram?.[label] || 0);

  return new Chart(canvas, {
    type: 'bar',
    data: {
      labels,
      datasets: [
        {
          label: 'Puntos del 8.\u00ba clasificado',
          data: data8,
          backgroundColor: COLORS.cyanAlpha(0.65),
          borderColor: COLORS.cyan,
          borderWidth: 1,
          borderRadius: 3,
        },
        {
          label: 'Puntos del 24.\u00ba clasificado',
          data: data24,
          backgroundColor: COLORS.magentaAlpha(0.4),
          borderColor: COLORS.magenta,
          borderWidth: 1,
          borderRadius: 3,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: { beginAtZero: true },
        x: { grid: { display: false } },
      },
    },
  });
}

export function buildPotDistributionChart(canvas, raw = {}) {
  return new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels: ['Bombo 1', 'Bombo 2', 'Bombo 3', 'Bombo 4'],
      datasets: [
        {
          data: [raw['1'] || 0, raw['2'] || 0, raw['3'] || 0, raw['4'] || 0],
          backgroundColor: [
            'rgba(251,191,36,0.88)',
            'rgba(148,163,184,0.88)',
            'rgba(192,132,252,0.88)',
            'rgba(96,165,250,0.88)',
          ],
          borderColor: 'rgba(15,23,42,0.9)',
          borderWidth: 2,
          hoverOffset: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom' },
        tooltip: {
          callbacks: {
            label: (context) => `${context.label}: ${Number(context.raw).toFixed(2)} plazas medias`,
          },
        },
      },
      cutout: '62%',
    },
  });
}

export function buildHpcCutChart(canvas, raw, title, color, highlightPoints = []) {
  const entries = histogramEntries(raw, 0.1);
  return new Chart(canvas, {
    type: 'bar',
    data: {
      labels: entries.map((entry) => `${entry.key} pts`),
      datasets: [
        {
          label: 'Frecuencia (%)',
          data: entries.map((entry) => Number(entry.pct.toFixed(2))),
          backgroundColor: entries.map((entry) => (highlightPoints.includes(entry.key) ? color : translucent(color, 0.32))),
          borderColor: color,
          borderWidth: 1,
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        title: { display: true, text: title, color, font: { size: 13 } },
      },
      scales: {
        y: { beginAtZero: true, ticks: { callback: (value) => `${value}%` } },
        x: { grid: { display: false } },
      },
    },
  });
}

export function buildPot1Chart(canvas, raw = {}) {
  const entries = histogramEntries(raw, 0.2);
  return new Chart(canvas, {
    type: 'bar',
    data: {
      labels: entries.map((entry) => `${entry.key} equipos`),
      datasets: [
        {
          label: 'Frecuencia (%)',
          data: entries.map((entry) => Number(entry.pct.toFixed(2))),
          backgroundColor: entries.map((entry) => (entry.key >= 4 && entry.key <= 5 ? COLORS.purple : COLORS.purpleAlpha(0.3))),
          borderColor: COLORS.purple,
          borderWidth: 1,
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, ticks: { callback: (value) => `${value}%` } },
        x: { grid: { display: false } },
      },
    },
  });
}

export function buildTiesChart(canvas, raw = {}) {
  const entries = histogramEntries(raw, 0.1);
  return new Chart(canvas, {
    type: 'bar',
    data: {
      labels: entries.map((entry) => `${entry.key} ${entry.key === 1 ? 'equipo' : 'equipos'}`),
      datasets: [
        {
          label: 'Frecuencia (%)',
          data: entries.map((entry) => Number(entry.pct.toFixed(2))),
          backgroundColor: entries.map((entry) => (entry.key >= 3 ? COLORS.magentaAlpha(0.7) : COLORS.magentaAlpha(0.3))),
          borderColor: COLORS.magenta,
          borderWidth: 1,
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, ticks: { callback: (value) => `${value}%` } },
        x: { grid: { display: false } },
      },
    },
  });
}

export function getAvailablePointStudies(hpc) {
  return Object.keys(hpc)
    .filter((key) => key.startsWith('hist_posicion_') && key.endsWith('pts'))
    .map((key) => Number(key.replace('hist_posicion_', '').replace('pts', '')))
    .filter((value) => Number.isFinite(value))
    .sort((a, b) => a - b);
}

export function buildPointsStudyChart(canvas, hpc, points) {
  const raw = hpc[`hist_posicion_${points}pts`] || {};
  const entries = histogramEntries(raw, 0).filter((entry) => entry.key >= 1 && entry.key <= 36);

  return new Chart(canvas, {
    type: 'bar',
    data: {
      labels: entries.map((entry) => `Puesto ${entry.key}`),
      datasets: [
        {
          label: 'Probabilidad (%)',
          data: entries.map((entry) => Number(entry.pct.toFixed(2))),
          backgroundColor: entries.map((entry) => {
            if (entry.key <= 8) return COLORS.greenAlpha(0.7);
            if (entry.key <= 24) return COLORS.orangeAlpha(0.65);
            return 'rgba(239,68,68,0.55)';
          }),
          borderColor: entries.map((entry) => {
            if (entry.key <= 8) return COLORS.green;
            if (entry.key <= 24) return COLORS.orange;
            return COLORS.red;
          }),
          borderWidth: 1,
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        title: {
          display: true,
          text: `Puestos finales con exactamente ${points} puntos`,
          color: COLORS.cyan,
          font: { size: 14 },
        },
      },
      scales: {
        y: { beginAtZero: true, ticks: { callback: (value) => `${value}%` } },
        x: { grid: { display: false } },
      },
    },
  });
}

export function buildQualCurveChart(canvas, hpc) {
  const labels = [];
  const top8 = [];
  const top24 = [];

  for (let points = 0; points <= 24; points += 1) {
    labels.push(`${points} pts`);
    top8.push(hpc.prob_clasificacion_top8?.[String(points)] || 0);
    top24.push(hpc.prob_clasificacion_top24?.[String(points)] || 0);
  }

  return new Chart(canvas, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Clasificaci\u00f3n Top 8 (%)',
          data: top8,
          borderColor: COLORS.green,
          backgroundColor: COLORS.greenAlpha(0.12),
          fill: true,
          tension: 0.3,
          pointRadius: 3,
        },
        {
          label: 'Clasificaci\u00f3n Top 24 (%)',
          data: top24,
          borderColor: COLORS.magenta,
          backgroundColor: COLORS.magentaAlpha(0.12),
          fill: true,
          tension: 0.3,
          pointRadius: 3,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: 'top' } },
      scales: {
        y: { beginAtZero: true, max: 100, ticks: { callback: (value) => `${value}%` } },
      },
    },
  });
}

export function buildGapChart(canvas, raw = {}) {
  const entries = histogramEntries(raw, 0);
  return new Chart(canvas, {
    type: 'bar',
    data: {
      labels: entries.map((entry) => `${entry.key} pts`),
      datasets: [
        {
          label: 'Frecuencia (%)',
          data: entries.map((entry) => Number(entry.pct.toFixed(2))),
          backgroundColor: COLORS.cyan,
          borderColor: COLORS.cyan,
          borderWidth: 1,
          borderRadius: 4,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, ticks: { callback: (value) => `${value}%` } },
        x: { grid: { display: false } },
      },
    },
  });
}

export function buildTimelineChart(canvas, timeline = [], teamName = 'Equipo', color = '#0ea5e9') {
  const labels = timeline.map((row, index) => `J${index + 1}`);
  const accumulated = timeline.map((row) => row.pts_acumulado);
  const perMatch = timeline.map((row) => row.pts_jornada);
  const pointColors = timeline.map((row) => {
    if (row.resultado === 'V') return COLORS.green;
    if (row.resultado === 'E') return COLORS.orange;
    return COLORS.red;
  });

  return new Chart(canvas, {
    data: {
      labels,
      datasets: [
        {
          type: 'line',
          label: 'Puntos acumulados',
          data: accumulated,
          borderColor: color,
          backgroundColor: `${color}22`,
          fill: true,
          tension: 0.3,
          yAxisID: 'y',
        },
        {
          type: 'bar',
          label: 'Puntos de la jornada',
          data: perMatch,
          backgroundColor: pointColors,
          borderRadius: 4,
          yAxisID: 'y1',
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: 'bottom' },
        title: {
          display: true,
          text: `${teamName} - Evoluci\u00f3n jornada a jornada`,
          color: '#f1f5f9',
          font: { size: 13 },
        },
      },
      scales: {
        y: { beginAtZero: true, title: { display: true, text: 'Puntos acumulados' } },
        y1: {
          beginAtZero: true,
          max: 3,
          position: 'right',
          grid: { display: false },
          title: { display: true, text: 'Puntos de la jornada' },
        },
      },
    },
  });
}

export function getKeyInsights(hpc) {
  const prob8 = hpc.prob_clasificacion_top8 || {};
  const prob24 = hpc.prob_clasificacion_top24 || {};
  const ties = hpc.hist_empate_corte_24 || {};
  let top8Threshold = '?';
  let top24Threshold = '?';
  let top8High = '?';

  for (let points = 0; points <= 24; points += 1) {
    if (top8Threshold === '?' && (prob8[String(points)] || 0) >= 50) top8Threshold = points;
    if (top24Threshold === '?' && (prob24[String(points)] || 0) >= 50) top24Threshold = points;
    if (top8High === '?' && (prob8[String(points)] || 0) >= 99) top8High = points;
  }

  const tieRate = calculateTop24TieRate(ties).toFixed(1);
  const p14 = Number(prob8['14'] || 0).toFixed(1);
  const p15 = Number(prob8['15'] || 0).toFixed(1);
  const p9 = Number(prob24['9'] || 0).toFixed(1);
  const p10 = Number(prob24['10'] || 0).toFixed(1);

  return [
    {
      label: 'Umbral orientativo del top 8',
      text: `A partir de ${top8Threshold} puntos, la clasificaci\u00f3n directa pasa a ser m\u00e1s probable que improbable.`,
    },
    {
      label: 'Referencia alta del top 8',
      text: `Con ${top8High} puntos, la clasificaci\u00f3n directa aparece como muy frecuente en el agregado.`,
    },
    {
      label: 'Umbral orientativo del top 24',
      text: `A partir de ${top24Threshold} puntos, el acceso al top 24 pasa a ser m\u00e1s probable que la eliminaci\u00f3n.`,
    },
    {
      label: 'Empates m\u00faltiples',
      text: `En torno al ${tieRate}% de los casos aparecen empates de varios equipos en el corte del top 24.`,
    },
    {
      label: 'Comparaci\u00f3n 14-15 puntos',
      text: `Con 14 puntos, la probabilidad de top 8 es del ${p14}%; con 15 puntos, asciende al ${p15}%.`,
    },
    {
      label: 'Comparaci\u00f3n 9-10 puntos',
      text: `Con 9 puntos, la probabilidad de entrar en el top 24 es del ${p9}%; con 10 puntos, asciende al ${p10}%.`,
    },
  ];
}

export function getPotAverages(hpc) {
  const values = hpc.puntos_medios_por_bombo || {};
  return [1, 2, 3, 4].map((pot) => ({
    pot,
    value: values[String(pot)] ?? '--',
  }));
}
