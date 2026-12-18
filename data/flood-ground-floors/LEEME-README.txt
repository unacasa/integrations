CASAS, BAJOS Y SÓTANOS EN ZONAS INUNDABLES DE ESPAÑA - DATOS DEL ESTUDIO
HOUSES, GROUND FLOORS AND BASEMENTS IN SPAIN'S FLOOD ZONES - STUDY DATA

Versión / version: 1.1 (3 de diciembre de 2026 / 3 December 2026)
Autor / author: Eduardo Amo García, unacasa (ORCID https://orcid.org/0009-0005-5089-9354; https://www.linkedin.com/in/eduardoamo/)
Artículo / article: https://unacasa.es/investigacion/viviendas-en-planta-baja-en-zona-inundable/
                    https://unacasa.es/investigacion/viviendas-en-planta-baja-en-zona-inundable/en/
Contacto / contact: hola@unacasa.es
Cita / citation: Amo García, E. (2026). Casas, bajos y sótanos en zonas inundables de España: un análisis de exposición
  con datos del Catastro (versión 1.1). unacasa. https://unacasa.es/investigacion/viviendas-en-planta-baja-en-zona-inundable/

------------------------------------------------------------------------------------------------------------------------
ARCHIVOS / FILES (UTF-8, comma separated, one header row)
  espana.csv       1 row: Spain
  provincias.csv   52 rows: provinces (province_code = INE province code)
  municipios.csv   8,132 rows: municipalities (municipality_code = INE code, 5 digits)
  secciones.csv    36,665 rows: census sections with dwellings (section_code = INE code, 10 digits)

COLUMNAS / COLUMNS (counts of cadastral units; "dwelling" = cadastral use V, residential)
  dwellings            all dwellings of the area
  dw_t100              dwellings on parcels in the 100-year flood zone (rule A below)
  ground_t100          dwellings of dw_t100 on the ground floor or below = floor0_t100 + below0_t100 + house_nofloor_t100
  floor0_t100          recorded cadastral floor 0 (ground floor: codes 00, B, BJ, PB ...)
  below0_t100          recorded cadastral floor lower than 0 (basement or semi-basement: -1, -2, SS, ST, SM ...)
  house_nofloor_t100   houses with no floor in the cadastre: counted by ASSUMPTION (a house has rooms at ground level)
  recorded_t100        floor0_t100 + below0_t100 (recorded floor only, no assumption)
  ground_t100_and_t10  ground_t100 also in the 10-year flood zone (a subset of ground_t100)
  ground_t100_rule5    sensitivity: ground_t100 with rule B (5 % of the footprint) instead of rule A
  recorded_t100_rule5  sensitivity: recorded_t100 with rule B
  parking_below_t100   parking units (cadastral use A) with a floor lower than 0 on parcels in the 100-year zone
  pct_ground_of_dwellings  100 * ground_t100 / dwellings
  pct_ground_of_t100       100 * ground_t100 / dw_t100
  Empty value = no dwellings (division by zero). Sum of municipalities = sum of provinces = sum of sections = espana.csv.

REGLAS / RULES
  Rule A (main): a parcel is in the 100-year zone when the union of its current roofed constructions (all constructions
    with one or more floors above or below ground) overlaps the zone by at least 0.05 % of that footprint (the share is
    stored with one decimal; a shared line with no area does not count). ALL dwellings of the parcel count, also those in a
    second building of the same parcel that does not touch the zone.
  Rule B (sensitivity, and the flood class of the property pages): the overlap is 5 % of the footprint or more.
  100-year zone = SNCZI fluvial T100 union marine T100 (probability of 1 % in any year). 10-year zone = fluvial T10.
  Floor: cadastral floor code of the unit, made a number (codes above). Dwellings with no floor that are not houses
    (flats, whole buildings) do not count: 26,127 such dwellings are on parcels in the 100-year zone.
  The foral cadastres (Álava, Bizkaia, Gipuzkoa, Navarra) give a floor for almost all houses, so they have almost no
    house_nofloor_t100. The share of assumed houses thus changes between territories.
  Extent only: the study does not use water depth or speed (SNCZI also publishes depth maps).

FUENTES Y FECHAS / SOURCES AND DATES
  Cadastre: Dirección General del Catastro, bulk delivery of 14 August 2026 (CAT and SHP files), loaded by 9 October 2026.
  Foral cadastres: Álava (files of 31 August - 27 September 2026), Bizkaia (2-3 September 2026), Gipuzkoa
    (16-30 September 2026), Navarra (27-29 September 2026).
  Flood zones: Sistema Nacional de Cartografía de Zonas Inundables (SNCZI), Ministerio para la Transición Ecológica y el
    Reto Demográfico; layers fluvial T10, T100, T500 and marine T100, T500, downloaded on 29 September 2026 (WFS service).
  Census sections: Instituto Nacional de Estadística, sections of 1 January 2026.
  Calculation: parcel overlay 29 September - 10 October 2026; map aggregates 29 November 2026; these tables 3 December
    2026 from the same data (same totals as the map of 29 November 2026).

USO / USE
  Free to read and download. Cite the study when you use the data. Other conditions: https://unacasa.es/terminos/
  The data show exposure on the official map, not where water has entered a home and not damage.
