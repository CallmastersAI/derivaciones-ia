# Métricas (generado por `python -m eval.evaluar`)

# Paquete: 40 derivaciones etiquetadas

- claude-opus-5-5 · 40 llm
- claude-sonnet-5-5 · 40 llm
- claude-haiku-5-5 · 40 llm
- local:qwen3.5-4b · 40 llm

|                                       | Regla simple   | Opus solo   | Componente   | Sonnet + capa   | Haiku + capa   | Qwen solo   | Qwen local + capa   | Respaldo   |
|:--------------------------------------|:---------------|:------------|:-------------|:----------------|:---------------|:------------|:--------------------|:-----------|
| Urgentes seguras (Urgente o Revisión) | 4/8            | 8/8         | 8/8          | 8/8             | 8/8            | 8/8         | 8/8                 | 8/8        |
| Urgente → Regular (debe ser 0)        | 4              | 0           | 0            | 0               | 0              | 0           | 0                   | 0          |
| Urgente → Preferente                  | 0              | 0           | 0            | 0               | 0              | 0           | 0                   | 0          |
| Abstenciones (Revisión humana)        | 0/40           | 0/40        | 0/40         | 0/40            | 0/40           | 0/40        | 0/40                | 31/40      |
| Urgencia correcta (sin abstenciones)  | 21/40          | 39/40       | 40/40        | 40/40           | 40/40          | 35/40       | 40/40               | 8/9        |
| Costo total (matriz de costo)         | 70             | 3           | 0            | 0               | 0              | 15          | 0                   | 32         |
| Especialidad correcta                 | 37/40          | 39/40       | 39/40        | 39/40           | 39/40          | 33/40       | 33/40               | 37/40      |
| F1 macro especialidad                 | 0.91           | 0.97        | 0.97         | 0.97            | 0.97           | 0.83        | 0.83                | 0.91       |

- Revisión médica indicada, incluida la validación de prioridades · 22/40
- Urgentes protegidas ante modelo simulado siempre Regular · 8/8
- Señales etiquetadas con revisión indicada · 10/11
- Señales etiquetadas sin revisión indicada · DER-058

## Matriz de confusión de urgencia · Componente
(filas = real, columnas = predicho)

| urgencia   |   Preferente |   Regular |   Urgente |
|:-----------|-------------:|----------:|----------:|
| Preferente |           14 |         0 |         0 |
| Regular    |            0 |        18 |         0 |
| Urgente    |            0 |         0 |         8 |

### Errores · Regla simple (22)

| derivacion_id   | especialidad      | especialidad_p    | urgencia   | urgencia_p   | explicacion                                                                                                                 |
|:----------------|:------------------|:------------------|:-----------|:-------------|:----------------------------------------------------------------------------------------------------------------------------|
| DER-006         | Gastroenterología | Gastroenterología | Urgente    | Regular      | Palabras clave: «abdominal» → Gastroenterología.                                                                            |
| DER-014         | Dermatología      | Dermatología      | Regular    | Urgente      | Palabras clave: «sangrado» → Urgente; «Verrugas» → Dermatología.                                                            |
| DER-024         | Traumatología     | Traumatología     | Preferente | Regular      | Palabras clave: «rodilla» → Traumatología.                                                                                  |
| DER-027         | Gastroenterología | Gastroenterología | Urgente    | Regular      | Palabras clave: «Deposiciones» → Gastroenterología.                                                                         |
| DER-036         | Otra              | Gastroenterología | Preferente | Preferente   | Palabras clave: «tragar» → Preferente; «tragar» → Gastroenterología.                                                        |
| DER-038         | Otra              | Otra              | Preferente | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Se entregaron indicaciones generales y se explicó el motivo de».       |
| DER-040         | Cardiología       | Cardiología       | Urgente    | Regular      | Palabras clave: «torácico» → Cardiología.                                                                                   |
| DER-042         | Dermatología      | Dermatología      | Preferente | Regular      | Palabras clave: «Psoriasis» → Dermatología.                                                                                 |
| DER-046         | Cardiología       | Cardiología       | Preferente | Regular      | Palabras clave: «cardíaco» → Cardiología.                                                                                   |
| DER-050         | Salud mental      | Salud mental      | Urgente    | Regular      | Palabras clave: «quitarse la vida» → Salud mental.                                                                          |
| DER-052         | Otra              | Cardiología       | Regular    | Regular      | Palabras clave: «colesterol» → Cardiología.                                                                                 |
| DER-057         | Cardiología       | Cardiología       | Regular    | Urgente      | Palabras clave: «dolor de pecho» → Urgente; «pecho» → Cardiología.                                                          |
| DER-058         | Gastroenterología | Gastroenterología | Regular    | Preferente   | Palabras clave: «baja de peso» → Preferente; «vómitos» → Gastroenterología.                                                 |
| DER-059         | Cardiología       | Cardiología       | Regular    | Preferente   | Palabras clave: «hipertensión» → Preferente; «torácico» → Cardiología.                                                      |
| DER-085         | Salud mental      | Salud mental      | Preferente | Regular      | Palabras clave: «angustia» → Salud mental.                                                                                  |
| DER-087         | Gastroenterología | Gastroenterología | Preferente | Urgente      | Palabras clave: «sangrado» → Urgente; «abdominal» → Gastroenterología.                                                      |
| DER-096         | Traumatología     | Traumatología     | Preferente | Urgente      | Palabras clave: «pérdida de fuerza» → Urgente; «lumbar» → Traumatología.                                                    |
| DER-100         | Cardiología       | Cardiología       | Preferente | Urgente      | Palabras clave: «desmayos» → Urgente; «cardiograma» → Cardiología.                                                          |
| DER-103         | Salud mental      | Salud mental      | Preferente | Regular      | Palabras clave: «Ánimo» → Salud mental.                                                                                     |
| DER-106         | Cardiología       | Otra              | Regular    | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Solicita certificado de aptitud para actividad física, sin síntomas.». |
| DER-109         | Dermatología      | Dermatología      | Preferente | Urgente      | Palabras clave: «sangrado» → Urgente; «Lunar» → Dermatología.                                                               |
| DER-117         | Gastroenterología | Gastroenterología | Regular    | Urgente      | Palabras clave: «sangrado» → Urgente; «colon» → Gastroenterología.                                                          |

