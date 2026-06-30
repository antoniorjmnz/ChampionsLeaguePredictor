import { useMemo } from 'react';
import GraficaCanvas from './GraficaCanvas.jsx';
import TablaClasificacion from './TablaClasificacion.jsx';
import { buildTimelineChart } from '../lib/graficas.js';
import { cleanText } from '../lib/formato.js';
import { useDatosJson } from '../lib/useDatosJson.js';

function BloqueEscenario({ title, badge, tone = 'default', children }) {
  return (
    <div className="glass-panel section-gap">
      <div className="panel-header">
        <h2>{title}</h2>
        <span className={`badge badge-${tone}`}>{badge}</span>
      </div>
      {children}
    </div>
  );
}

function TablaPartidos({ timeline = [] }) {
  return (
    <div className="table-container table-scroll">
      <table className="historic-table">
        <thead>
          <tr>
            <th>J</th>
            <th>Rival</th>
            <th>Bombo</th>
            <th>Condici&oacute;n</th>
            <th>Marcador</th>
            <th>Puntos</th>
            <th>Acumulado</th>
          </tr>
        </thead>
        <tbody>
          {timeline.map((row, index) => (
            <tr key={`${row.rival}-${index}`}>
              <td>J{index + 1}</td>
              <td>{cleanText(row.rival)}</td>
              <td>B{row.bombo_rival}</td>
              <td>{row.es_local ? 'Local' : 'Visitante'}</td>
              <td>{row.goles_favor}-{row.goles_contra} ({row.resultado})</td>
              <td>{row.pts_jornada}</td>
              <td>{row.pts_acumulado}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ResumenResultados({ matches = [] }) {
  return (
    <div className="results-grid">
      {matches.map((match, index) => (
        <div key={`${match.local}-${match.visitante}-${index}`} className="result-chip">
          <span>{cleanText(match.local)}</span>
          <strong>{match.goles_l}-{match.goles_v}</strong>
          <span>{cleanText(match.visitante)}</span>
        </div>
      ))}
    </div>
  );
}

export default function CasosSimulacion() {
  const special = useDatosJson('/simulaciones_especiales.json');
  const anomalies = useDatosJson('/simulaciones_extremas_muestras.json');

  const scenarios = useMemo(() => special.data || {}, [special.data]);
  const anomalyData = useMemo(() => anomalies.data || {}, [anomalies.data]);

  if (special.loading || anomalies.loading) {
    return <div className="glass-panel text-panel"><p>Cargando simulaciones ilustrativas...</p></div>;
  }
  if (special.error || anomalies.error || !special.data || !anomalies.data) {
    return <div className="glass-panel text-panel"><p>No se han podido cargar las simulaciones ilustrativas.</p></div>;
  }

  const cisne = scenarios.cisne_negro;
  const muerte = scenarios.grupo_muerte;
  const ultima = scenarios.ultima_jornada;
  const empate = scenarios.empate_masivo;
  const extremo = scenarios.mundo_extremo;

  return (
    <>
      <div className="glass-panel text-panel">
        <p>
          Los histogramas muestran tendencias generales, pero no permiten ver con detalle algunos casos concretos. Por
          eso, en esta secci&oacute;n se recogen cinco escenarios ilustrativos y tres casos singulares con su
          clasificaci&oacute;n completa.
        </p>
        <div className="hpc-highlights">
          <ul>
            <li><span className="highlight">Simulador complementario:</span> estos escenarios se generan con un simulador local orientado a registrar informaci&oacute;n partido a partido.</li>
            <li><span className="highlight">Utilidad:</span> su objetivo es ayudar a interpretar el modelo, no sustituir al estudio HPC principal.</li>
            <li><span className="highlight">Lectura orientativa:</span> los escenarios 1, 2 y 4 permiten ver con m&aacute;s claridad algunas de las ideas principales del estudio.</li>
          </ul>
        </div>
      </div>

      <BloqueEscenario title="Escenario 1 - Clasificaci&oacute;n de un equipo del bombo 4 en el top 8" badge="Baja probabilidad" tone="success">
        <p className="panel-text">
          Este escenario muestra que un equipo de un bombo inferior puede alcanzar posiciones altas si enlaza buenos
          resultados y tiene un calendario favorable.
        </p>
        <div className="grid-2-cols">
          <div>
            <GraficaCanvas buildChart={(canvas) => buildTimelineChart(canvas, cisne.timeline, cleanText(cisne.protagonista.equipo), '#10b981')} deps={[cisne]} height={300} />
          </div>
          <div>
            <h3 className="section-title">Partidos del protagonista</h3>
            <TablaPartidos timeline={cisne.timeline} />
          </div>
        </div>
        <h3 className="section-title">Clasificaci&oacute;n final del torneo</h3>
        <TablaClasificacion rows={cisne.clasificacion} highlightTeam={cisne.protagonista.equipo} />
      </BloqueEscenario>

      <BloqueEscenario title="Escenario 2 - Eliminaci&oacute;n directa de un equipo del bombo 1" badge="Bombo 1 eliminado" tone="danger">
        <p className="panel-text">
          Este caso recoge la eliminaci&oacute;n directa de un equipo del bombo 1. Es un resultado menos frecuente que su
          clasificaci&oacute;n, pero puede darse seg&uacute;n el calendario y el rendimiento de ese torneo.
        </p>
        <div className="grid-2-cols">
          <div>
            <GraficaCanvas buildChart={(canvas) => buildTimelineChart(canvas, muerte.timeline, cleanText(muerte.victima.equipo), '#ef4444')} deps={[muerte]} height={300} />
          </div>
          <div>
            <h3 className="section-title">Otros equipos del bombo 1</h3>
            <TablaClasificacion rows={muerte.otros_b1 || []} />
          </div>
        </div>
        <h3 className="section-title">Clasificaci&oacute;n final del torneo</h3>
        <TablaClasificacion rows={muerte.clasificacion} highlightTeam={muerte.victima.equipo} />
      </BloqueEscenario>

      <BloqueEscenario title="Escenario 3 - Alta variaci&oacute;n en la jornada final" badge="Jornada final" tone="warning">
        <p className="panel-text">
          La jornada final puede alterar la situaci&oacute;n de varios equipos cuando los cortes est&aacute;n muy ajustados.
          Este ejemplo sirve para ver c&oacute;mo cambian las zonas de clasificaci&oacute;n con poco margen.
        </p>
        <div className="grid-2-cols">
          <div>
            <h3 className="section-title">Tabla antes de la jornada final</h3>
            <TablaClasificacion rows={ultima.tabla_j7} />
          </div>
          <div>
            <h3 className="section-title">Clasificaci&oacute;n final</h3>
            <TablaClasificacion rows={ultima.clasificacion_final} />
          </div>
        </div>
        <h3 className="section-title">Resultados de la jornada final</h3>
        <ResumenResultados matches={ultima.partidos_j8 || []} />
      </BloqueEscenario>

      <BloqueEscenario title="Escenario 4 - Empate amplio en el corte del top 24" badge="Desempate" tone="purple">
        <p className="panel-text">
          Este escenario muestra un empate amplio cerca del corte del top 24, donde varios equipos terminan con la misma
          puntuaci&oacute;n y la clasificaci&oacute;n depende del desempate aplicado por el modelo.
        </p>
        <TablaClasificacion rows={empate.clasificacion} />
      </BloqueEscenario>

      <BloqueEscenario title="Escenario 5 - Coexistencia de resultados extremos en un mismo torneo" badge="Escenario comparativo" tone="info">
        <p className="panel-text">
          Este torneo re&uacute;ne un l&iacute;der con la puntuaci&oacute;n m&aacute;s alta del escenario y un colista con la m&aacute;s
          baja. Resulta &uacute;til como contraste visual, aunque aporta menos que los escenarios centrados en cortes y
          desempates.
        </p>
        <div className="grid-2-cols">
          <div>
            <h3 className="section-title">Equipo con mayor puntuaci&oacute;n</h3>
            <TablaClasificacion rows={[extremo.lider]} />
          </div>
          <div>
            <h3 className="section-title">Equipo con menor puntuaci&oacute;n</h3>
            <TablaClasificacion rows={[extremo.colista]} />
          </div>
        </div>
        <h3 className="section-title">Clasificaci&oacute;n completa</h3>
        <TablaClasificacion rows={extremo.clasificacion} />
      </BloqueEscenario>

      <BloqueEscenario title="Escenario 6 - Clasificaci&oacute;n en el top 8 con puntuaci&oacute;n m&iacute;nima observada" badge="Caso singular" tone="warning">
        <p className="panel-text">{anomalyData.min_pts_top8.descripcion}</p>
        <TablaClasificacion rows={anomalyData.min_pts_top8.clasificacion} highlightTeam={anomalyData.min_pts_top8.protagonista} />
      </BloqueEscenario>

      <BloqueEscenario title="Escenario 7 - Eliminaci&oacute;n con puntuaci&oacute;n alta" badge="Caso singular" tone="danger">
        <p className="panel-text">{anomalyData.max_pts_eliminado.descripcion}</p>
        <TablaClasificacion rows={anomalyData.max_pts_eliminado.clasificacion} highlightTeam={anomalyData.max_pts_eliminado.protagonista} />
      </BloqueEscenario>

      <BloqueEscenario title="Escenario 8 - Empate amplio en el corte" badge="Caso singular" tone="purple">
        <p className="panel-text">{anomalyData.empate_extremo.descripcion}</p>
        <TablaClasificacion rows={anomalyData.empate_extremo.clasificacion} />
      </BloqueEscenario>
    </>
  );
}
