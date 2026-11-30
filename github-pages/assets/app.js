'use strict';

(() => {
  const porId = id => document.getElementById(id);
  const vistas = [...document.querySelectorAll('[data-view]')];
  const navegacion = [...document.querySelectorAll('[data-nav]')];
  const formulario = porId('ficha-form');
  const resultado = porId('ficha-resultado');
  const campo = nombre => formulario.elements.namedItem(nombre);
  const camposNumericos = [
    'semanas_actuales', 'dias_actuales', 'numero_embarazos', 'edad_inicio_embarazo',
    'imc_primer_control', 'partos_previos', 'cesareas_previas', 'semanas_primer_control',
    'semanas_prueba_glucosa', 'glucosa_ayunas', 'glucosa_1h', 'glucosa_2h',
  ];
  const camposBooleanos = ['diabetes_previa', 'condiciones_prueba_confirmadas', 'diabetes_gestacional_confirmada'];
  const formato = new Intl.NumberFormat('es', { maximumFractionDigits: 4 });

  function elemento(etiqueta, texto, clase) {
    const nodo = document.createElement(etiqueta);
    if (texto !== undefined) nodo.textContent = texto;
    if (clase) nodo.className = clase;
    return nodo;
  }

  function enfocar(nodo) {
    nodo.focus({ preventScroll: true });
    nodo.scrollIntoView({ block: 'start' });
  }

  function mostrarVista(moverFoco) {
    const hash = location.hash.slice(1);
    if (hash === 'contenido' && moverFoco) return;
    const activa = vistas.find(vista => vista.id === hash) ?? vistas[0];
    for (const vista of vistas) vista.hidden = vista !== activa;
    for (const enlace of navegacion) {
      if (enlace.dataset.nav === activa.id) enlace.setAttribute('aria-current', 'page');
      else enlace.removeAttribute('aria-current');
    }
    const encabezado = activa.querySelector('h1');
    document.title = `Materna · ${encabezado.textContent}`;
    if (moverFoco) enfocar(encabezado);
  }

  function fechaLocal(hoy) {
    return [hoy.getFullYear(), hoy.getMonth() + 1, hoy.getDate()]
      .map(valor => String(valor).padStart(2, '0')).join('-');
  }

  function edad(hoy) {
    const nacimiento = campo('fecha_nacimiento');
    const hoyTexto = fechaLocal(hoy);
    nacimiento.max = hoyTexto;
    if (!nacimiento.value || !nacimiento.validity.valid) return null;
    const [anio] = nacimiento.value.split('-');
    return hoy.getFullYear() - Number(anio) - Number(hoyTexto.slice(-5) < nacimiento.value.slice(-5));
  }

  function actualizarFormulario() {
    for (const control of formulario.querySelectorAll('input, select')) control.setCustomValidity('');
    const edadActual = edad(new Date());
    porId('edad-nota').textContent = edadActual === null ? 'La edad aparece al ingresar la fecha.' : `Edad calculada: ${edadActual} años.`;
    const esTtgo = campo('tipo_prueba_glucosa').value === 'ttgo_75';
    for (const bloque of formulario.querySelectorAll('[data-ttgo]')) {
      bloque.hidden = !esTtgo;
      bloque.querySelector('input').disabled = !esTtgo;
    }
  }

  function leerDatos() {
    const datos = { edad_actual: edad(new Date()), tipo_prueba_glucosa: campo('tipo_prueba_glucosa').value };
    for (const nombre of camposNumericos) {
      const control = campo(nombre);
      datos[nombre] = control.value && !control.disabled ? control.valueAsNumber : null;
    }
    for (const nombre of camposBooleanos) {
      const valor = campo(nombre).value;
      datos[nombre] = valor === '' ? null : valor === '1';
    }
    return datos;
  }

  function validarDatos(datos) {
    const { partos_previos: partos, numero_embarazos: embarazos, cesareas_previas: cesareas, edad_actual: actual, edad_inicio_embarazo: edadInicio } = datos;
    if (partos !== null && embarazos !== null && partos >= embarazos) {
      campo('partos_previos').setCustomValidity('Ingresa menos partos previos que embarazos totales.');
    }
    if (cesareas !== null && partos !== null && cesareas > partos) {
      campo('cesareas_previas').setCustomValidity('Ingresa un número de cesáreas menor o igual al de partos previos.');
    }
    if (edadInicio !== null && actual !== null && (edadInicio > actual || edadInicio < actual - 1)) {
      campo('edad_inicio_embarazo').setCustomValidity('Revisa la edad al inicio del embarazo y la fecha de nacimiento.');
    }
    if (datos.semanas_primer_control > datos.semanas_actuales) {
      campo('semanas_primer_control').setCustomValidity('Indica una semana de primer control anterior o igual a la actual.');
    }
    if (datos.semanas_prueba_glucosa > datos.semanas_actuales) {
      campo('semanas_prueba_glucosa').setCustomValidity('Indica una semana de la prueba anterior o igual a la actual.');
    }
    return formulario.reportValidity();
  }

  function lista(nodo, elementos) {
    nodo.replaceChildren(...elementos.map(texto => elemento('li', texto)));
    nodo.hidden = elementos.length === 0;
  }

  function detalles(nodo, pares) {
    nodo.replaceChildren(...pares.map(([nombre, valor]) => {
      const item = elemento('div');
      item.append(elemento('dt', nombre), elemento('dd', valor));
      return item;
    }));
  }

  function mostrarLaboratorio(informe) {
    porId('resultado-lab').dataset.estado = informe.estado;
    porId('lab-titulo').textContent = informe.titulo;
    porId('lab-explicacion').textContent = informe.explicacion;
    porId('lab-version').textContent = informe.version;
    lista(porId('lab-hallazgos'), informe.hallazgos);
    const pendientes = porId('lab-faltantes');
    pendientes.hidden = informe.faltantes.length === 0;
    lista(pendientes.querySelector('ul'), informe.faltantes);
  }

  function fila(valores, encabezado = false) {
    const renglon = elemento('tr');
    valores.forEach((valor, posicion) => {
      const primera = posicion === 0;
      const celda = elemento(encabezado || primera ? 'th' : 'td', valor);
      if (encabezado) celda.scope = 'col';
      else if (primera) celda.scope = 'row';
      renglon.append(celda);
    });
    return renglon;
  }

  function mostrarIa(informe) {
    porId('ia-explicacion').textContent = informe.explicacion;
    lista(porId('ia-faltantes'), informe.faltantes ?? []);
    porId('ia-clases').hidden = informe.estado !== 'evaluado';
    const modelos = informe.modelos ?? [];
    porId('ia-predicciones').replaceChildren(...modelos.map(modelo => {
      const puntaje = modelo.puntaje !== 0 && Math.abs(modelo.puntaje) < 0.0001
        ? modelo.puntaje.toExponential(3) : formato.format(modelo.puntaje);
      return fila([modelo.nombre, modelo.clase ? 'GDM' : 'Sin GDM', puntaje]);
    }));
    detalles(porId('ia-entradas'), informe.entradas ?? []);
    porId('ia-version').textContent = informe.version ? `${informe.version} · Entrenado el ${informe.entrenadoEn.slice(0, 10)}` : '';
    porId('ia-huellas').replaceChildren(...modelos.map(modelo => {
      const item = elemento('li', `${modelo.nombre} · `);
      item.append(elemento('code', modelo.sha256));
      return item;
    }));
  }

  function mostrarResumen(datos) {
    const siNo = valor => valor === null ? 'Sin información' : valor ? 'Sí' : 'No';
    detalles(porId('resumen-caso'), [
      ['Edad', `${datos.edad_actual} años`],
      ['Gestación actual', `${datos.semanas_actuales} sem. y ${datos.dias_actuales} días`],
      ['Diabetes previa', siNo(datos.diabetes_previa)],
      ['Diagnóstico médico conocido de diabetes gestacional', siNo(datos.diabetes_gestacional_confirmada)],
    ]);
  }

  function limpiarCaso() {
    formulario.reset();
    actualizarFormulario();
    formulario.hidden = false;
    resultado.hidden = true;
    for (const id of ['lab-titulo', 'lab-explicacion', 'lab-hallazgos', 'lab-version', 'ia-explicacion', 'ia-faltantes',
      'ia-predicciones', 'ia-entradas', 'ia-version', 'ia-huellas', 'resumen-caso']) porId(id).replaceChildren();
    porId('lab-faltantes').querySelector('ul').replaceChildren();
    resultado.querySelector('details').open = false;
  }

  function tabla(encabezados, filas, titulo, clase = '') {
    const contenedor = elemento('div', undefined, 'table-responsive');
    contenedor.tabIndex = 0;
    contenedor.setAttribute('role', 'region');
    contenedor.setAttribute('aria-label', titulo);
    const tabla = elemento('table', undefined, `table materna-table ${clase}`);
    const cabecera = elemento('thead');
    cabecera.append(fila(encabezados, true));
    const cuerpo = elemento('tbody');
    cuerpo.append(...filas.map(valores => fila(valores)));
    tabla.append(cabecera, cuerpo);
    contenedor.append(tabla);
    return contenedor;
  }

  function mostrarInformes() {
    const destino = porId('informes-modelos');
    if (typeof MaternaDatos === 'undefined') {
      destino.append(elemento('p', 'Los informes están temporalmente indisponibles.', 'notice'));
      return;
    }
    for (const cohorte of MaternaDatos.cohortes) {
      const tarjeta = elemento('article', undefined, 'card-panel');
      const { n, positivos } = cohorte.modelos[0];
      tarjeta.append(elemento('h2', cohorte.nombre), elemento('p', `${cohorte.evaluacion} · ${formato.format(n)} observaciones evaluadas · ${formato.format(positivos)} con etiqueta GDM.`));
      const campos = ['roc_auc', 'pr_auc_ap', 'exactitud', 'exactitud_balanceada', 'sensibilidad', 'especificidad', 'precision', 'f1'];
      const titulos = ['Modelo', 'AUC ROC', 'AP', 'Exactitud', 'Exact. balanceada', 'Sensibilidad', 'Especificidad', 'Precisión', 'F1'];
      const filas = cohorte.modelos.map(modelo => [modelo.nombre, ...campos.map(clave => modelo[clave] === null ? '—' : formato.format(modelo[clave]))]);
      tarjeta.append(tabla(titulos, filas, `Métricas de ${cohorte.nombre}`, 'metricas-tabla'));
      const matrices = elemento('details');
      const conteos = cohorte.modelos.map(({ nombre, matriz_confusion: [[vn, fp], [fn, vp]] }) => [nombre, vn, fp, fn, vp]);
      matrices.append(elemento('summary', 'Matrices de confusión'), tabla(
        ['Modelo', 'Verdaderos negativos', 'Falsos positivos', 'Falsos negativos', 'Verdaderos positivos'], conteos,
        `Matrices de confusión de ${cohorte.nombre}`));
      tarjeta.append(matrices);
      const limites = elemento('ul', undefined, 'mt-3');
      lista(limites, cohorte.limitaciones);
      tarjeta.append(limites);
      if (cohorte.fuente?.startsWith('https://')) {
        const enlace = elemento('a', 'Fuente de la cohorte');
        enlace.href = cohorte.fuente;
        enlace.target = '_blank';
        enlace.rel = 'noopener noreferrer';
        tarjeta.append(enlace);
      }
      destino.append(tarjeta);
    }
  }

  formulario.addEventListener('input', actualizarFormulario);
  formulario.addEventListener('change', actualizarFormulario);
  formulario.addEventListener('reset', () => queueMicrotask(actualizarFormulario));
  formulario.addEventListener('submit', evento => {
    evento.preventDefault();
    const datos = leerDatos();
    if (!validarDatos(datos)) return;
    mostrarLaboratorio(MaternaLaboratorio.evaluar(datos));
    mostrarIa(MaternaModelos.evaluar(datos));
    mostrarResumen(datos);
    formulario.hidden = true;
    resultado.hidden = false;
    enfocar(porId('lab-titulo'));
  });
  porId('editar-caso').addEventListener('click', () => {
    resultado.hidden = true;
    formulario.hidden = false;
    enfocar(campo('fecha_nacimiento'));
  });
  porId('nuevo-caso').addEventListener('click', () => {
    limpiarCaso();
    enfocar(campo('fecha_nacimiento'));
  });
  document.querySelector('[data-print]').addEventListener('click', () => window.print());
  window.addEventListener('hashchange', () => mostrarVista(true));
  window.addEventListener('pageshow', limpiarCaso);

  actualizarFormulario();
  mostrarVista(false);
  mostrarInformes();
  formulario.querySelector('[type="submit"]').disabled = false;
})();