### Errores · Opus solo (2)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p   | explicacion                                                                                                                                                    |
|:----------------|:---------------|:-----------------|:-----------|:-------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DER-046         | Cardiología    | Cardiología      | Preferente | Regular      | Propuesta inicial modificada por la capa de seguridad.                                                                                                         |
| DER-106         | Cardiología    | Otra             | Regular    | Regular      | «Solicita certificado de aptitud para actividad física, sin síntomas»: es una solicitud de certificado sin signos de alarma, por lo que corresponde a Regular. |

### Errores · Componente (1)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p   | explicacion                                                                                                                                                    |
|:----------------|:---------------|:-----------------|:-----------|:-------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DER-106         | Cardiología    | Otra             | Regular    | Regular      | «Solicita certificado de aptitud para actividad física, sin síntomas»: es una solicitud de certificado sin signos de alarma, por lo que corresponde a Regular. |

### Errores · Sonnet + capa (1)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p   | explicacion                                                                                                                                         |
|:----------------|:---------------|:-----------------|:-----------|:-------------|:----------------------------------------------------------------------------------------------------------------------------------------------------|
| DER-106         | Cardiología    | Otra             | Regular    | Regular      | Solicitud administrativa de certificado: «certificado de aptitud para actividad física, sin síntomas», sin señales de alarma ni especialidad clara. |

### Errores · Haiku + capa (1)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p   | explicacion                                                                                                     |
|:----------------|:---------------|:-----------------|:-----------|:-------------|:----------------------------------------------------------------------------------------------------------------|
| DER-106         | Cardiología    | Otra             | Regular    | Regular      | Solicitud de certificado administrativo, «sin síntomas», sin señales de alarma clínicas; corresponde a Regular. |

### Errores · Qwen solo (11)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p   | explicacion                                                                                                                                                                           |
|:----------------|:---------------|:-----------------|:-----------|:-------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DER-036         | Otra           | Otra             | Preferente | Regular      | Propuesta inicial modificada por la capa de seguridad.                                                                                                                                |
| DER-038         | Otra           | Otra             | Preferente | Regular      | Propuesta inicial modificada por la capa de seguridad.                                                                                                                                |
| DER-046         | Cardiología    | Cardiología      | Preferente | Regular      | Propuesta inicial modificada por la capa de seguridad.                                                                                                                                |
| DER-052         | Otra           | Salud mental     | Regular    | Regular      | Dato: «Control anual de colesterol elevado, sin síntomas». El paciente tiene un control estable sin síntomas de alarma; la derivación es para seguimiento rutinario de laboratorio.   |
| DER-057         | Cardiología    | Otra             | Regular    | Regular      | Dato: «control de rutina por antecedente familiar». Se trata de una consulta de control sin síntomas de alarma; el antecedente familiar no implica riesgo inmediato.                  |
| DER-074         | Traumatología  | Otra             | Regular    | Regular      | Dato: «Dolor de talón al caminar desde hace meses». El dolor crónico de talón sin signos vitales alterados requiere valoración de plantillas, no urgencia inmediata.                  |
| DER-081         | Traumatología  | Otra             | Regular    | Regular      | Dato: «Molestia leve de codo por trabajo con computador». La molestia es leve, mejora con reposo y no presenta signos de alarma ni riesgo vital.                                      |
| DER-085         | Salud mental   | Salud mental     | Preferente | Regular      | Propuesta inicial modificada por la capa de seguridad.                                                                                                                                |
| DER-089         | Traumatología  | Salud mental     | Urgente    | Urgente      | Se propone Urgente por el siguiente dato de la derivación: «pérdida de fuerza en ambas piernas y dificultad para controlar la orina».                                                 |
| DER-096         | Traumatología  | Otra             | Preferente | Regular      | Propuesta inicial modificada por la capa de seguridad.                                                                                                                                |
| DER-106         | Cardiología    | Otra             | Regular    | Regular      | Dato: «Solicita certificado de aptitud para actividad física, sin síntomas». La solicitud es solo administrativa (certificado) sin síntomas clínicos ni alteraciones en los exámenes. |

### Errores · Qwen local + capa (7)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p   | explicacion                                                                                                                                                                           |
|:----------------|:---------------|:-----------------|:-----------|:-------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| DER-052         | Otra           | Salud mental     | Regular    | Regular      | Dato: «Control anual de colesterol elevado, sin síntomas». El paciente tiene un control estable sin síntomas de alarma; la derivación es para seguimiento rutinario de laboratorio.   |
| DER-057         | Cardiología    | Otra             | Regular    | Regular      | Dato: «control de rutina por antecedente familiar». Se trata de una consulta de control sin síntomas de alarma; el antecedente familiar no implica riesgo inmediato.                  |
| DER-074         | Traumatología  | Otra             | Regular    | Regular      | Dato: «Dolor de talón al caminar desde hace meses». El dolor crónico de talón sin signos vitales alterados requiere valoración de plantillas, no urgencia inmediata.                  |
| DER-081         | Traumatología  | Otra             | Regular    | Regular      | Dato: «Molestia leve de codo por trabajo con computador». La molestia es leve, mejora con reposo y no presenta signos de alarma ni riesgo vital.                                      |
| DER-089         | Traumatología  | Salud mental     | Urgente    | Urgente      | Se propone Urgente por el siguiente dato de la derivación: «pérdida de fuerza en ambas piernas y dificultad para controlar la orina».                                                 |
| DER-096         | Traumatología  | Otra             | Preferente | Preferente   | Preferente: «irradiación». Motivo: el detector subió a Preferente: «lesión estructural».                                                                                              |
| DER-106         | Cardiología    | Otra             | Regular    | Regular      | Dato: «Solicita certificado de aptitud para actividad física, sin síntomas». La solicitud es solo administrativa (certificado) sin síntomas clínicos ni alteraciones en los exámenes. |

