'use strict';

const MaternaLaboratorio = (() => {
  const version = 'oms2013-inmp2023-v1';
  const formato = new Intl.NumberFormat('es', { maximumFractionDigits: 2 });

  function salida(estado, titulo, explicacion, hallazgos = [], faltantes = []) {
    return { estado, titulo, explicacion, hallazgos, faltantes, version };
  }

  function evaluar(datos) {
    if (datos.diabetes_previa === true) {
      return salida('revision', 'Antecedente de diabetes: requiere evaluación médica',
        'Se registró diabetes previa al embarazo. El antecedente requiere interpretación profesional.');
    }

    const contexto = [];
    const tipo = datos.tipo_prueba_glucosa;
    const semanas = datos.semanas_prueba_glucosa;
    if (!tipo) contexto.push('Especificar el tipo de prueba de glucosa.');
    if (datos.condiciones_prueba_confirmadas !== true) {
      contexto.push('Confirmar plasma venoso, ayuno de al menos 8 horas y muestra durante este embarazo.');
    }
    if (semanas === null) contexto.push('Indicar la semana de gestación al realizar la prueba.');
    if (contexto.length > 0) {
      return salida('incompleto', 'Información insuficiente para comparar',
        'Hace falta conocer el contexto del laboratorio antes de aplicar los criterios.', [], contexto);
    }

    const ttgo = tipo === 'ttgo_75';
    const muestras = [
      { nombre: 'Glucosa en ayunas', valor: datos.glucosa_ayunas, umbral: 92, revision: 126 },
      { nombre: 'Glucosa a la hora', valor: ttgo ? datos.glucosa_1h : null, umbral: 180 },
      { nombre: 'Glucosa a las dos horas', valor: ttgo ? datos.glucosa_2h : null, umbral: 153, revision: 200 },
    ];
    const describir = ({ nombre, valor }) => `${nombre} de ${formato.format(valor)} mg/dL`;
    const elevados = muestras.filter(muestra => muestra.revision && muestra.valor >= muestra.revision);
    if (elevados.length > 0) {
      return salida('revision', 'Glucosa elevada: requiere evaluación médica',
        'Estos valores requieren valorar diabetes en el embarazo.',
        elevados.map(muestra => `${describir(muestra)} alcanza el umbral de revisión de ${muestra.revision} mg/dL.`));
    }

    if (ttgo && (semanas < 24 || semanas > 28)) {
      return salida('revision', 'Prueba fuera del intervalo de esta comparación',
        'La comparación de la TTGO de 75 g abarca las semanas 24 a 28. Fuera de ese intervalo, la interpretación corresponde al equipo de salud.');
    }
    if (datos.diabetes_previa === null) {
      return salida('incompleto', 'Falta el antecedente de diabetes',
        'Completa el antecedente para aplicar los criterios de referencia.', [], ['Indicar si existía diabetes antes del embarazo.']);
    }

    const positivos = muestras.filter(muestra => muestra.valor >= muestra.umbral);
    if (positivos.length > 0) {
      return salida('positivo', 'Positivo en los criterios evaluados',
        'Al menos una muestra alcanza un criterio de referencia para diabetes gestacional.',
        positivos.map(muestra => `${describir(muestra)} alcanza el umbral de ${muestra.umbral} mg/dL.`));
    }

    if (!ttgo) {
      const ayunas = muestras[0];
      if (ayunas.valor === null) {
        return salida('incompleto', 'Falta la glucosa en ayunas',
          'Se necesita el valor de la muestra para aplicar los criterios.', [], ['Ingresar la glucosa en ayunas en mg/dL.']);
      }
      return salida('incompleto', 'Información insuficiente con la glucosa en ayunas',
        'La salida negativa en esta comparación requiere las tres muestras de una TTGO de 75 g.', [`${describir(ayunas)}.`]);
    }

    const faltantes = muestras.filter(muestra => muestra.valor === null);
    if (faltantes.length > 0) {
      return salida('incompleto', 'Prueba de 75 g incompleta',
        'Los valores disponibles están por debajo de los umbrales. Se necesitan las tres muestras para informar un resultado negativo.',
        [], faltantes.map(muestra => `${muestra.nombre} de la misma prueba de 75 g.`));
    }

    return salida('negativo', 'Negativo en la prueba de 75 g ingresada',
      'Las tres muestras están por debajo de los umbrales de esta comparación.',
      muestras.map(muestra => `${describir(muestra)} está por debajo de ${muestra.umbral} mg/dL.`));
  }

  return { evaluar };
})();
