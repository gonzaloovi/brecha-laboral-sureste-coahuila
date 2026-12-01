# Brecha de género en el empleo industrial del sureste de Coahuila

Informe interactivo de **CEDIL** (Centro de Estudios y Divulgación para la Libertad AC) sobre la brecha entre mujeres y hombres en la contratación industrial de Saltillo, Ramos Arizpe, Arteaga, Parras y General Cepeda.

**Ver el informe:** https://gonzaloovi.github.io/brecha-laboral-sureste-coahuila/

## Hallazgos principales

- Las mujeres ocupan **34.2 %** de los 195,430 empleos formales en la manufactura del sureste (octubre 2026).
- Entre octubre de 2025 y octubre de 2026, **63 %** de los empleos industriales perdidos eran de mujeres.
- El salario diario de cotización de las mujeres es **27 %** menor que el de los hombres.
- Las 81 AGEB urbanas con menor participación femenina concentran **44,770** mujeres fuera del mercado laboral, sobre todo en el poniente y el sur de Saltillo.

## Contenido del repositorio

| Carpeta / archivo | Qué contiene |
| --- | --- |
| `index.html` | El informe interactivo (gráficas y mapa). |
| `data/imss_resultados.json` | Indicadores calculados con los datos abiertos del IMSS (2019–2026). |
| `data/imss_coahuila_agregado_2019-2026.csv` | Tabla agregada del IMSS para Coahuila: mes, municipio, sector, sexo, edad, rango salarial, tamaño de empresa (separador `\|`). |
| `data/ce2024_manufactura_sureste.csv` | Censos Económicos 2024: personal ocupado por sexo, municipio y subsector. |
| `data/enoe_2026t3.json` | Indicadores de la ENOE, 3er trimestre 2026 (sureste y Coahuila). |
| `data/ageb_sureste.geojson` | AGEB urbanas del sureste con indicadores del Censo 2020 y distancia a plantas grandes. |
| `data/plantas_251mas_sureste.geojson` | Plantas manufactureras de 251 o más personas (DENUE, nov 2026). |
| `data/zonas_prioritarias_por_colonia.csv` | 67 colonias prioritarias (81 AGEB), ordenadas por mujeres fuera del mercado laboral. |
| `data/zonas_prioritarias_por_ageb.csv` | Las mismas zonas, AGEB por AGEB. |
| `scripts/` | Scripts de Python del análisis (IMSS, AGEB y mapa). |

## Fuentes

- IMSS, [datos abiertos de puestos de trabajo afiliados](https://datos.imss.gob.mx/group/asg).
- INEGI, [Censos Económicos 2024](https://www.inegi.org.mx/programas/ce/2024/).
- INEGI, [ENOE](https://www.inegi.org.mx/programas/enoe/15ymas/), microdatos 2026 T3.
- INEGI, [Censo de Población y Vivienda 2020](https://www.inegi.org.mx/programas/ccpv/2020/) por AGEB urbana y Marco Geoestadístico 2020.
- INEGI, [DENUE](https://www.inegi.org.mx/app/mapa/denue/).

## Limitaciones

El IMSS cuenta puestos formales y ubica el empleo en el municipio del registro patronal. "Creación neta" es la diferencia entre el empleo de dos fechas, no el número de contrataciones. Los datos por AGEB son del Censo 2020 y el modelo estadístico muestra asociaciones, no causas. Los nombres de colonia son aproximados (asentamiento más frecuente en el DENUE dentro de cada AGEB).

Procesamiento propio, consultas al 30 de noviembre de 2026.
