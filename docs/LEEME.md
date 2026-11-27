# Documentos del proyecto, por módulo

| Módulo | Documento | Qué tiene |
|---|---|---|
| 1. Fundamentos | [S2_Banco_de_prompts.pdf](modulos/S2_Banco_de_prompts.pdf) | 10 prompts evaluados (la práctica la hice con el tema de una Pokédex) |
| 1. Fundamentos | [S2_Propuesta.pdf](modulos/S2_Propuesta.pdf) | Propuesta del proyecto final: el escáner de plantas de vivero |
| 2. Requisitos | [S3_Requisitos.pdf](modulos/S3_Requisitos.pdf) | Entrevista simulada con IA, 12 necesidades con cita, historias HU-01 a HU-09, requisitos no funcionales y preguntas pendientes |
| 2. Requisitos | [S3_Bitacora_prompts.pdf](modulos/S3_Bitacora_prompts.pdf) | Los 6 prompts de la semana 3, lo que corregí en cada uno y la transcripción (Anexo A) |
| 3. Diseño | [S4_Diseno.pdf](modulos/S4_Diseno.pdf) | Versión 2.0 (corregida): alternativas, matriz, diagramas C4, ADR-001 y ADR-002, modelo de datos y API |
| 3. Diseño | [verificacion_S4/](verificacion_S4) | Los diagramas en Mermaid y el programa que revisa el diseño contra los requisitos |
| 4. Código | [../README.md](../README.md), [../revision_seguridad.md](../revision_seguridad.md) | Contrato de la HU-09, revisión de código y seguridad |
| 5. Pruebas | [../registro_pruebas.md](../registro_pruebas.md) | Tabla de casos, pruebas de la IA corregidas y descartadas, errores sembrados y datos sintéticos |
| Todos | [../bitacora_ia.md](../bitacora_ia.md) | Bitácora de uso de IA de las semanas 5 a 7 y de la entrega final |
| Final | [../informe_final.pdf](../informe_final.pdf) y [sustentacion.pdf](sustentacion.pdf) | Informe final del proyecto integrador y diapositivas de la sustentación |

**Sobre el diseño:** el documento de diseño que entregué en la semana 4 describía otro sistema (una plataforma para evaluar ejercicios de programación) y no el escáner. Lo noté al preparar la entrega final, comparándolo con mis requisitos y con el código, y lo rehíce. Aquí está la versión corregida; la explicación está al inicio del documento.

El módulo 6 (despliegue y operación) no hace parte de esta entrega, por indicación del docente.

Para correr el programa que revisa el diseño:

```bash
cd docs/verificacion_S4
python revisar_diseno.py
```

Recalcula la matriz (A = 133, B = 103, C = 90), revisa que cada historia tenga una ruta en la API, que ninguna ruta tenga verbos, que el modelo no guarde datos personales del cliente y que cada flecha de los diagramas diga su tecnología.