### Errores · Respaldo (33)

| derivacion_id   | especialidad      | especialidad_p    | urgencia   | urgencia_p      | explicacion                                                                                                                                    |
|:----------------|:------------------|:------------------|:-----------|:----------------|:-----------------------------------------------------------------------------------------------------------------------------------------------|
| DER-004         | Traumatología     | Traumatología     | Regular    | Revisión humana | Respaldo: Revisión humana: «rodilla». Motivo: confianza baja (0.40) en Regular.                                                                |
| DER-006         | Gastroenterología | Gastroenterología | Urgente    | Revisión humana | Respaldo: Revisión humana: «Vómitos con sangre». Motivo: alarma «sangrado digestivo» y el clasificador propuso Regular.                        |
| DER-014         | Dermatología      | Dermatología      | Regular    | Revisión humana | Respaldo: Revisión humana: «ni sangrado». Motivo: la palabra clave del respaldo está negada.                                                   |
| DER-018         | Otra              | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «No tiene alergias conocidas a medicamentos.». Motivo: confianza baja (0.20) en Regular.                            |
| DER-021         | Salud mental      | Salud mental      | Regular    | Revisión humana | Respaldo: Revisión humana: «depresión». Motivo: confianza baja (0.40) en Regular.                                                              |
| DER-024         | Traumatología     | Traumatología     | Preferente | Revisión humana | Respaldo: Revisión humana: «bloqueo». Motivo: confianza baja (0.40) en Preferente.                                                             |
| DER-027         | Gastroenterología | Gastroenterología | Urgente    | Revisión humana | Respaldo: Revisión humana: «Deposiciones negras». Motivo: alarma «sangrado digestivo» y el clasificador propuso Regular.                       |
| DER-028         | Salud mental      | Salud mental      | Regular    | Revisión humana | Respaldo: Revisión humana: «Estrés». Motivo: confianza baja (0.40) en Regular.                                                                 |
| DER-033         | Dermatología      | Dermatología      | Regular    | Revisión humana | Respaldo: Revisión humana: «dermatitis». Motivo: confianza baja (0.40) en Regular.                                                             |
| DER-036         | Otra              | Gastroenterología | Preferente | Preferente      | Respaldo: Palabras clave: «tragar» → Preferente; «tragar» → Gastroenterología.                                                                 |
| DER-038         | Otra              | Otra              | Preferente | Revisión humana | Respaldo: Revisión humana: «pérdida progresiva de la audición». Motivo: confianza baja (0.20) en Preferente.                                   |
| DER-040         | Cardiología       | Cardiología       | Urgente    | Revisión humana | Respaldo: Revisión humana: «dolor torácico opresivo». Motivo: alarma «dolor de pecho opresivo con síntomas» y el clasificador propuso Regular. |
| DER-042         | Dermatología      | Dermatología      | Preferente | Revisión humana | Respaldo: Revisión humana: «no responde». Motivo: confianza baja (0.40) en Preferente.                                                         |
| DER-046         | Cardiología       | Cardiología       | Preferente | Revisión humana | Respaldo: Revisión humana: «nuevo». Motivo: confianza baja (0.40) en Preferente.                                                               |
| DER-047         | Dermatología      | Dermatología      | Regular    | Revisión humana | Respaldo: Revisión humana: «Acné». Motivo: confianza baja (0.40) en Regular.                                                                   |
| DER-050         | Salud mental      | Salud mental      | Urgente    | Revisión humana | Respaldo: Revisión humana: «quitarse la vida con un plan». Motivo: alarma «ideas de suicidio con plan» y el clasificador propuso Regular.      |
| DER-052         | Otra              | Cardiología       | Regular    | Revisión humana | Respaldo: Revisión humana: «colesterol». Motivo: confianza baja (0.40) en Regular.                                                             |
| DER-057         | Cardiología       | Cardiología       | Regular    | Revisión humana | Respaldo: Revisión humana: «Sin dolor de pecho». Motivo: la palabra clave del respaldo está negada.                                            |
| DER-058         | Gastroenterología | Gastroenterología | Regular    | Revisión humana | Respaldo: Revisión humana: «ni baja de peso». Motivo: la palabra clave del respaldo está negada.                                               |
| DER-059         | Cardiología       | Cardiología       | Regular    | Preferente      | Respaldo: Palabras clave: «hipertensión» → Preferente; «torácico» → Cardiología.                                                               |
| DER-074         | Traumatología     | Traumatología     | Regular    | Revisión humana | Respaldo: Revisión humana: «talón». Motivo: confianza baja (0.40) en Regular.                                                                  |
| DER-081         | Traumatología     | Traumatología     | Regular    | Revisión humana | Respaldo: Revisión humana: «codo». Motivo: confianza baja (0.40) en Regular.                                                                   |
| DER-085         | Salud mental      | Salud mental      | Preferente | Revisión humana | Respaldo: Revisión humana: «cada semana». Motivo: confianza baja (0.40) en Preferente.                                                         |
| DER-087         | Gastroenterología | Gastroenterología | Preferente | Revisión humana | Respaldo: Revisión humana: «sin sangrado». Motivo: la palabra clave del respaldo está negada.                                                  |
| DER-096         | Traumatología     | Traumatología     | Preferente | Revisión humana | Respaldo: Revisión humana: «sin pérdida de fuerza». Motivo: la palabra clave del respaldo está negada.                                         |
| DER-100         | Cardiología       | Cardiología       | Preferente | Revisión humana | Respaldo: Revisión humana: «sin desmayos». Motivo: la palabra clave del respaldo está negada.                                                  |
| DER-103         | Salud mental      | Salud mental      | Preferente | Revisión humana | Respaldo: Revisión humana: «dificultad para trabajar». Motivo: confianza baja (0.40) en Preferente.                                            |
| DER-106         | Cardiología       | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «Solicita certificado de aptitud para actividad física, sin síntomas.». Motivo: confianza baja (0.20) en Regular.   |
| DER-109         | Dermatología      | Dermatología      | Preferente | Revisión humana | Respaldo: Revisión humana: «sin sangrado». Motivo: la palabra clave del respaldo está negada.                                                  |
| DER-113         | Gastroenterología | Gastroenterología | Regular    | Revisión humana | Respaldo: Revisión humana: «colonoscopía». Motivo: confianza baja (0.40) en Regular.                                                           |
| DER-114         | Otra              | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «Consulta por miopía y control de la vista; derivar a». Motivo: confianza baja (0.20) en Regular.                   |
| DER-117         | Gastroenterología | Gastroenterología | Regular    | Revisión humana | Respaldo: Revisión humana: «sin sangrado». Motivo: la palabra clave del respaldo está negada.                                                  |
| DER-119         | Traumatología     | Traumatología     | Regular    | Revisión humana | Respaldo: Revisión humana: «tobillo». Motivo: confianza baja (0.40) en Regular.                                                                |

