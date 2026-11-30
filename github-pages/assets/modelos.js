'use strict';

const MaternaModelos = (() => {
  function puntajeArbol(nodos, entradas) {
    let nodo = nodos[0];
    while (nodo.length > 1) {
      const [campo, umbral, izquierdo, derecho] = nodo;
      nodo = nodos[entradas[campo] <= umbral ? izquierdo : derecho];
    }
    return nodo[0];
  }

  function puntajeSvm(modelo, entradas, cantidad) {
    let puntaje = modelo.sesgo;
    for (const centro of modelo.centros) {
      let distancia = 0;
      for (let columna = 0; columna < cantidad; columna += 1) {
        const delta = entradas[columna] - centro[columna + 1];
        distancia += delta * delta;
      }
      puntaje += centro[0] * Math.exp(-modelo.gamma * distancia);
    }
    return puntaje;
  }

  function predecir(modelo, valores) {
    // Los campos ya están completos. Las columnas añadidas representan ausencias y valen cero.
    const entradas = modelo.medias.map((media, index) => ((valores[index] ?? 0) - media) / modelo.escalas[index]);
    let puntaje;
    if (modelo.id === 'regresion_logistica') {
      puntaje = modelo.coeficientes.reduce((total, coef, i) => total + coef * entradas[i], modelo.sesgo);
    } else if (modelo.id === 'svm') {
      puntaje = puntajeSvm(modelo, entradas, valores.length);
    } else {
      // Los árboles de scikit-learn convierten las entradas a float32 antes de decidir cada rama.
      const entradasArbol = entradas.map(Math.fround);
      puntaje = modelo.arboles.reduce((total, nodos) => total + puntajeArbol(nodos, entradasArbol), 0) / modelo.arboles.length;
    }
    // SVC asigna el empate exacto a la segunda clase. Los otros estimadores prefieren la primera.
    const clase = Number(modelo.id === 'svm' ? puntaje >= 0 : puntaje > 0);
    return { nombre: modelo.nombre, clase, puntaje, sha256: modelo.sha256 };
  }

  function evaluar(datos) {
    if (datos.diabetes_previa === true) {
      return { estado: 'revision', explicacion: 'El antecedente de diabetes previa requiere revisión. La ficha queda fuera del alcance de estos modelos.' };
    }
    if (typeof MaternaDatos === 'undefined') {
      return { estado: 'no_disponible', explicacion: 'Los modelos están temporalmente indisponibles. La comparación de laboratorio sigue disponible.' };
    }

    const campos = MaternaDatos.caracteristicas;
    const faltantes = campos.filter(campo => datos[campo.clave] === null).map(campo => campo.etiqueta);
    if (datos.diabetes_previa === null) faltantes.unshift('Antecedente de diabetes previa');
    if (faltantes.length) {
      return { estado: 'incompleto', faltantes, explicacion: 'Completa las entradas indicadas para consultar las clasificaciones.' };
    }

    const fueraDeCaptura = campos.find(campo => {
      const valor = datos[campo.clave];
      return !Number.isFinite(valor) || valor < campo.capturaMin || valor > campo.capturaMax ||
        (campo.clave !== 'imc_primer_control' && !Number.isInteger(valor));
    });
    if (fueraDeCaptura) {
      return { estado: 'fuera_rango', explicacion: `${fueraDeCaptura.etiqueta} queda fuera del rango de captura de los modelos.` };
    }

    const fueraDeEntrenamiento = campos.find(campo => datos[campo.clave] < campo.minimo || datos[campo.clave] > campo.maximo);
    if (fueraDeEntrenamiento) {
      return { estado: 'fuera_rango', explicacion: `${fueraDeEntrenamiento.etiqueta} queda fuera del intervalo observado en el entrenamiento (${fueraDeEntrenamiento.minimo} a ${fueraDeEntrenamiento.maximo}).` };
    }

    const valores = campos.map(campo => datos[campo.clave]);
    try {
      const modelos = MaternaDatos.modelos.map(modelo => predecir(modelo, valores));
      if (modelos.length !== 4 || modelos.some(modelo => !Number.isFinite(modelo.puntaje))) {
        throw new Error('Salida de los modelos incompatible');
      }
      return {
        estado: 'evaluado', modelos, version: MaternaDatos.version, entrenadoEn: MaternaDatos.entrenadoEn,
        entradas: campos.map((campo, i) => [campo.etiqueta, valores[i]]),
        explicacion: 'Etiquetas experimentales de la cohorte de Londres. Cada modelo usa su propio puntaje y puede devolver una clase distinta.',
      };
    } catch (error) {
      console.error('Materna: error al calcular los modelos', error.message);
      return { estado: 'no_disponible', explicacion: 'Los modelos están temporalmente indisponibles. La comparación de laboratorio sigue disponible.' };
    }
  }

  return { evaluar };
})();
