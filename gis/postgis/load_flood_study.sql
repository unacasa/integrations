-- The open data of the study "Houses, ground floors and basements in Spain's flood zones" (unacasa, version 1.1,
-- 3 December 2026) in PostGIS, joined to your own municipality layer by INE code.
-- Files: ../../data/flood-ground-floors/{espana,provincias,municipios}.csv (+ secciones.csv in the full package, see the
-- README there). Citation: Amo García, E. (2026). Casas, bajos y sótanos en zonas inundables de España: un análisis de exposición
-- con datos del Catastro (versión 1.1). unacasa. https://unacasa.es/investigacion/viviendas-en-planta-baja-en-zona-inundable/
-- "dwellings on the ground floor or below" counts recorded floors 0 and lower plus the houses without a recorded floor
-- (an assumption, given apart in house_nofloor_t100). The flood zone is the 100-year zone of the national mapping (SNCZI).

CREATE SCHEMA IF NOT EXISTS unacasa;

CREATE TABLE IF NOT EXISTS unacasa.flood_ground_floors_municipality (
    municipality_code      char(5) PRIMARY KEY,     -- INE code
    municipality           text NOT NULL,
    province_code          char(2) NOT NULL,
    dwellings              integer NOT NULL,        -- all dwellings of the municipality
    dw_t100                integer NOT NULL,        -- dwellings on parcels in the 100-year flood zone
    ground_t100            integer NOT NULL,        -- of them, on the ground floor or below (floor0 + below0 + house_nofloor)
    floor0_t100            integer NOT NULL,
    below0_t100            integer NOT NULL,
    house_nofloor_t100     integer NOT NULL,        -- houses with no recorded floor, counted by assumption
    recorded_t100          integer NOT NULL,        -- floor0 + below0 only
    ground_t100_and_t10    integer NOT NULL,        -- also in the 10-year zone
    ground_t100_rule5      integer NOT NULL,        -- sensitivity: 5 % footprint rule
    recorded_t100_rule5    integer NOT NULL,
    parking_below_t100     integer NOT NULL,
    pct_ground_of_dwellings numeric(6,2),
    pct_ground_of_t100     numeric(6,2)
);

-- psql: \copy from the CSV of this repository (UTF-8, header row)
\copy unacasa.flood_ground_floors_municipality FROM '../../data/flood-ground-floors/municipios.csv' WITH (FORMAT csv, HEADER true)

-- Your municipality polygons: for example the official boundaries of the IGN (CNIG download centre, "Líneas límite
-- municipales", or the INSPIRE administrative units), loaded with ogr2ogr; the INE code is the 5-digit field (natcode's
-- last digits, or ine_code depending on the file). Adapt the table and column names below.
-- CREATE TABLE municipios (ine5 char(5), nombre text, geom geometry(MultiPolygon, 25830));

CREATE OR REPLACE VIEW unacasa.v_flood_ground_floors_map AS
SELECT m.ine5, m.nombre, m.geom,
       f.dwellings, f.ground_t100, f.recorded_t100, f.house_nofloor_t100, f.pct_ground_of_dwellings,
       CASE WHEN f.dwellings > 0 THEN round(100.0 * f.ground_t100 / f.dwellings, 2) END AS pct_exposed_ground_floor_homes
  FROM municipios m
  LEFT JOIN unacasa.flood_ground_floors_municipality f ON f.municipality_code = m.ine5;

-- The 20 municipalities with most homes at street level in the 100-year zone
SELECT municipality, province_code, ground_t100, recorded_t100, house_nofloor_t100, pct_ground_of_dwellings
  FROM unacasa.flood_ground_floors_municipality
 ORDER BY ground_t100 DESC
 LIMIT 20;
