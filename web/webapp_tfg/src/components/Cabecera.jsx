export default function Cabecera() {
  return (
    <header>
      <div className="logo-container">
        <div className="star-ball">&#9917;</div>
        <h1>
          CHAMPIONS <span className="highlight">SIMULADOR</span>
        </h1>
      </div>
      <p className="subtitle">Panel acad&eacute;mico - An&aacute;lisis Monte Carlo HPC</p>
      <div className="header-badges">
        <span className="badge population-badge">Muestra analizada: 9.996.757 simulaciones v&aacute;lidas</span>
        <span className="badge tech-badge">H&eacute;rcules HPC - CICA</span>
      </div>
    </header>
  );
}
