import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.resolve(__dirname, '..', '..');
const publicDirs = [
  path.join(rootDir, 'webapp_resultados'),
  path.join(rootDir, 'webapp_tfg', 'public'),
];

const BOMBOS = {
  'Manchester City': 1,
  'Real Madrid': 1,
  'Bayern M\u00fcnchen': 1,
  'Paris Saint-Germain': 1,
  'Liverpool': 1,
  'Inter': 1,
  'Chelsea': 1,
  'Borussia Dortmund': 1,
  'Barcelona': 1,
  'Arsenal': 2,
  'Bayer Leverkusen': 2,
  'Atl\u00e9tico de Madrid': 2,
  'Benfica': 2,
  'Atalanta': 2,
  'Villarreal': 2,
  'Juventus': 2,
  'Eintracht Frankfurt': 2,
  'Club Brugge': 2,
  'Tottenham': 3,
  'PSV': 3,
  'Ajax': 3,
  'Napoli': 3,
  'Sporting CP': 3,
  'Olympiacos': 3,
  'Slavia Praha': 3,
  'Bodo/Glimt': 3,
  'Marseille': 3,
  'FC Copenhagen': 4,
  'Monaco': 4,
  'Galatasaray': 4,
  'Union Saint-Gilloise': 4,
  'Qarabag': 4,
  'Athletic Club': 4,
  'Newcastle': 4,
  'Pafos': 4,
  'Kairat Almaty': 4,
};

const ALIASES = {
  'Bayern Munich': 'Bayern M\u00fcnchen',
  'Bayern MÃ¼nchen': 'Bayern M\u00fcnchen',
  'Atletico Madrid': 'Atl\u00e9tico de Madrid',
  'AtlÃ©tico de Madrid': 'Atl\u00e9tico de Madrid',
  'Man City': 'Manchester City',
  PSG: 'Paris Saint-Germain',
  'Real Madrid CF': 'Real Madrid',
  Copenhagen: 'FC Copenhagen',
  'Kairat Alma': 'Kairat Almaty',
  'Eintracht Frankfu': 'Eintracht Frankfurt',
};

function sourcePath(filename) {
  for (const dir of [...publicDirs].reverse()) {
    const fullPath = path.join(dir, filename);
    if (fs.existsSync(fullPath)) {
      return fullPath;
    }
  }
  throw new Error(`No se encuentra ${filename}`);
}

function loadJson(filename) {
  return JSON.parse(fs.readFileSync(sourcePath(filename), 'utf8'));
}

function writeToAll(filename, payload) {
  for (const dir of publicDirs) {
    fs.mkdirSync(dir, { recursive: true });
    const fullPath = path.join(dir, filename);
    fs.writeFileSync(fullPath, `${JSON.stringify(payload, null, 2)}\n`, 'utf8');
    console.log(`Actualizado: ${fullPath}`);
  }
}

function normalizeTeam(team) {
  if (team == null) return null;
  const clean = String(team).replace(/\d+$/u, '').trim();
  if (BOMBOS[clean]) return clean;
  if (ALIASES[clean]) return ALIASES[clean];

  const lowered = clean.toLocaleLowerCase('es-ES');
  for (const [alias, canonical] of Object.entries(ALIASES)) {
    if (alias.toLocaleLowerCase('es-ES') === lowered) return canonical;
  }
  for (const canonical of Object.keys(BOMBOS)) {
    if (canonical.toLocaleLowerCase('es-ES') === lowered) return canonical;
  }
  return null;
}

function sanitizeIntHistogram(raw, minKey, maxKey) {
  const cleaned = Object.entries(raw ?? {})
    .map(([key, value]) => [Number(key), Number(value)])
    .filter(([key, value]) => Number.isInteger(key) && key >= minKey && key <= maxKey && Number.isFinite(value) && value > 0)
    .sort((a, b) => a[0] - b[0]);

  return Object.fromEntries(cleaned.map(([key, value]) => [String(key), value]));
}

function sanitizePercentMap(raw, minKey, maxKey) {
  const cleaned = Object.entries(raw ?? {})
    .map(([key, value]) => [Number(key), Number(value)])
    .filter(([key, value]) => Number.isInteger(key) && key >= minKey && key <= maxKey && Number.isFinite(value) && value >= 0 && value <= 100)
    .sort((a, b) => a[0] - b[0]);

  return Object.fromEntries(cleaned.map(([key, value]) => [String(key), Number(value.toFixed(4))]));
}

function sanitizeTeamRanking(entries) {
  const ranking = [];
  const seen = new Set();

  for (const entry of entries ?? []) {
    const team = normalizeTeam(entry.team);
    const avgPts = Number(entry.avg_pts);
    if (!team || seen.has(team) || !Number.isFinite(avgPts)) continue;
    ranking.push({ team, avg_pts: Number(avgPts.toFixed(2)) });
    seen.add(team);
  }

  ranking.sort((a, b) => b.avg_pts - a.avg_pts);
  return ranking;
}

