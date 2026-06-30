import { bomboClassName, cleanText, zoneClassName, zoneLabel } from '../lib/formato.js';

export default function TablaClasificacion({ rows = [], highlightTeam = '' }) {
  return (
    <div className="table-container table-scroll">
      <table className="premium-table">
        <thead>
          <tr>
            <th>Pos.</th>
            <th>Equipo</th>
            <th>Bombo</th>
            <th>Pts</th>
            <th>V</th>
            <th>E</th>
            <th>D</th>
            <th>GF</th>
            <th>GC</th>
            <th>DG</th>
            <th>Zona</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => {
            const highlighted = highlightTeam && cleanText(row.equipo) === cleanText(highlightTeam);
            const separator = row.rk === 9 || row.rk === 25;

            return (
              <tr
                key={`${cleanText(row.equipo)}-${row.rk}-${index}`}
                className={highlighted ? 'table-highlight' : ''}
                style={separator ? { borderTop: '2px dashed rgba(255,255,255,0.18)' } : undefined}
              >
                <td className={zoneClassName(row.zona)}>{row.rk}</td>
                <td>{cleanText(row.equipo)}</td>
                <td>
                  <span className={bomboClassName(row.bombo)}>B{row.bombo}</span>
                </td>
                <td className={zoneClassName(row.zona)}>{row.pts}</td>
                <td>{row.w ?? '-'}</td>
                <td>{row.d ?? '-'}</td>
                <td>{row.l ?? '-'}</td>
                <td>{row.gf ?? '-'}</td>
                <td>{row.gc ?? '-'}</td>
                <td>{row.dg ?? '-'}</td>
                <td>
                  <span className={`zone-pill ${zoneClassName(row.zona)}`}>{zoneLabel(row.zona)}</span>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
