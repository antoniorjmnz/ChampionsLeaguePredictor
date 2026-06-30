import { useMemo, useState } from 'react';
import GraficaCanvas from './GraficaCanvas.jsx';
import {
  buildGapChart,
  buildHpcCutChart,
  buildPointsStudyChart,
  buildPot1Chart,
  buildQualCurveChart,
  buildTiesChart,
  getAvailablePointStudies,
  getKeyInsights,
  getPotAverages,
} from '../lib/graficas.js';
import { useDatosJson } from '../lib/useDatosJson.js';
import { formatPercent } from '../lib/formato.js';

export default function EstudioHPC() {
  const { data, loading, error } = useDatosJson('/histogramas_crudos_v2.json');
  const [selectedPoints, setSelectedPoints] = useState(15);

  const availablePoints = useMemo(() => (data ? getAvailablePointStudies(data) : [15]), [data]);
  const insights = useMemo(() => (data ? getKeyInsights(data) : []), [data]);
  const pointSummary = useMemo(() => {
    if (!data) return null;
    const key = `hist_posicion_${selectedPoints}pts`;
    const raw = data[key] || {};
    const entries = Object.entries(raw)
      .map(([position, count]) => ({ position: Number(position), count: Number(count) }))
      .filter((entry) => entry.position >= 1 && entry.position <= 36 && entry.count > 0);
    const total = entries.reduce((sum, entry) => sum + entry.count, 0);
    if (!total) return null;
    const top8 = entries.filter((entry) => entry.position <= 8).reduce((sum, entry) => sum + entry.count, 0);
    const top24 = entries.filter((entry) => entry.position > 8 && entry.position <= 24).reduce((sum, entry) => sum + entry.count, 0);
    const eliminated = entries.filter((entry) => entry.position > 24).reduce((sum, entry) => sum + entry.count, 0);
    const mode = entries.reduce((best, entry) => (entry.count > best.count ? entry : best), entries[0]);
    return {
      top8: (top8 / total) * 100,
      top24: (top24 / total) * 100,
      eliminated: (eliminated / total) * 100,
      mode,
    };
  }, [data, selectedPoints]);

  if (loading) {
    return (
      <div className="glass-panel text-panel">
        <p>Cargando m&eacute;tricas del estudio HPC...</p>
      </div>
    );
  }
  if (error || !data) {
    return (
      <div className="glass-panel text-panel">
        <p>No se han podido cargar los datos del estudio HPC.</p>
      </div>
    );
  }

  const potAverages = getPotAverages(data);

  return (
    <>
      <div className="glass-panel text-panel">
        <h2>An&aacute;lisis estad&iacute;stico del estudio HPC</h2>
        <p>
          Esta pesta&ntilde;a resume los resultados del estudio ejecutado en H&eacute;rcules. El inter&eacute;s principal
          est&aacute; en los umbrales de clasificaci&oacute;n, la presencia de empates y la influencia del bombo en la
          clasificaci&oacute;n final.
        </p>
        <p>
          En esta pesta&ntilde;a se analiza la <strong>clasificaci&oacute;n final</strong> de cada simulaci&oacute;n. Los
          partidos sirven para generar esa clasificaci&oacute;n, pero las m&eacute;tricas publicadas se calculan sobre
          posiciones, puntos de corte y distribuciones finales.
        </p>
        <p>
          El experimento se plante&oacute; con un objetivo de 10.000.000 de calendarios, y el postproceso final dej&oacute;
          una muestra de 9.996.757 simulaciones v&aacute;lidas tras descartar 9 casos incoherentes. Cada simulaci&oacute;n
          produce una clasificaci&oacute;n final completa, que es la base del an&aacute;lisis mostrado aqu&iacute;.
        </p>
        <div className="hpc-highlights">
          <ul>
            <li><span className="highlight">Zona 14-15 puntos:</span> en esa franja se concentra una parte importante de la duda por entrar en el top 8.</li>
            <li><span className="highlight">Empates en el top 24:</span> en torno al puesto 24 aparecen bastantes empates entre varios equipos.</li>
            <li><span className="highlight">Papel del bombo:</span> el bombo inicial sigue teniendo bastante influencia en el rendimiento medio.</li>
            <li><span className="highlight">Interpretaci&oacute;n:</span> estas gr&aacute;ficas describen tendencias generales del formato y ayudan a contextualizar los cortes, los empates y las diferencias entre bombos.</li>
          </ul>
        </div>
      </div>

      <div className="grid-2-cols section-gap">
        <div className="glass-panel">
          <div className="panel-header"><h2>Histograma: puntos del 8.&ordm; clasificado</h2><span className="badge">Chart.js</span></div>
          <p className="panel-text">
            Muestra con qu&eacute; frecuencia cada puntuaci&oacute;n aparece como corte de acceso directo al top 8.
          </p>
          <GraficaCanvas buildChart={(canvas) => buildHpcCutChart(canvas, data.hist_corte_8, 'Puntos del octavo clasificado', '#0ea5e9', [15])} deps={[data]} height={320} />
        </div>
        <div className="glass-panel">
          <div className="panel-header"><h2>Histograma: puntos del 24.&ordm; clasificado</h2><span className="badge">Chart.js</span></div>
          <p className="panel-text">
            Resume los valores que suelen marcar el l&iacute;mite de continuidad dentro del top 24.
          </p>
          <GraficaCanvas buildChart={(canvas) => buildHpcCutChart(canvas, data.hist_corte_24, 'Puntos del vigesimocuarto clasificado', '#f59e0b', [9, 10])} deps={[data]} height={320} />
        </div>
        <div className="glass-panel">
          <div className="panel-header"><h2>Presencia del bombo 1 en el top 8</h2><span className="badge">Chart.js</span></div>
          <p className="panel-text">
            Indica cu&aacute;ntos equipos del bombo 1 consiguen entrar en el top 8 en cada simulaci&oacute;n.
          </p>
          <GraficaCanvas buildChart={(canvas) => buildPot1Chart(canvas, data.hist_pot1_top8)} deps={[data]} height={320} />
        </div>
        <div className="glass-panel">
          <div className="panel-header"><h2>Equipos con la puntuaci&oacute;n del 24.&ordm; clasificado</h2><span className="badge">Chart.js</span></div>
          <p className="panel-text">
            Refleja cu&aacute;ntos equipos comparten la puntuaci&oacute;n del 24.&ordm;; si aparece 1 equipo, no hubo empate en ese corte.
          </p>
          <GraficaCanvas buildChart={(canvas) => buildTiesChart(canvas, data.hist_empate_corte_24)} deps={[data]} height={320} />
        </div>
      </div>

      <div className="glass-panel section-gap">
        <div className="panel-header">
          <h2>Distribuci&oacute;n de posici&oacute;n final seg&uacute;n la puntuaci&oacute;n obtenida</h2>
          <select className="custom-select" value={selectedPoints} onChange={(event) => setSelectedPoints(Number(event.target.value))}>
            {availablePoints.map((pts) => <option key={pts} value={pts}>{pts} puntos</option>)}
          </select>
        </div>
        <p className="panel-text">
          Esta gr&aacute;fica muestra la distribuci&oacute;n del puesto final de un equipo que acumula exactamente la
          puntuaci&oacute;n seleccionada. Permite observar si esa cifra se asocia con acceso al top 8, continuidad
          en el top 24 o eliminaci&oacute;n.
        </p>
        <GraficaCanvas buildChart={(canvas) => buildPointsStudyChart(canvas, data, selectedPoints)} deps={[data, selectedPoints]} height={420} />
        {pointSummary && (
          <div className="hpc-highlights">
            <ul>
              <li><span className="highlight">Con {selectedPoints} puntos:</span> <strong>{formatPercent(pointSummary.top8)}%</strong> alcanza el top 8.</li>
              <li><span className="highlight">Continuidad en el top 24:</span> <strong>{formatPercent(pointSummary.top24)}%</strong> permanece en competici&oacute;n.</li>
              <li><span className="highlight">Eliminaci&oacute;n:</span> <strong>{formatPercent(pointSummary.eliminated)}%</strong> queda fuera.</li>
              <li><span className="highlight">Posici&oacute;n m&aacute;s frecuente:</span> puesto <strong>{pointSummary.mode.position}</strong>.</li>
            </ul>
          </div>
        )}
      </div>

      <div className="glass-panel section-gap">
        <div className="panel-header"><h2>Curva de probabilidad de clasificaci&oacute;n seg&uacute;n la puntuaci&oacute;n</h2><span className="badge">Derivado</span></div>
        <p className="panel-text">
          Probabilidad acumulada de clasificarse al top 8 o al top 24 en funci&oacute;n de los puntos obtenidos,
          calculada a partir de los histogramas agregados de corte.
        </p>
        <GraficaCanvas buildChart={(canvas) => buildQualCurveChart(canvas, data)} deps={[data]} height={420} />
      </div>

      <div className="glass-panel section-gap">
        <h2>Observaciones del an&aacute;lisis</h2>
        <div className="hpc-highlights">
          <ul>{insights.map((item) => <li key={item.label}><span className="highlight">{item.label}:</span> {item.text}</li>)}</ul>
        </div>
      </div>

      <div className="glass-panel section-gap">
        <div className="panel-header"><h2>Brecha de puntos entre el 8.&ordm; y el 9.&ordm; clasificado</h2><span className="badge">An&aacute;lisis HPC</span></div>
        <p className="panel-text">
          Diferencia de puntos entre el &uacute;ltimo clasificado directo al top 8 y el primero que pasa al top 24.
          Esta gr&aacute;fica ayuda a visualizar con qu&eacute; frecuencia el corte superior se resuelve por empate o por
          ventaja m&iacute;nima.
        </p>
        <GraficaCanvas buildChart={(canvas) => buildGapChart(canvas, data.hist_gap_8_9)} deps={[data]} height={320} />
      </div>

      <div className="glass-panel section-gap">
        <h2>Puntuaci&oacute;n media por bombo</h2>
        <p className="panel-text">Promedio de puntos obtenidos por los equipos de cada bombo en la muestra agregada analizada.</p>
        <div className="pot-average-grid">
          {potAverages.map((pot) => (
            <div key={pot.pot} className="pot-average-card">
              <div className={`bombo-${pot.pot}`}>Bombo {pot.pot}</div>
              <div className="pot-average-value">{pot.value} pts</div>
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
