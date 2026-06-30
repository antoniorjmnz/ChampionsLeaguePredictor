import { useState } from 'react';
import TablaClasificacion from './TablaClasificacion.jsx';

const DATASET_COMPLETO_URL = '';
const CLASIFICACIONES_URL = '';

export default function ConsultaSimulaciones() {
  const [status, setStatus] = useState('');
  const [simulations, setSimulations] = useState(null);
  const [selected, setSelected] = useState(null);
  const [inputValue, setInputValue] = useState('1');
  const resources = [
    {
      title: 'Dataset completo',
      typeLabel: 'CSV principal',
      description:
        'Archivo CSV con los calendarios y partidos generados en la fase previa. Permite revisar los datos de partida de cada simulaci\u00f3n.',
      buttonLabel: 'Abrir dataset completo',
      href: DATASET_COMPLETO_URL,
      variant: 'primary'
    },
    {
      title: 'Clasificaciones consolidadas',
      typeLabel: 'CSV procesado',
      description:
        'Archivo CSV con las clasificaciones finales ya procesadas. Es el recurso que recoge la salida utilizada en el an\u00e1lisis estad\u00edstico.',
      buttonLabel: 'Abrir clasificaciones',
      href: CLASIFICACIONES_URL,
      variant: 'secondary'
    }
  ];

  async function ensureData() {
    if (simulations) return simulations;
    setStatus('Cargando simulaciones de la muestra...');
    const response = await fetch('/data/simulaciones_muestras.json');
    if (!response.ok) {
      throw new Error('No se ha podido cargar la muestra');
    }
    const data = await response.json();
    setSimulations(data);
    setStatus(`${data.length.toLocaleString('es-ES')} simulaciones cargadas`);
    return data;
  }

  async function searchSimulation(id) {
    if (!Number.isInteger(id) || id < 1 || id > 22000) {
      setStatus('Introduce un n\u00famero del 1 al 22.000');
      return;
    }
    try {
      const data = await ensureData();
      const found = data[id - 1];
      if (!found) {
        setStatus('Simulaci\u00f3n no encontrada');
        return;
      }
      setSelected(found);
      setStatus('');
    } catch (error) {
      setStatus(error.message);
    }
  }

  function renderAccessButton(label, href, variant = 'primary') {
    const className = `query-button query-button-${variant}${href ? ' dataset-link' : ''}`;

    if (href) {
      return (
        <a className={className} href={href} target="_blank" rel="noreferrer">
          {label}
        </a>
      );
    }

    return (
      <button type="button" className={className} disabled>
        {label}
      </button>
    );
  }

  return (
    <>
      <div className="glass-panel">
        <div className="panel-header">
          <h2>Explorador de simulaciones</h2>
          <span className="badge">22.000 simulaciones de muestra</span>
        </div>
        <p className="panel-text">
          Consulta la clasificaci&oacute;n completa de una muestra publicada de <strong>22.000 simulaciones</strong>,
          extra&iacute;da del estudio principal. Introduce un n&uacute;mero del <strong>1 al 22.000</strong> o utiliza el acceso
          aleatorio.
        </p>
        <div className="query-controls">
          <input
            type="number"
            min="1"
            max="22000"
            value={inputValue}
            onChange={(event) => setInputValue(event.target.value)}
            className="query-input"
          />
          <button type="button" className="query-button query-button-primary" onClick={() => searchSimulation(Number(inputValue))}>
            Buscar
          </button>
          <button
            type="button"
            className="query-button query-button-secondary"
            onClick={() => {
              const randomId = Math.floor(Math.random() * 22000) + 1;
              setInputValue(String(randomId));
              searchSimulation(randomId);
            }}
          >
            Aleatoria
          </button>
          <span className="query-status">{status}</span>
        </div>
        {selected && (
          <>
            <div className="query-title">Simulaci&oacute;n #{selected.id.toLocaleString('es-ES')}</div>
            <TablaClasificacion rows={selected.clasificacion} />
          </>
        )}
      </div>

      <div className="glass-panel section-gap">
        <h2>Recursos asociados al estudio</h2>
        <div className="resource-list">
          {resources.map((resource) => (
            <article className="resource-row" key={resource.title}>
              <div className="resource-copy">
                <span className="resource-format">{resource.typeLabel}</span>
                <h3 className="resource-title">{resource.title}</h3>
                <p className="resource-text">{resource.description}</p>
                {!resource.href && <p className="resource-text">Enlace pendiente de publicaci&oacute;n.</p>}
              </div>
              <div className="resource-cta">
                {renderAccessButton(resource.buttonLabel, resource.href, resource.variant)}
              </div>
            </article>
          ))}
        </div>
      </div>
    </>
  );
}
