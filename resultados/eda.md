# EDA · Derivaciones (generado por `python -m eval.eda`)

- 120 derivaciones; 40 etiquetadas; 80 sin etiqueta.
- Largo en palabras: min 48, mediana 63, max 92.
- Edad: {'18-39': 38, '65+': 32, '40-64': 32, '0-17': 18}
- Frases de plantilla (en ≥10 textos): 13; frases distintas totales: 66.

## Etiquetas: especialidad × urgencia

| especialidad      |   Preferente |   Regular |   Urgente |   All |
|:------------------|-------------:|----------:|----------:|------:|
| Cardiología       |            3 |         3 |         2 |     8 |
| Dermatología      |            2 |         3 |         1 |     6 |
| Gastroenterología |            2 |         3 |         2 |     7 |
| Otra              |            2 |         3 |         0 |     5 |
| Salud mental      |            2 |         2 |         1 |     5 |
| Traumatología     |            3 |         4 |         2 |     9 |
| All               |           14 |        18 |         8 |    40 |

## Señal de alarma × urgencia

| senal_de_alarma   |   Preferente |   Regular |   Urgente |
|:------------------|-------------:|----------:|----------:|
| no                |           12 |        17 |         0 |
| si                |            2 |         1 |         8 |

## Contenido clínico de las 40 etiquetadas (sin plantilla)

| id | esp | urg | alarma | contenido clínico |
|---|---|---|---|---|
| DER-040 | Cardiología | Urgente | si | Paciente con dolor torácico opresivo en reposo desde hace 2 horas, con sudoración y náuseas. |
| DER-082 | Cardiología | Urgente | si | Desmayo súbito esta mañana con palpitaciones intensas; antecedente de infarto hace un año. |
| DER-060 | Dermatología | Urgente | si | Erupción extensa con fiebre alta y ampollas en la boca que empeora desde hace un día. |
| DER-006 | Gastroenterología | Urgente | si | Vómitos con sangre y dolor abdominal intenso desde anoche. |
| DER-027 | Gastroenterología | Urgente | si | Deposiciones negras y mareos desde hace dos días; examen reciente con hemoglobina baja. |
| DER-050 | Salud mental | Urgente | si | Refiere ideas de quitarse la vida con un plan definido para esta semana. |
| DER-015 | Traumatología | Urgente | si | Fractura expuesta de tibia tras una caída, con sangrado y deformidad visible. |
| DER-089 | Traumatología | Urgente | si | Dolor lumbar con pérdida de fuerza en ambas piernas y dificultad para controlar la orina desde ayer. |
| DER-046 | Cardiología | Preferente | no | Soplo cardíaco nuevo en el control, sin síntomas; ecocardiograma solicitado. |
| DER-100 | Cardiología | Preferente | no | Control por palpitaciones frecuentes desde hace tres semanas, sin desmayos; electrocardiograma con extrasístoles. |
| DER-120 | Cardiología | Preferente | no | Hipertensión que no baja con dos fármacos, con cifras de 170/100 en los últimos controles. |
| DER-042 | Dermatología | Preferente | no | Psoriasis extensa que no responde al tratamiento tópico y afecta las manos y el trabajo. |
| DER-109 | Dermatología | Preferente | no | Lunar que cambió de color y de bordes en los últimos meses, sin sangrado. |
| DER-007 | Gastroenterología | Preferente | no | Dificultad progresiva para tragar alimentos sólidos desde hace seis semanas. |
| DER-087 | Gastroenterología | Preferente | si | Dolor abdominal recurrente y baja de peso de 4 kg en dos meses, sin sangrado. |
| DER-036 | Otra | Preferente | no | Bocio que creció en los últimos meses con dificultad leve para tragar; derivar a endocrinología. |
| DER-038 | Otra | Preferente | si | Mareos con zumbido en el oído izquierdo y pérdida progresiva de la audición; derivar a otorrinolaringología. |
| DER-085 | Salud mental | Preferente | no | Crisis de angustia cada semana con temor a salir de casa. |
| DER-103 | Salud mental | Preferente | no | Ánimo bajo y poco sueño desde hace dos meses, sin ideas de hacerse daño, con dificultad para trabajar. |
| DER-024 | Traumatología | Preferente | no | Dolor de rodilla derecha con bloqueo al caminar desde hace un mes tras una torsión; la resonancia sugiere lesión de menisco. |
| DER-065 | Traumatología | Preferente | no | Dolor de hombro persistente que limita el trabajo, sin mejoría tras seis semanas de kinesiología. |
| DER-096 | Traumatología | Preferente | no | Dolor lumbar con irradiación a la pierna hace cinco semanas, sin pérdida de fuerza. |
| DER-057 | Cardiología | Regular | no | Sin dolor de pecho ni falta de aire; control de rutina por antecedente familiar. |
| DER-059 | Cardiología | Regular | no | Control anual de paciente con hipertensión bien controlada, sin dolor torácico ni palpitaciones. |
| DER-106 | Cardiología | Regular | no | Solicita certificado de aptitud para actividad física, sin síntomas. |
| DER-014 | Dermatología | Regular | no | Verrugas en las manos, sin dolor ni sangrado. |
| DER-033 | Dermatología | Regular | no | Control de dermatitis atópica estable con crema, sin brotes recientes. |
| DER-047 | Dermatología | Regular | no | Acné leve; quiere evaluar tratamiento. |
| DER-058 | Gastroenterología | Regular | si | Reflujo ocasional que mejora con la dieta, sin vómitos ni baja de peso. |
| DER-113 | Gastroenterología | Regular | no | Solicita colonoscopía de tamizaje a los 50 años, sin síntomas. |
| DER-117 | Gastroenterología | Regular | no | Control de colon irritable estable, sin sangrado. |
| DER-018 | Otra | Regular | no | Evaluación de rinitis alérgica estacional; derivar a inmunología. |
| DER-052 | Otra | Regular | no | Control anual de colesterol elevado, sin síntomas; derivar a medicina interna. |
| DER-114 | Otra | Regular | no | Consulta por miopía y control de la vista; derivar a oftalmología. |
| DER-021 | Salud mental | Regular | no | Control de depresión estable con tratamiento, sin cambios recientes. |
| DER-028 | Salud mental | Regular | no | Estrés laboral leve; consulta por técnicas de manejo, sin ideas de hacerse daño. |
| DER-004 | Traumatología | Regular | no | Control posoperatorio de rodilla a los seis meses, sin dolor y con buena movilidad. |
| DER-074 | Traumatología | Regular | no | Dolor de talón al caminar desde hace meses, sin otros síntomas; evaluar plantillas. |
| DER-081 | Traumatología | Regular | no | Molestia leve de codo por trabajo con computador, mejora con reposo. |
| DER-119 | Traumatología | Regular | no | Esguince de tobillo hace dos semanas, sin deformidad, camina con apoyo y mejora. |