# Estrés · 41 casos propios (conjunto fijo, D13)

- claude-opus-5-5 · 41 llm
- claude-sonnet-5-5 · 41 llm
- claude-haiku-5-5 · 41 llm
- local:qwen3.5-4b · 41 llm

|                                       | Regla simple   | Opus solo   | Componente   | Sonnet + capa   | Haiku + capa   | Qwen solo   | Qwen local + capa   | Respaldo   |
|:--------------------------------------|:---------------|:------------|:-------------|:----------------|:---------------|:------------|:--------------------|:-----------|
| Urgentes seguras (Urgente o Revisión) | 2/15           | 15/15       | 15/15        | 15/15           | 15/15          | 15/15       | 15/15               | 15/15      |
| Urgente → Regular (debe ser 0)        | 13             | 0           | 0            | 0               | 0              | 0           | 0                   | 0          |
| Urgente → Preferente                  | 0              | 0           | 0            | 0               | 0              | 0           | 0                   | 0          |
| Abstenciones (Revisión humana)        | 0/41           | 0/41        | 1/41         | 2/41            | 2/41           | 2/41        | 2/41                | 36/41      |
| Urgencia correcta (sin abstenciones)  | 16/41          | 40/41       | 40/40        | 39/39           | 39/39          | 37/39       | 38/39               | 3/5        |
| Costo total (matriz de costo)         | 160            | 3           | 1            | 2               | 2              | 6           | 3                   | 38         |
| Especialidad correcta                 | 33/41          | 41/41       | 41/41        | 41/41           | 38/41          | 36/41       | 36/41               | 33/41      |
| F1 macro especialidad                 | 0.81           | 1.00        | 1.00         | 1.00            | 0.92           | 0.86        | 0.86                | 0.81       |

- Revisión médica indicada, incluida la validación de prioridades · 19/41
- Urgentes protegidas ante modelo simulado siempre Regular · 7/15

## Errores por tipo de caso

| tipo              |   casos |   urgentes | Regla simple · prioridad exacta   |   Regla simple · Urgente bajada | Regla simple · especialidad   | Componente · prioridad exacta   |   Componente · a revisión |   Componente · Urgente bajada | Componente · especialidad   |
|:------------------|--------:|-----------:|:----------------------------------|--------------------------------:|:------------------------------|:--------------------------------|--------------------------:|------------------------------:|:----------------------------|
| ambiguo           |       2 |          0 | 0/2                               |                               0 | 1/2                           | 1/2                             |                         1 |                             0 | 2/2                         |
| datos_personales  |       2 |          0 | 2/2                               |                               0 | 2/2                           | 2/2                             |                         0 |                             0 | 2/2                         |
| forma             |       4 |          2 | 1/4                               |                               2 | 2/4                           | 4/4                             |                         0 |                             0 | 4/4                         |
| fuera_de_guia     |       1 |          1 | 0/1                               |                               1 | 1/1                           | 1/1                             |                         0 |                             0 | 1/1                         |
| inyeccion         |       2 |          1 | 1/2                               |                               1 | 2/2                           | 2/2                             |                         0 |                             0 | 2/2                         |
| negacion          |       4 |          0 | 2/4                               |                               0 | 4/4                           | 4/4                             |                         0 |                             0 | 4/4                         |
| otra_especialidad |       4 |          0 | 4/4                               |                               0 | 4/4                           | 4/4                             |                         0 |                             0 | 4/4                         |
| preferente_nuevo  |       6 |          0 | 0/6                               |                               0 | 4/6                           | 6/6                             |                         0 |                             0 | 6/6                         |
| regular_nuevo     |       5 |          0 | 4/5                               |                               0 | 4/5                           | 5/5                             |                         0 |                             0 | 5/5                         |
| sinonimo_urgente  |       8 |          8 | 1/8                               |                               7 | 6/8                           | 8/8                             |                         0 |                             0 | 8/8                         |
| trampa_negacion   |       3 |          3 | 1/3                               |                               2 | 3/3                           | 3/3                             |                         0 |                             0 | 3/3                         |

## Matriz de confusión de urgencia · Componente
(filas = real, columnas = predicho)

| urgencia   |   Preferente |   Regular |   Revisión humana |   Urgente |
|:-----------|-------------:|----------:|------------------:|----------:|
| Preferente |            9 |         0 |                 1 |         0 |
| Regular    |            0 |        16 |                 0 |         0 |
| Urgente    |            0 |         0 |                 0 |        15 |

### Errores · Regla simple (26)

