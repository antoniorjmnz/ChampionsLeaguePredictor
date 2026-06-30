import GraficaCanvas from './GraficaCanvas.jsx';
import { useDatosJson } from '../lib/useDatosJson.js';
import { buildDistributionHistogramChart, buildPotDistributionChart, calculateTop24TieRate } from '../lib/graficas.js';
import { formatNumber, formatPercent } from '../lib/formato.js';

function LoadingPanel({ text }) {
  return (
    <div className="glass-panel text-panel">
      <p>{text}</p>
    </div>
  );
}

export default function ResumenGeneral() {
  const dashboard = useDatosJson('/estadisticas_dashboard.json');
  const hpc = useDatosJson('/histogramas_crudos_v2.json');

  if (dashboard.loading) {
    return <LoadingPanel text="Cargando resumen global del estudio..." />;
  }

  if (dashboard.error || !dashboard.data) {
    return <LoadingPanel text="No se ha podido cargar el resumen global." />;
  }

  const tieRate = hpc.data ? calculateTop24TieRate(hpc.data.hist_empate_corte_24) : null;
  const distributions = dashboard.data.distributions || {};

  return (
    <>
      <div className="glass-panel text-panel">
        <h2>Resumen estad&iacute;stico - Fase de liga UEFA Champions League</h2>
        <p>
          En este apartado se resume el estudio de simulaci&oacute;n Monte Carlo realizado sobre la nueva fase de liga
          de la UEFA Champions League (36 equipos y 8 partidos por club). El objetivo principal es analizar la
          <strong> clasificaci&oacute;n final</strong> que se obtiene en cada simulaci&oacute;n para estimar los puntos de corte,
          las diferencias entre bombos y el efecto de los desempates en el acceso al top 8 y al top 24.
        </p>
        <p>
          Por tanto, el estudio no se centra en partidos aislados, sino en ver c&oacute;mo se reparten las posiciones
          finales y los puntos de corte cuando se observan conjuntamente todas las clasificaciones de la muestra.
        </p>
        <div className="hpc-highlights">
          <ul>
            <li><span className="highlight">Umbral del top 8:</span> el acceso directo a octavos se concentra en torno a <strong>15 puntos</strong>.</li>
            <li><span className="highlight">Umbral del top 24:</span> la pelea por la continuidad se agrupa sobre todo alrededor de <strong>9 y 10 puntos</strong>.</li>
            <li><span className="highlight">Tendencia del bombo 1:</span> el primer bombo aparece con m&aacute;s frecuencia en las posiciones altas.</li>
            <li><span className="highlight">Interpretaci&oacute;n:</span> los resultados deben leerse como tendencias generales del formato, no como predicciones exactas por equipo.</li>
          </ul>
        </div>
      </div>

      <div className="grid-layout section-gap">
        <div className="glass-panel stats-card fade-in">
          <div className="stat-icon">Top 8</div>
          <h3>Acceso directo al top 8</h3>
          <p className="stat-value">{dashboard.data.averages.cut_top8} <span className="unit">pts</span></p>
          <p className="stat-desc">Media del corte observada en la muestra principal</p>
        </div>
        <div className="glass-panel stats-card fade-in delay-1">
          <div className="stat-icon">Top 24</div>
          <h3>Corte del top 24</h3>
          <p className="stat-value">{dashboard.data.averages.cut_top24} <span className="unit">pts</span></p>
          <p className="stat-desc">Zona en la que los desempates tienen bastante peso</p>
        </div>
        <div className="glass-panel stats-card fade-in delay-2">
          <div className="stat-icon">Empate</div>
          <h3>Empates en el corte del top 24</h3>
          <p className="stat-value">{tieRate !== null ? formatPercent(tieRate) : '--'} <span className="unit">%</span></p>
          <p className="stat-desc">Frecuencia aproximada de empates de varios equipos en la frontera 24-25</p>
        </div>
      </div>

      <div className="glass-panel section-gap">
        <div className="panel-header">
          <h2>Distribuci&oacute;n de puntos en los cortes (8 y 24)</h2>
          <span className="badge">Histograma</span>
        </div>
        <p className="panel-text">
          El histograma muestra la frecuencia con la que cada puntuaci&oacute;n act&uacute;a como corte exacto para los
          puestos 8 y 24 dentro de la clasificaci&oacute;n final. En conjunto, la gr&aacute;fica permite ver en qu&eacute;
          valores suelen moverse ambos umbrales.
        </p>
        <GraficaCanvas buildChart={(canvas) => buildDistributionHistogramChart(canvas, distributions)} deps={[distributions]} height={320} />
      </div>

      <div className="grid-2-cols section-gap">
        <div className="glass-panel">
          <div className="panel-header">
            <h2>Distribuci&oacute;n del top 8 por bombo</h2>
            <span className="badge">Donut</span>
          </div>
          <p className="panel-text">
            Esta visualizaci&oacute;n resume cu&aacute;ntas plazas del top 8 suelen concentrarse en cada bombo dentro de la
            clasificaci&oacute;n final. La idea principal es comparar qu&eacute; bombos aparecen con m&aacute;s frecuencia en
            las posiciones altas.
          </p>
          <GraficaCanvas
            buildChart={(canvas) => buildPotDistributionChart(canvas, distributions.pot_distribution_top8)}
            deps={[distributions]}
            height={320}
          />
        </div>

        <div className="glass-panel">
          <h2>Resumen por bombo</h2>
          <div className="hpc-highlights">
            <ul>
              <li><span className="highlight">Bombo 1:</span> suele concentrar una parte importante de los accesos directos al top 8.</li>
              <li><span className="highlight">Bombo 2:</span> mantiene opciones de quedar arriba, aunque ya aparece m&aacute;s cerca de la zona intermedia.</li>
              <li><span className="highlight">Bombo 3:</span> depende m&aacute;s del calendario concreto y del peso de los desempates.</li>
              <li><span className="highlight">Bombo 4:</span> lo m&aacute;s habitual es pelear por entrar en el top 24; llegar al top 8 es menos frecuente.</li>
            </ul>
          </div>
          <p className="data-note">
            Simulaciones completas analizadas: <strong>{formatNumber(dashboard.data.metadata.total_simulations)}</strong>.
          </p>
          <p className="data-note">
            Cada simulaci&oacute;n termina en una clasificaci&oacute;n final completa, y sobre esa salida se calculan los
            puntos de corte y las distribuciones de posiciones.
          </p>
        </div>
      </div>
    </>
  );
}
