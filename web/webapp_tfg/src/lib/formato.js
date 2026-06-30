const REPLACEMENTS = [
  ['Ã¡', 'á'],
  ['Ã©', 'é'],
  ['Ã­', 'í'],
  ['Ã³', 'ó'],
  ['Ãº', 'ú'],
  ['Ã', 'Á'],
  ['Ã‰', 'É'],
  ['Ã', 'Í'],
  ['Ã“', 'Ó'],
  ['Ãš', 'Ú'],
  ['Ã±', 'ñ'],
  ['Ã‘', 'Ñ'],
  ['Ã¼', 'ü'],
  ['Ãœ', 'Ü'],
  ['â€“', '–'],
  ['â€”', '—'],
  ['Â·', '·'],
  ['Âº', 'º'],
  ['Âª', 'ª'],
  ['HÃ©rcules', 'Hércules'],
  ['MÃ¼nchen', 'München'],
  ['AtlÃ©tico', 'Atlético'],
  ['AnÃ¡lisis', 'Análisis'],
  ['clasificaciÃ³n', 'clasificación'],
  ['puntuaciÃ³n', 'puntuación'],
  ['secciÃ³n', 'sección'],
  ['informaciÃ³n', 'información'],
  ['funciÃ³n', 'función'],
  ['BÃºsqueda', 'Búsqueda'],
];

export function cleanText(value) {
  if (value === null || value === undefined) return '';
  let text = String(value);
  REPLACEMENTS.forEach(([from, to]) => {
    text = text.split(from).join(to);
  });
  return text;
}

export function formatNumber(value) {
  return Number(value || 0).toLocaleString('es-ES');
}

export function formatPercent(value, digits = 1) {
  return Number(value || 0).toFixed(digits);
}

export function zoneLabel(zone) {
  if (zone === 'top8') return 'Top 8';
  if (zone === 'playoff') return 'Top 24';
  return 'Eliminado';
}

export function zoneClassName(zone) {
  if (zone === 'top8') return 'zone-top8';
  if (zone === 'playoff') return 'zone-playoff';
  return 'zone-elim';
}

export function bomboClassName(bombo) {
  return `bombo-${bombo}`;
}