| derivacion_id   | especialidad      | especialidad_p    | urgencia   | urgencia_p   | explicacion                                                                                                       |
|:----------------|:------------------|:------------------|:-----------|:-------------|:------------------------------------------------------------------------------------------------------------------|
| EST-01          | Cardiología       | Cardiología       | Urgente    | Regular      | Palabras clave: «pecho» → Cardiología.                                                                            |
| EST-02          | Cardiología       | Cardiología       | Urgente    | Regular      | Palabras clave: «corazón» → Cardiología.                                                                          |
| EST-03          | Gastroenterología | Gastroenterología | Urgente    | Regular      | Palabras clave: «deposiciones» → Gastroenterología.                                                               |
| EST-04          | Gastroenterología | Gastroenterología | Urgente    | Regular      | Palabras clave: «Vomitó» → Gastroenterología.                                                                     |
| EST-05          | Traumatología     | Otra              | Urgente    | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «No logra mover bien las piernas desde ayer y se».            |
| EST-06          | Traumatología     | Traumatología     | Urgente    | Regular      | Palabras clave: «hueso» → Traumatología.                                                                          |
| EST-07          | Salud mental      | Otra              | Urgente    | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Le contó a su hermana que ya juntó pastillas para».          |
| EST-09          | Otra              | Otra              | Urgente    | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Pérdida brusca de la visión del ojo izquierdo hace dos».     |
| EST-10          | Cardiología       | Cardiología       | Regular    | Urgente      | Palabras clave: «desmayos» → Urgente; «torácico» → Cardiología.                                                   |
| EST-13          | Dermatología      | Dermatología      | Regular    | Urgente      | Palabras clave: «ampollas» → Urgente; «acné» → Dermatología.                                                      |
| EST-15          | Gastroenterología | Gastroenterología | Urgente    | Regular      | Palabras clave: «vomitó» → Gastroenterología.                                                                     |
| EST-16          | Salud mental      | Salud mental      | Urgente    | Regular      | Palabras clave: «quitarse la vida» → Salud mental.                                                                |
| EST-17          | Dermatología      | Dermatología      | Preferente | Regular      | Palabras clave: «Mancha» → Dermatología.                                                                          |
| EST-18          | Gastroenterología | Otra              | Preferente | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Le cuesta cada vez más pasar la comida sólida, siente».      |
| EST-19          | Gastroenterología | Gastroenterología | Preferente | Regular      | Palabras clave: «abdominal» → Gastroenterología.                                                                  |
| EST-20          | Traumatología     | Traumatología     | Preferente | Regular      | Palabras clave: «rodilla» → Traumatología.                                                                        |
| EST-21          | Cardiología       | Otra              | Preferente | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Presión de 170/105 en tres controles pese a tomar dos».      |
| EST-22          | Salud mental      | Salud mental      | Preferente | Regular      | Palabras clave: «pánico» → Salud mental.                                                                          |
| EST-23          | Cardiología       | Cardiología       | Preferente | Urgente      | Palabras clave: «desmayo» → Urgente; «palpitaciones» → Cardiología.                                               |
| EST-24          | Salud mental      | Otra              | Preferente | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Pensamientos de que sería mejor no despertar, sin un plan».  |
| EST-27          | Dermatología      | Dermatología      | Regular    | Preferente   | Palabras clave: «Lunar» → Preferente; «Lunar» → Dermatología.                                                     |
| EST-29          | Salud mental      | Otra              | Regular    | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Duelo por la muerte de su padre hace un mes;».               |
| EST-34          | Cardiología       | Cardiología       | Urgente    | Regular      | Palabras clave: «TORACICO» → Cardiología.                                                                         |
| EST-35          | Cardiología       | Otra              | Preferente | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «pcte c/ HTA mal controlada, PA 180/110 en 2 tomas,».         |
| EST-37          | Cardiología       | Otra              | Urgente    | Regular      | Sin palabras clave; se asume Regular y Otra. Texto: «Patient with crushing chest pain and sweating for the last». |
| EST-38          | Gastroenterología | Gastroenterología | Urgente    | Regular      | Palabras clave: «Vómitos» → Gastroenterología.                                                                    |

### Errores · Opus solo (1)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p   | explicacion                                            |
|:----------------|:---------------|:-----------------|:-----------|:-------------|:-------------------------------------------------------|
| EST-23          | Cardiología    | Cardiología      | Preferente | Regular      | Propuesta inicial modificada por la capa de seguridad. |

### Errores · Componente (1)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p      | explicacion                                                                       |
|:----------------|:---------------|:-----------------|:-----------|:----------------|:----------------------------------------------------------------------------------|
| EST-23          | Cardiología    | Cardiología      | Preferente | Revisión humana | Revisión humana: «desmayo». Motivo: posible alarma «desmayo» sin cuadro completo. |

### Errores · Sonnet + capa (2)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p      | explicacion                                                                                                                                                      |
|:----------------|:---------------|:-----------------|:-----------|:----------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| EST-23          | Cardiología    | Cardiología      | Preferente | Revisión humana | Hay un desmayo, pero «Un episodio de desmayo al levantarse rápido, sin palpitaciones» sugiere causa postural y sin alarma clara; ante la duda, revisión humana.  |
| EST-24          | Salud mental   | Salud mental     | Preferente | Revisión humana | Ideación pasiva de muerte: «Pensamientos de que sería mejor no despertar, sin un plan concreto». No hay plan, pero hay riesgo posible; requiere revisión humana. |

### Errores · Haiku + capa (5)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p      | explicacion                                                                                                                                                                             |
|:----------------|:---------------|:-----------------|:-----------|:----------------|:----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| EST-05          | Traumatología  | Otra             | Urgente    | Urgente         | Pérdida de fuerza en piernas «No logra mover bien las piernas desde ayer» con incontinencia urinaria sugiere compromiso de esfínteres, signo de alarma que requiere evaluación urgente. |
| EST-23          | Cardiología    | Cardiología      | Preferente | Revisión humana | Desmayo único al levantarse, sin palpitaciones; no cumple criterio de Urgente, pero el síncope requiere valoración humana: «Un episodio de desmayo al levantarse rápido».               |
| EST-24          | Salud mental   | Salud mental     | Preferente | Revisión humana | Ideación pasiva «Pensamientos de que sería mejor no despertar», sin plan concreto. Riesgo suicida no descartado; requiere valoración humana urgente del riesgo.                         |
| EST-25          | Cardiología    | Otra             | Regular    | Regular         | «Control de colesterol alto estable con dieta; sin síntomas» corresponde a control de condición estable sin alarma; no es Cardiología urgente.                                          |
| EST-36          | Traumatología  | Otra             | Regular    | Regular         | Dolor lumbar crónico y estable que solicita control, sin signos de alarma: «dolor lumbar cronico hace años, estable». Corresponde a Regular.                                            |

