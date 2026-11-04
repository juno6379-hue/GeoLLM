-- transaction
-- parameters: []
SELECT txid_current_snapshot()::text AS snapshot, transaction_timestamp()::text AS transaction_time, current_setting('transaction_read_only') AS readonly, current_setting('transaction_isolation') AS isolation, PostGIS_Full_Version() AS postgis_version;

-- dataset_lineage
-- parameters: [286]
SELECT dataset_id,dataset_name,source_sha256 FROM public.s101_dataset WHERE dataset_id=%s;

-- original_coverage_rows
-- parameters: [286]
SELECT feature_instance_id,dataset_id,dataset_version_id,feature_record_id,feature_type_name,ST_SRID(geometry) AS srid,ST_IsValid(geometry) AS valid,ST_IsEmpty(geometry) AS empty,ST_AsGeoJSON(geometry,15)::jsonb AS geometry,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex,attributes FROM projection.s101_feature_current WHERE dataset_id=%s AND feature_type_name='DataCoverage' ORDER BY feature_instance_id;

-- all_source_obstructions
-- parameters: [286]
SELECT feature_instance_id,dataset_id,dataset_version_id,feature_record_id,feature_type_name,feature_type_code,ST_SRID(geometry) AS srid,ST_IsValid(geometry) AS valid,ST_IsEmpty(geometry) AS empty,GeometryType(geometry) AS geometry_type,ST_AsGeoJSON(geometry,15)::jsonb AS geometry,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex,attributes FROM projection.s101_feature_current WHERE dataset_id=%s AND feature_type_name='Obstruction' ORDER BY feature_instance_id;

-- source_feature_inventory
-- parameters: [286]
SELECT feature_type_name,GeometryType(geometry) AS geometry_type,count(*) AS rows FROM projection.s101_feature_current WHERE dataset_id=%s GROUP BY feature_type_name,GeometryType(geometry) ORDER BY feature_type_name,geometry_type;

-- unselected_polygon_candidates
-- parameters: [286]
SELECT feature_instance_id,dataset_id,dataset_version_id,feature_record_id,feature_type_name,ST_SRID(geometry) AS srid,ST_IsValid(geometry) AS valid,ST_AsGeoJSON(geometry,15)::jsonb AS geometry,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex,attributes FROM projection.s101_feature_current WHERE dataset_id=%s AND feature_type_name IN ('HarbourAreaAdministrative','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY feature_type_name,feature_instance_id LIMIT 100;

-- distances_origin_0
-- parameters: ["POINT(128.9226361111128 35.02796666666533)",286]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL ORDER BY distance_m,f.feature_instance_id;

-- coverage_origin_0
-- parameters: ["POINT(128.9226361111128 35.02796666666533)",286]
WITH reference AS (SELECT ST_GeomFromText(%s,4326) AS geom) SELECT f.feature_instance_id,ST_Covers(f.geometry,r.geom) AS reference_covered,ST_Distance(ST_Boundary(f.geometry)::geography,r.geom::geography,true) AS boundary_distance_m,ST_Distance(f.geometry::geography,r.geom::geography,true) AS domain_distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='DataCoverage' ORDER BY f.feature_instance_id;

-- dwithin_0_1000
-- parameters: ["POINT(128.9226361111128 35.02796666666533)",286,1000]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL AND ST_DWithin(f.geometry::geography,r.geom,%s,true) ORDER BY distance_m,f.feature_instance_id;

-- dwithin_0_3000
-- parameters: ["POINT(128.9226361111128 35.02796666666533)",286,3000]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL AND ST_DWithin(f.geometry::geography,r.geom,%s,true) ORDER BY distance_m,f.feature_instance_id;

-- dwithin_0_5000
-- parameters: ["POINT(128.9226361111128 35.02796666666533)",286,5000]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL AND ST_DWithin(f.geometry::geography,r.geom,%s,true) ORDER BY distance_m,f.feature_instance_id;

-- distances_origin_1
-- parameters: ["POINT(130 36)",286]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL ORDER BY distance_m,f.feature_instance_id;

-- coverage_origin_1
-- parameters: ["POINT(130 36)",286]
WITH reference AS (SELECT ST_GeomFromText(%s,4326) AS geom) SELECT f.feature_instance_id,ST_Covers(f.geometry,r.geom) AS reference_covered,ST_Distance(ST_Boundary(f.geometry)::geography,r.geom::geography,true) AS boundary_distance_m,ST_Distance(f.geometry::geography,r.geom::geography,true) AS domain_distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='DataCoverage' ORDER BY f.feature_instance_id;

-- dwithin_1_1000
-- parameters: ["POINT(130 36)",286,1000]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL AND ST_DWithin(f.geometry::geography,r.geom,%s,true) ORDER BY distance_m,f.feature_instance_id;

-- dwithin_1_3000
-- parameters: ["POINT(130 36)",286,3000]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL AND ST_DWithin(f.geometry::geography,r.geom,%s,true) ORDER BY distance_m,f.feature_instance_id;

-- dwithin_1_5000
-- parameters: ["POINT(130 36)",286,5000]
WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL AND ST_DWithin(f.geometry::geography,r.geom,%s,true) ORDER BY distance_m,f.feature_instance_id;

-- candidate_relations_923208
-- parameters: [923208,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_923247
-- parameters: [923247,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_922784
-- parameters: [922784,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_922856
-- parameters: [922856,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_923725
-- parameters: [923725,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924029
-- parameters: [924029,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924224
-- parameters: [924224,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924243
-- parameters: [924243,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924030
-- parameters: [924030,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924165
-- parameters: [924165,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924166
-- parameters: [924166,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924204
-- parameters: [924204,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;

-- candidate_relations_924251
-- parameters: [924251,286,286]
WITH reference AS (SELECT geometry FROM projection.s101_feature_current WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM projection.s101_feature_current f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id;