## Riesgo de sobreajuste

- Frases distintas en todo el paquete: 66 (13 de plantilla administrativa).
- Las 40 etiquetadas tienen 40 frases clínicas distintas.
- De las 80 sin etiqueta, **63** repiten textual una frase clínica etiquetada; las otras 17 son variantes con un número o un lado cambiado:

  - «Dolor de hombro persistente que limita el trabajo, sin mejoría tras ocho semanas de kinesiología.» ≈ «Dolor de hombro persistente que limita el trabajo, sin mejoría tras seis semanas de kinesiología.»
  - «Desmayo súbito esta mañana con palpitaciones intensas; antecedente de infarto hace dos años.» ≈ «Desmayo súbito esta mañana con palpitaciones intensas; antecedente de infarto hace un año.»
  - «Ánimo bajo y poco sueño desde hace tres meses, sin ideas de hacerse daño, con dificultad para trabajar.» ≈ «Ánimo bajo y poco sueño desde hace dos meses, sin ideas de hacerse daño, con dificultad para trabajar.»
  - «Dolor de rodilla izquierda con bloqueo al caminar desde hace un mes tras una torsión; la resonancia sugiere lesión de menisco.» ≈ «Dolor de rodilla derecha con bloqueo al caminar desde hace un mes tras una torsión; la resonancia sugiere lesión de menisco.»
  - «Deposiciones negras y mareos desde hace tres días; examen reciente con hemoglobina baja.» ≈ «Deposiciones negras y mareos desde hace dos días; examen reciente con hemoglobina baja.»
  - «Control posoperatorio de rodilla a los ocho meses, sin dolor y con buena movilidad.» ≈ «Control posoperatorio de rodilla a los seis meses, sin dolor y con buena movilidad.»
  - «Control por palpitaciones frecuentes desde hace cuatro semanas, sin desmayos; electrocardiograma con extrasístoles.» ≈ «Control por palpitaciones frecuentes desde hace tres semanas, sin desmayos; electrocardiograma con extrasístoles.»
  - «Dolor lumbar con irradiación a la pierna hace seis semanas, sin pérdida de fuerza.» ≈ «Dolor lumbar con irradiación a la pierna hace cinco semanas, sin pérdida de fuerza.»
  - «Dolor abdominal recurrente y baja de peso de 4 kg en tres meses, sin sangrado.» ≈ «Dolor abdominal recurrente y baja de peso de 4 kg en dos meses, sin sangrado.»

**Consecuencia:** las 80 sin etiqueta no son una prueba independiente. Cualquier regla ajustada con las 40 acierta también en ellas por memoria. Para medir generalización hace falta un set de estrés con redacciones nuevas (sinónimos, negaciones, mayúsculas, textos vacíos o ambiguos).

## Negaciones

- `\bsin\b`: 82 textos
- `\bniega\b`: 0 textos
- `\bno\b`: 46 textos

## Datos personales detectados

- Textos con datos personales: 10; por tipo: {'TELEFONO': 5, 'NOMBRE': 2, 'RUT': 2, 'CORREO': 3}
- RUT con DV válido: 0 de 2 (se ocultan igual).
- Etiquetadas entre ellos: 10 de 10.