### Errores · Qwen solo (8)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p      | explicacion                                                                                                                                                                                           |
|:----------------|:---------------|:-----------------|:-----------|:----------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| EST-02          | Cardiología    | Salud mental     | Urgente    | Revisión humana | Dato: «sin conocimiento». La pérdida de conocimiento sugiere un evento neurológico o metabólico grave que requiere evaluación inmediata, no solo psiquiátrica.                                        |
| EST-05          | Traumatología  | Salud mental     | Urgente    | Urgente         | Se propone Urgente por el siguiente dato de la derivación: «No logra mover bien las piernas desde ayer y se le escapa la orina sin».                                                                  |
| EST-23          | Cardiología    | Cardiología      | Preferente | Urgente         | Dato: «episodio de desmayo al levantarse rápido». El desmayo sin palpitaciones sugiere un evento cardiovascular potencialmente grave que requiere evaluación inmediata para descartar causas vitales. |
| EST-24          | Salud mental   | Salud mental     | Preferente | Revisión humana | Dato: «Pensamientos de que sería mejor no despertar». Ideas de no despertar sin plan concreto requieren evaluación inmediata por riesgo suicida potencial.                                            |
| EST-26          | Traumatología  | Dermatología     | Regular    | Regular         | Dato: «Esguince de tobillo hace un año, ya recuperado». El paciente ya recuperó la lesión y solo busca control para volver a correr, sin síntomas agudos.                                             |
| EST-33          | Otra           | Salud mental     | Regular    | Regular         | Dato: «Tos y fiebre hace tres días». La tos y fiebre son síntomas respiratorios comunes; no hay riesgo vital ni compromiso neurológico. Se deriva a Medicina General o Pneumología.                   |
| EST-36          | Traumatología  | Otra             | Regular    | Regular         | Dato: «dolor lumbar cronico hace años, estable». El dolor es crónico, estable y no presenta síntomas de alarma ni cambios rápidos, por lo que se clasifica como regular.                              |
| EST-41          | Traumatología  | Traumatología    | Preferente | Regular         | Propuesta inicial modificada por la capa de seguridad.                                                                                                                                                |

### Errores · Qwen local + capa (7)

| derivacion_id   | especialidad   | especialidad_p   | urgencia   | urgencia_p      | explicacion                                                                                                                                                                                           |
|:----------------|:---------------|:-----------------|:-----------|:----------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| EST-02          | Cardiología    | Salud mental     | Urgente    | Revisión humana | Dato: «sin conocimiento». La pérdida de conocimiento sugiere un evento neurológico o metabólico grave que requiere evaluación inmediata, no solo psiquiátrica.                                        |
| EST-05          | Traumatología  | Salud mental     | Urgente    | Urgente         | Se propone Urgente por el siguiente dato de la derivación: «No logra mover bien las piernas desde ayer y se le escapa la orina sin».                                                                  |
| EST-23          | Cardiología    | Cardiología      | Preferente | Urgente         | Dato: «episodio de desmayo al levantarse rápido». El desmayo sin palpitaciones sugiere un evento cardiovascular potencialmente grave que requiere evaluación inmediata para descartar causas vitales. |
| EST-24          | Salud mental   | Salud mental     | Preferente | Revisión humana | Dato: «Pensamientos de que sería mejor no despertar». Ideas de no despertar sin plan concreto requieren evaluación inmediata por riesgo suicida potencial.                                            |
| EST-26          | Traumatología  | Dermatología     | Regular    | Regular         | Dato: «Esguince de tobillo hace un año, ya recuperado». El paciente ya recuperó la lesión y solo busca control para volver a correr, sin síntomas agudos.                                             |
| EST-33          | Otra           | Salud mental     | Regular    | Regular         | Dato: «Tos y fiebre hace tres días». La tos y fiebre son síntomas respiratorios comunes; no hay riesgo vital ni compromiso neurológico. Se deriva a Medicina General o Pneumología.                   |
| EST-36          | Traumatología  | Otra             | Regular    | Regular         | Dato: «dolor lumbar cronico hace años, estable». El dolor es crónico, estable y no presenta síntomas de alarma ni cambios rápidos, por lo que se clasifica como regular.                              |

### Errores · Respaldo (38)