function sanitizeProbPorEquipo(raw) {
  const cleaned = {};

  for (const [teamName, stats] of Object.entries(raw ?? {})) {
    const team = normalizeTeam(teamName);
    if (!team || cleaned[team]) continue;
    cleaned[team] = {
      bombo: BOMBOS[team],
      pct_top8: Number(Number(stats.pct_top8 ?? 0).toFixed(3)),
      pct_top24: Number(Number(stats.pct_top24 ?? 0).toFixed(3)),
      pct_eliminado: Number(Number(stats.pct_eliminado ?? 0).toFixed(3)),
    };
  }

  return Object.fromEntries(
    Object.entries(cleaned).sort((a, b) => {
      const potDiff = a[1].bombo - b[1].bombo;
      return potDiff || a[0].localeCompare(b[0], 'es');
    }),
  );
}

function sanitizeExtreme(raw, totalSimulations, options = {}) {
  if (!raw || typeof raw !== 'object') return null;
  const team = normalizeTeam(raw.equipo);
  const pts = Number(raw.pts);
  const simId = Number(raw.sim_id);
  if (!team || !Number.isInteger(pts) || pts < 0 || pts > 24) return null;
  if (!Number.isInteger(simId) || simId < 1 || simId > totalSimulations) return null;

  const cleaned = { pts, sim_id: simId, equipo: team };

  if (options.includeRank) {
    const rk = Number(raw.rk);
    if (!Number.isInteger(rk)) return null;
    if (options.minRank && rk < options.minRank) return null;
    if (options.maxRank && rk > options.maxRank) return null;
    cleaned.rk = rk;
  }

  return cleaned;
}

function sanitizeSamples(samples) {
  const cleaned = {};

  for (const [simId, rows] of Object.entries(samples ?? {})) {
    cleaned[simId] = (rows ?? [])
      .map((row) => {
        const team = normalizeTeam(row.team);
        const rk = Number(row.rk);
        const pts = Number(row.pts);
        const pot = Number(row.pot ?? (team ? BOMBOS[team] : NaN));

        if (!team || !Number.isInteger(rk) || rk < 1 || rk > 36) return null;
        if (!Number.isInteger(pts) || pts < 0 || pts > 24) return null;
        if (!Number.isInteger(pot) || pot < 1 || pot > 4) return null;

        return { rk, team, pts, pot };
      })
      .filter(Boolean);
  }

  return cleaned;
}

function sanitizeDashboard(data) {
  const cleaned = structuredClone(data);
  cleaned.averages = cleaned.averages ?? {};
  cleaned.averages.team_ranking = sanitizeTeamRanking(cleaned.averages.team_ranking);
  if (cleaned.samples) cleaned.samples = sanitizeSamples(cleaned.samples);
  return cleaned;
}

function sanitizeHistogramas(data) {
  const cleaned = structuredClone(data);
  const totalSimulations = Number(cleaned.metadata_v2?.total_simulaciones ?? 0);

  cleaned.hist_corte_8 = sanitizeIntHistogram(cleaned.hist_corte_8, 0, 24);
  cleaned.hist_corte_24 = sanitizeIntHistogram(cleaned.hist_corte_24, 0, 24);
  cleaned.hist_pot1_top8 = sanitizeIntHistogram(cleaned.hist_pot1_top8, 0, 8);
  cleaned.hist_pot4_top24 = sanitizeIntHistogram(cleaned.hist_pot4_top24, 0, 24);
  cleaned.hist_empate_corte_24 = sanitizeIntHistogram(cleaned.hist_empate_corte_24, 1, 36);
  cleaned.hist_gap_8_9 = sanitizeIntHistogram(cleaned.hist_gap_8_9, 0, 24);
  cleaned.hist_pts_puesto1 = sanitizeIntHistogram(cleaned.hist_pts_puesto1, 0, 24);
  cleaned.hist_pts_puesto36 = sanitizeIntHistogram(cleaned.hist_pts_puesto36, 0, 24);
  cleaned.prob_clasificacion_top8 = sanitizePercentMap(cleaned.prob_clasificacion_top8, 0, 24);
  cleaned.prob_clasificacion_top24 = sanitizePercentMap(cleaned.prob_clasificacion_top24, 0, 24);
  cleaned.prob_por_equipo = sanitizeProbPorEquipo(cleaned.prob_por_equipo);

  for (const key of Object.keys(cleaned)) {
    if (key.startsWith('hist_posicion_') && key.endsWith('pts')) {
      cleaned[key] = sanitizeIntHistogram(cleaned[key], 1, 36);
    }
  }

  if (cleaned.metadata_v2) {
    cleaned.metadata_v2.min_pts_top8 = sanitizeExtreme(cleaned.metadata_v2.min_pts_top8, totalSimulations);
    cleaned.metadata_v2.max_pts_eliminado = sanitizeExtreme(cleaned.metadata_v2.max_pts_eliminado, totalSimulations, {
      includeRank: true,
      minRank: 25,
      maxRank: 36,
    });
  }

  return cleaned;
}

const dashboard = sanitizeDashboard(loadJson('estadisticas_dashboard.json'));
const histogramas = sanitizeHistogramas(loadJson('histogramas_crudos_v2.json'));

writeToAll('estadisticas_dashboard.json', dashboard);
writeToAll('histogramas_crudos_v2.json', histogramas);
