import { useMemo, useState } from 'react';
import Cabecera from './components/Cabecera.jsx';
import ResumenGeneral from './components/ResumenGeneral.jsx';
import EstudioHPC from './components/EstudioHPC.jsx';
import CasosSimulacion from './components/CasosSimulacion.jsx';
import ConsultaSimulaciones from './components/ConsultaSimulaciones.jsx';
import Metodologia from './components/Metodologia.jsx';

const TABS = [
  { id: 'global', label: 'Clasificación global' },
  { id: 'hpc', label: 'Estudio académico HPC' },
  { id: 'simulaciones', label: 'Simulaciones de caso extremo' },
  { id: 'consulta', label: 'Consulta de simulaciones' },
  { id: 'about', label: 'Metodología' },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('global');

  const tabContent = useMemo(() => {
    switch (activeTab) {
      case 'hpc':
        return <EstudioHPC />;
      case 'simulaciones':
        return <CasosSimulacion />;
      case 'consulta':
        return <ConsultaSimulaciones />;
      case 'about':
        return <Metodologia />;
      case 'global':
      default:
        return <ResumenGeneral />;
    }
  }, [activeTab]);

  return (
    <>
      <div className="background-overlay" />
      <Cabecera />
      <main className="dashboard-container">
        <nav className="tabs" aria-label="Navegación principal">
          {TABS.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={`tab-btn ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => setActiveTab(tab.id)}
            >
              {tab.label}
            </button>
          ))}
        </nav>
        <section className="tab-content active">{tabContent}</section>
      </main>
      <footer>
        <p>TFG - Ingeniería Informática en Sistemas de Información - Simulador Champions League - 2026</p>
      </footer>
    </>
  );
}