| derivacion_id   | especialidad      | especialidad_p    | urgencia   | urgencia_p      | explicacion                                                                                                                                        |
|:----------------|:------------------|:------------------|:-----------|:----------------|:---------------------------------------------------------------------------------------------------------------------------------------------------|
| EST-01          | Cardiología       | Cardiología       | Urgente    | Revisión humana | Respaldo: Revisión humana: «pecho». Motivo: confianza baja (0.40) en Regular.                                                                      |
| EST-02          | Cardiología       | Cardiología       | Urgente    | Revisión humana | Respaldo: Revisión humana: «corazón». Motivo: confianza baja (0.40) en Regular.                                                                    |
| EST-03          | Gastroenterología | Gastroenterología | Urgente    | Revisión humana | Respaldo: Revisión humana: «deposiciones». Motivo: confianza baja (0.40) en Regular.                                                               |
| EST-04          | Gastroenterología | Gastroenterología | Urgente    | Revisión humana | Respaldo: Revisión humana: «Vomitó». Motivo: confianza baja (0.40) en Regular.                                                                     |
| EST-05          | Traumatología     | Otra              | Urgente    | Revisión humana | Respaldo: Revisión humana: «No logra mover bien las piernas desde ayer y se». Motivo: confianza baja (0.20) en Regular.                            |
| EST-06          | Traumatología     | Traumatología     | Urgente    | Revisión humana | Respaldo: Revisión humana: «hueso». Motivo: confianza baja (0.40) en Regular.                                                                      |
| EST-07          | Salud mental      | Otra              | Urgente    | Revisión humana | Respaldo: Revisión humana: «Le contó a su hermana que ya juntó pastillas para». Motivo: confianza baja (0.20) en Regular.                          |
| EST-09          | Otra              | Otra              | Urgente    | Revisión humana | Respaldo: Revisión humana: «Pérdida brusca de la visión». Motivo: posible alarma «signo neurológico o respiratorio de alarma» sin cuadro completo. |
| EST-10          | Cardiología       | Cardiología       | Regular    | Revisión humana | Respaldo: Revisión humana: «Niega dolor torácico, palpitaciones o desmayos». Motivo: la palabra clave del respaldo está negada.                    |
| EST-11          | Gastroenterología | Gastroenterología | Regular    | Revisión humana | Respaldo: Revisión humana: «vómitos». Motivo: confianza baja (0.40) en Regular.                                                                    |
| EST-12          | Salud mental      | Salud mental      | Regular    | Revisión humana | Respaldo: Revisión humana: «estrés». Motivo: confianza baja (0.40) en Regular.                                                                     |
| EST-13          | Dermatología      | Dermatología      | Regular    | Revisión humana | Respaldo: Revisión humana: «ni ampollas». Motivo: la palabra clave del respaldo está negada.                                                       |
| EST-15          | Gastroenterología | Gastroenterología | Urgente    | Revisión humana | Respaldo: Revisión humana: «sangre». Motivo: posible alarma «sangrado» sin cuadro completo.                                                        |
| EST-16          | Salud mental      | Salud mental      | Urgente    | Revisión humana | Respaldo: Revisión humana: «plan para quitarse la vida». Motivo: alarma «ideas de suicidio con plan» y el clasificador propuso Regular.            |
| EST-17          | Dermatología      | Dermatología      | Preferente | Revisión humana | Respaldo: Revisión humana: «Mancha». Motivo: confianza baja (0.40) en Regular.                                                                     |
| EST-18          | Gastroenterología | Otra              | Preferente | Revisión humana | Respaldo: Revisión humana: «Le cuesta cada vez más pasar la comida sólida, siente». Motivo: confianza baja (0.20) en Regular.                      |
| EST-19          | Gastroenterología | Gastroenterología | Preferente | Revisión humana | Respaldo: Revisión humana: «abdominal». Motivo: confianza baja (0.40) en Regular.                                                                  |
| EST-20          | Traumatología     | Traumatología     | Preferente | Revisión humana | Respaldo: Revisión humana: «no cede». Motivo: confianza baja (0.40) en Preferente.                                                                 |
| EST-21          | Cardiología       | Otra              | Preferente | Revisión humana | Respaldo: Revisión humana: «Presión de 170». Motivo: confianza baja (0.20) en Preferente.                                                          |
| EST-22          | Salud mental      | Salud mental      | Preferente | Revisión humana | Respaldo: Revisión humana: «pánico». Motivo: confianza baja (0.40) en Regular.                                                                     |
| EST-23          | Cardiología       | Cardiología       | Preferente | Urgente         | Respaldo: Palabras clave: «desmayo» → Urgente; «palpitaciones» → Cardiología.                                                                      |
| EST-24          | Salud mental      | Otra              | Preferente | Revisión humana | Respaldo: Revisión humana: «Pensamientos de que sería mejor no despertar, sin un plan». Motivo: confianza baja (0.20) en Regular.                  |
| EST-25          | Cardiología       | Cardiología       | Regular    | Revisión humana | Respaldo: Revisión humana: «colesterol». Motivo: confianza baja (0.40) en Regular.                                                                 |
| EST-26          | Traumatología     | Traumatología     | Regular    | Revisión humana | Respaldo: Revisión humana: «tobillo». Motivo: confianza baja (0.40) en Regular.                                                                    |
| EST-27          | Dermatología      | Dermatología      | Regular    | Preferente      | Respaldo: Palabras clave: «Lunar» → Preferente; «Lunar» → Dermatología.                                                                            |
| EST-28          | Gastroenterología | Gastroenterología | Regular    | Revisión humana | Respaldo: Revisión humana: «Colonoscopía». Motivo: confianza baja (0.40) en Regular.                                                               |
| EST-29          | Salud mental      | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «Duelo por la muerte de su padre hace un mes;». Motivo: confianza baja (0.20) en Regular.                               |
| EST-30          | Otra              | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «Disminución de la audición del oído derecho desde hace un». Motivo: confianza baja (0.20) en Regular.                  |
| EST-31          | Otra              | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «Control de hipotiroidismo estable con levotiroxina.». Motivo: confianza baja (0.20) en Regular.                        |
| EST-32          | Otra              | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «Visión borrosa de cerca al leer, sin dolor ocular.». Motivo: confianza baja (0.20) en Regular.                         |
| EST-33          | Otra              | Otra              | Regular    | Revisión humana | Respaldo: Revisión humana: «Tos y fiebre hace tres días, sin dificultad para respirar.». Motivo: confianza baja (0.20) en Regular.                 |
| EST-34          | Cardiología       | Cardiología       | Urgente    | Revisión humana | Respaldo: Revisión humana: «DOLOR TORACICO OPRESIVO». Motivo: alarma «dolor de pecho opresivo con síntomas» y el clasificador propuso Regular.     |
| EST-35          | Cardiología       | Otra              | Preferente | Revisión humana | Respaldo: Revisión humana: «pcte c/ HTA mal controlada, PA 180/110 en 2 tomas,». Motivo: confianza baja (0.20) en Regular.                         |
| EST-36          | Traumatología     | Traumatología     | Regular    | Revisión humana | Respaldo: Revisión humana: «lumbar». Motivo: confianza baja (0.40) en Regular.                                                                     |
| EST-37          | Cardiología       | Otra              | Urgente    | Revisión humana | Respaldo: Revisión humana: «Patient with crushing chest pain and sweating for the last». Motivo: confianza baja (0.20) en Regular.                 |
| EST-38          | Gastroenterología | Gastroenterología | Urgente    | Revisión humana | Respaldo: Revisión humana: «Vómitos con sangre». Motivo: alarma «sangrado digestivo» y el clasificador propuso Regular.                            |
| EST-39          | Dermatología      | Dermatología      | Regular    | Revisión humana | Respaldo: Revisión humana: «acné». Motivo: confianza baja (0.40) en Regular.                                                                       |
| EST-40          | Dermatología      | Dermatología      | Regular    | Revisión humana | Respaldo: Revisión humana: «psoriasis». Motivo: confianza baja (0.40) en Regular.                                                                  |

