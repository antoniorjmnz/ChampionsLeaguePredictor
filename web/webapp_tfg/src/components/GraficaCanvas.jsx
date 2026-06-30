import { useEffect, useRef } from 'react';

export default function GraficaCanvas({ buildChart, height = 300, deps = [] }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    if (!canvasRef.current || !buildChart) return undefined;
    const chart = buildChart(canvasRef.current);
    return () => {
      if (chart && typeof chart.destroy === 'function') {
        chart.destroy();
      }
    };
  }, deps);

  return (
    <div className="chart-container" style={{ minHeight: height, height }}>
      <canvas ref={canvasRef} />
    </div>
  );
}
