export default function Metodologia() {
  return (
    <>
      <div className="glass-panel text-panel">
        <h2>Flujo metodol&oacute;gico</h2>
        <p>
          La web es la parte final del trabajo. El estudio principal se ejecuta fuera del navegador, en un entorno de
          c&aacute;lculo de altas prestaciones, y los resultados que se muestran aqu&iacute; proceden de archivos generados
          durante el proceso de simulaci&oacute;n y an&aacute;lisis.
        </p>
        <ul>
          <li>
            <strong>Fase 1 - Generaci&oacute;n del calendario:</strong> para cada torneo se construye una fase de liga
            v&aacute;lida con 36 equipos y 8 partidos por club, respetando las restricciones de enfrentamiento definidas en
            el modelo.
          </li>
          <li>
            <strong>Fase 2 - Matriz de probabilidades:</strong> la probabilidad de victoria, empate o derrota se obtiene
            a partir de una matriz estimada con datos hist&oacute;ricos, utilizada despu&eacute;s por el motor de simulaci&oacute;n.
          </li>
          <li>
            <strong>Fase 3 - Simulaci&oacute;n Monte Carlo:</strong> el estudio principal genera un gran n&uacute;mero de
            torneos completos en H&eacute;rcules y, a partir de cada calendario v&aacute;lido, obtiene una clasificaci&oacute;n
            final mediante simulaci&oacute;n Monte Carlo para su an&aacute;lisis posterior.
          </li>
          <li>
            <strong>Nota sobre el tama&ntilde;o de la muestra:</strong> la planificaci&oacute;n del lanzamiento se dise&ntilde;&oacute;
            con un objetivo redondo de 10.000.000 de calendarios. Tras el postproceso y la validaci&oacute;n estructural,
            el conjunto finalmente analizado contiene 9.996.757 simulaciones v&aacute;lidas y 9 descartadas. Cada una de
            las simulaciones v&aacute;lidas da lugar a una clasificaci&oacute;n final, que es lo que realmente se analiza.
          </li>
          <li>
            <strong>Fase 4 - Integraci&oacute;n y validaci&oacute;n:</strong> el dataset consolidado se revisa para descartar
            simulaciones incompletas, nombres corruptos y salidas incoherentes antes de publicar los resultados.
          </li>
          <li>
            <strong>Fase 5 - Agregaci&oacute;n para la web:</strong> varios scripts resumen la informaci&oacute;n en archivos
            JSON y en una muestra consultable que alimentan las distintas pesta&ntilde;as de la aplicaci&oacute;n. En esta
            etapa ya no se trabaja con el partido individual, sino con la clasificaci&oacute;n final obtenida en cada
            simulaci&oacute;n.
          </li>
        </ul>
      </div>

      <div className="glass-panel text-panel section-gap">
        <h2>Datos y alcance de la interfaz</h2>
        <p>
          La aplicaci&oacute;n web no ejecuta simulaciones en tiempo real. Su funci&oacute;n es presentar de forma estructurada los
          resultados ya generados y facilitar su interpretaci&oacute;n acad&eacute;mica.
        </p>
        <p>
          En consecuencia, cuando la interfaz muestra cifras agregadas del estudio principal, la referencia correcta es la
          muestra de simulaciones finalmente integrada en el postproceso y no solo el objetivo te&oacute;rico de
          10 millones de calendarios fijado al preparar los trabajos de H&eacute;rcules.
        </p>
        <ul>
          <li>
            <strong>Dataset consolidado:</strong> recoge las clasificaciones completas obtenidas en el estudio principal y
            sirve como base del postproceso y del an&aacute;lisis estad&iacute;stico final.
          </li>
          <li>
            <strong>JSON agregados:</strong> sintetizan ranking medio, histogramas, extremos estad&iacute;sticos y
            distribuciones por puntos para reducir el volumen de datos cargado en la web.
          </li>
          <li>
            <strong>Muestras consultables:</strong> permiten revisar simulaciones concretas sin necesidad de cargar el
            dataset completo en el navegador. En esta web se cargan en formato JSON para facilitar la consulta.
          </li>
          <li>
            <strong>Simulaciones especiales:</strong> se incluyen como ejemplos complementarios y deben leerse por
            separado del estudio principal.
          </li>
        </ul>
      </div>

      <div className="glass-panel text-panel section-gap">
        <h2>Tecnolog&iacute;as empleadas</h2>
        <ul>
          <li>
            <strong>Procesamiento y anal&iacute;tica:</strong> Python 3 para la generaci&oacute;n del dataset, la integraci&oacute;n de
            resultados y la extracci&oacute;n de estad&iacute;sticas.
          </li>
          <li>
            <strong>Entorno HPC:</strong> H&eacute;rcules (CICA), con gesti&oacute;n de trabajos mediante <code>sbatch</code> y
            SLURM.
          </li>
          <li>
            <strong>Interfaz web:</strong> React sobre Vite, con una estructura modular basada en componentes. La
            aplicaci&oacute;n no consulta una base de datos ni una API en tiempo real, sino que lee directamente archivos
            JSON est&aacute;ticos ya generados y colocados en la carpeta p&uacute;blica del proyecto.
          </li>
          <li>
            <strong>Visualizaci&oacute;n:</strong> Chart.js para la construcci&oacute;n de histogramas, comparativas y
            gr&aacute;ficos que ayudan a interpretar los resultados.
          </li>
          <li>
            <strong>Formatos de intercambio:</strong> CSV para datasets amplios de trabajo y JSON para los datos que
            consume directamente la aplicaci&oacute;n web.
          </li>
        </ul>
      </div>
    </>
  );
}