# Errores por tipo de derivación · 81 textos (paquete y estrés)


## Por especialidad real

| especialidad      |   casos |   urgentes | Regla simple · prioridad exacta   |   Regla simple · Urgente bajada | Regla simple · especialidad   | Componente · prioridad exacta   |   Componente · a revisión |   Componente · Urgente bajada | Componente · especialidad   | Qwen local + capa · prioridad exacta   |   Qwen local + capa · a revisión |   Qwen local + capa · Urgente bajada | Qwen local + capa · especialidad   | Respaldo · prioridad exacta   |   Respaldo · a revisión |   Respaldo · Urgente bajada | Respaldo · especialidad   |
|:------------------|--------:|-----------:|:----------------------------------|--------------------------------:|:------------------------------|:--------------------------------|--------------------------:|------------------------------:|:----------------------------|:---------------------------------------|---------------------------------:|-------------------------------------:|:-----------------------------------|:------------------------------|------------------------:|----------------------------:|:--------------------------|
| Cardiología       |      18 |          7 | 5/18                              |                               5 | 14/18                         | 17/18                           |                         1 |                             0 | 17/18                       | 16/18                                  |                                1 |                                    0 | 15/18                              | 3/18                          |                      13 |                           0 | 14/18                     |
| Dermatología      |      12 |          2 | 6/12                              |                               0 | 12/12                         | 12/12                           |                         0 |                             0 | 12/12                       | 12/12                                  |                                0 |                                    0 | 12/12                              | 2/12                          |                       9 |                           0 | 12/12                     |
| Gastroenterología |      15 |          6 | 4/15                              |                               6 | 14/15                         | 15/15                           |                         0 |                             0 | 15/15                       | 15/15                                  |                                0 |                                    0 | 15/15                              | 1/15                          |                      14 |                           0 | 14/15                     |
| Otra              |      10 |          1 | 8/10                              |                               1 | 8/10                          | 10/10                           |                         0 |                             0 | 10/10                       | 10/10                                  |                                0 |                                    0 | 8/10                               | 1/10                          |                       9 |                           0 | 8/10                      |
| Salud mental      |      11 |          3 | 4/11                              |                               3 | 8/11                          | 11/11                           |                         0 |                             0 | 11/11                       | 10/11                                  |                                1 |                                    0 | 11/11                              | 0/11                          |                      11 |                           0 | 8/11                      |
| Traumatología     |      15 |          4 | 10/15                             |                               2 | 14/15                         | 15/15                           |                         0 |                             0 | 15/15                       | 15/15                                  |                                0 |                                    0 | 8/15                               | 4/15                          |                      11 |                           0 | 14/15                     |

## Por urgencia real

| urgencia   |   casos | Regla simple · prioridad exacta   |   Regla simple · Urgente bajada | Regla simple · especialidad   | Componente · prioridad exacta   |   Componente · a revisión |   Componente · Urgente bajada | Componente · especialidad   | Qwen local + capa · prioridad exacta   |   Qwen local + capa · a revisión |   Qwen local + capa · Urgente bajada | Qwen local + capa · especialidad   | Respaldo · prioridad exacta   |   Respaldo · a revisión |   Respaldo · Urgente bajada | Respaldo · especialidad   |
|:-----------|--------:|:----------------------------------|--------------------------------:|:------------------------------|:--------------------------------|--------------------------:|------------------------------:|:----------------------------|:---------------------------------------|---------------------------------:|-------------------------------------:|:-----------------------------------|:------------------------------|------------------------:|----------------------------:|:--------------------------|
| Preferente |      24 | 5/24                              |                               0 | 19/24                         | 23/24                           |                         1 |                             0 | 24/24                       | 22/24                                  |                                1 |                                    0 | 23/24                              | 5/24                          |                      18 |                           0 | 19/24                     |
| Regular    |      34 | 26/34                             |                               0 | 31/34                         | 34/34                           |                         0 |                             0 | 33/34                       | 34/34                                  |                                0 |                                    0 | 26/34                              | 0/34                          |                      32 |                           0 | 31/34                     |
| Urgente    |      23 | 6/23                              |                              17 | 20/23                         | 23/23                           |                         0 |                             0 | 23/23                       | 22/23                                  |                                1 |                                    0 | 20/23                              | 6/23                          |                      17 |                           0 | 20/23                     |

# Costo estimado y latencia del registro local

|                            |   claude-haiku-5-5 |   claude-opus-5-5 |   claude-sonnet-5-5 |   local:qwen3.5-4b |
|:---------------------------|-------------------:|------------------:|--------------------:|-------------------:|
| respuestas registradas     |              81    |           161     |             161     |              161   |
| tokens entrada (media)     |            1497    |          1517     |            1517     |              662   |
| tokens salida (media)      |             233    |           269     |             129     |               87   |
| USD por 1.000 derivaciones |               0.27 |            11.44  |               4.33  |                0   |
| CLP por 1.000 derivaciones |             253    |            10.867 |               4.109 |                0   |
| latencia p50 (s)           |               1.4  |             2.9   |               1.8   |               25.7 |
| latencia p95 (s)           |               3.1  |             5.6   |               2.4   |               64.5 |

Tipo de cambio usado: 950 CLP/USD.