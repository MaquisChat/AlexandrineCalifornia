"""Build source-tracked GIS geometry, rectified review rasters and scene patch.

Requires the raw inputs preserved under research/sanborn_highland. Uses the
system Python with GDAL/PyProj/NumPy. No network access or canonical scene edit.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import re
import numpy as np
from PIL import Image, ImageDraw
from osgeo import gdal, ogr, osr
from sanborn_georef import DATA, ROOT, WGS_UTM, affine, analyze, apply, projected
from scene_contract import footprint_corners
from sanborn_scene_contract import validate_patch, source_ids

gdal.UseExceptions()
OUTPUT = ROOT/'examples/highland_sanborn_review'
DERIVED = DATA/'derived'


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')


def geometry(ring):
    g = ogr.CreateGeometryFromJson(json.dumps({'type': 'Polygon', 'coordinates': [ring]}))
    if not g or not g.IsValid() or g.GetArea() <= 0:
        raise ValueError('Invalid/nonpositive digitized polygon')
    return g


def feature(ring, props, kind='Polygon'):
    return {'type': 'Feature', 'properties': props,
            'geometry': {'type': kind, 'coordinates': [ring] if kind == 'Polygon' else ring}}


def collection(path, features):
    write_json(path, {'type': 'FeatureCollection', 'name': path.stem,
        'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::32611'}},
        'features': features})


def rectangle(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]]


def approximate_extents(ring):
    # Minimum-area oriented rectangle of the convex hull, independent of OGR's
    # axis-aligned bounding box. A diagnostic envelope, not a measured facade.
    # Keep parent alive: OGR rings are borrowed objects.
    parent = geometry(ring).ConvexHull()
    pts = np.array(parent.GetGeometryRef(0).GetPoints())[:, :2]
    best = None
    for i in range(len(pts)-1):
        dx, dy = pts[i+1]-pts[i]
        theta = math.atan2(dy, dx)
        rot = np.array([[math.cos(theta), -math.sin(theta)],
                        [math.sin(theta), math.cos(theta)]])
        q = pts @ rot
        ext = q.max(0)-q.min(0)
        if best is None or np.prod(ext) < best[0]:
            best = (np.prod(ext), sorted(ext.tolist()))
    return best[1]


def make_raster(sheet, matrix):
    sid = sheet['sheet_id']
    raw = DATA/'raw'/f'{sid}.jpg'
    annotation = json.loads((DATA/'raw'/f'{sid}_annotation.json').read_text())
    image = Image.open(raw).convert('RGB')
    width, height = image.size
    image = image.resize((round(width/2), round(height/2)), Image.Resampling.LANCZOS)
    w, h = image.size
    arr = np.asarray(image)
    alpha = Image.new('L', (w, h), 0)
    selector = annotation['target']['selector']['value']
    values = re.search(r'points="([^"]+)"', selector).group(1)
    r = annotation['target']['source']
    polygon = [(float(p.split(',')[0])*w/r['width'],
                float(p.split(',')[1])*h/r['height']) for p in values.split()]
    ImageDraw.Draw(alpha).polygon(polygon, fill=255)
    ds = gdal.GetDriverByName('MEM').Create('', w, h, 4, gdal.GDT_Byte)
    b = matrix
    ds.SetGeoTransform((b[2, 0], b[0, 0]*width/w, b[1, 0]*height/h,
                        b[2, 1], b[0, 1]*width/w, b[1, 1]*height/h))
    srs = osr.SpatialReference(); srs.ImportFromEPSG(32611)
    ds.SetProjection(srs.ExportToWkt())
    for band in range(3):
        ds.GetRasterBand(band+1).WriteArray(arr[:, :, band])
        ds.GetRasterBand(band+1).SetColorInterpretation(
            [gdal.GCI_RedBand, gdal.GCI_GreenBand, gdal.GCI_BlueBand][band])
    ds.GetRasterBand(4).WriteArray(np.asarray(alpha))
    ds.GetRasterBand(4).SetColorInterpretation(gdal.GCI_AlphaBand)
    target = OUTPUT/'rasters'/f'{sid}.tif'
    target.parent.mkdir(exist_ok=True, parents=True)
    warped = gdal.Warp(str(target), ds, dstSRS='EPSG:32611',
        xRes=.2, yRes=.2, resampleAlg='bilinear', srcAlpha=True, dstAlpha=True,
        creationOptions=['TILED=YES', 'COMPRESS=DEFLATE', 'PREDICTOR=2'])
    warped.SetMetadata({'SOURCE_SHEET': sid, 'TARGET_DATE': '1939-01 (inferred only)',
        'TRANSFORM_ID': sheet['adopted_transform_id'],
        'POSITION_REVIEW_ALLOWANCE_M': str(sheet['uncertainty_m']),
        'WARNING': 'Source-state raster. Geographic checks use modern controls. Not a 1939 survey. 1950_1019 inset excluded. Review allowance is not a guaranteed bound.',
        'SOURCE_CREDIT': 'Library of Congress Geography and Map Division; MapSnap and OpenStreetMap contributors (ODbL annotations)'})
    warped.FlushCache(); warped = None; ds = None
    return {'file': str(target.relative_to(ROOT)), 'resolution_m': .2,
            'sha256': hashlib.sha256(target.read_bytes()).hexdigest()}


def build(skip_rasters=False):
    OUTPUT.mkdir(exist_ok=True, parents=True); DERIVED.mkdir(exist_ok=True)
    report = analyze()
    sheets = {s['sheet_id']: s for s in report['sheets']}
    base_path = ROOT/'data/highland_stage0.json'
    base_bytes = base_path.read_bytes(); base = json.loads(base_bytes)
    origin = base['coordinate_system']['geographic_origin']
    anchor = np.array(WGS_UTM.transform(origin['longitude'], origin['latitude']))
    traces = []
    for side in ['north', 'south']:
        traces += json.loads((DATA/f'{side}_footprints_pixels.json').read_text())['features']
    date_layers = {1919: [], 1950: []}
    trace_lookup = {}
    trace_records = {item['id']: item for item in traces}
    dimension_rows = []
    for item in traces:
        sid = f"{item['year']}_{item['sheet']}"
        s = sheets[sid]
        ring = apply(item['pixel_ring'], np.array(s['adopted_affine_native_pixel_to_utm'])).tolist()
        area = geometry(ring).GetArea()
        span = approximate_extents(ring)
        props = {'feature_id': item['id'], 'label': ' / '.join(item['source_labels']),
            'source_id': item['source_id'], 'source_sheet': sid,
            'source_date': '1919' if item['year'] == 1919 else '1950-11 revised state',
            'target_date': '1939-01', 'target_status': item['target_status_recommended'],
            'xy_status': item.get('xy_status', 'map_derived_provisional'),
            'height_status': 'source_state_annotations_not_adopted' if item.get('source_height_annotations') else 'not_measured',
            'transform_id': s['adopted_transform_id'],
            'position_allowance_m': s['uncertainty_m'],
            'trace_tolerance_px': item['tracing_tolerance_px'],
            'area_m2': area, 'envelope_short_m': span[0], 'envelope_long_m': span[1],
            'geometry_semantics': item.get('geometry_semantics',
                'Source-date outer-shell trace; exact January 1939 continuity is not established by this map alone.'),
            'geometry_role': item.get('scene_role', 'ground_envelope'),
            'parent_trace_id': item.get('parent_trace_id', ''),
            'source_refinement_id': item.get('source_refinement_id', ''),
            'provisional_cutoff_segments_json': json.dumps(item.get('provisional_cutoff_segments', [])),
            'boundary_note': item.get('boundary_note', ''),
            'evidence_ids_json': json.dumps(item.get('evidence_ids', [])),
            'source_height_annotations_json': json.dumps(item.get('source_height_annotations', [])),
            'notes': item['notes'], 'source_url': 'https://www.loc.gov/item/' +
                ('sanborn00656_021/' if item['year'] == 1919 else 'sanborn00656_059/')}
        ft = feature(ring, props); date_layers[item['year']].append(ft)
        trace_lookup[item['id']] = ft
        dimension_rows.append({k: props[k] for k in ['feature_id', 'source_sheet',
            'area_m2', 'envelope_short_m', 'envelope_long_m', 'position_allowance_m', 'target_status']})
    for year, items in date_layers.items():
        collection(DERIVED/f'footprints_{year}.geojson', items)

    control_features, residual_features = [], []
    for c in report['controls']:
        props = {k: v for k, v in c.items() if k not in ['pixel', 'reference_lonlat',
            'reference_utm', 'original_utm', 'adopted_utm']}
        props['pixel_x'], props['pixel_y'] = c['pixel']
        props['fit_role'] = c['role']
        control_features.append(feature(c['reference_utm'], props, 'Point'))
        for which in ['original', 'adopted']:
            residual_features.append(feature([c[f'{which}_utm'], c['reference_utm']],
                dict(props, placement=which, residual_m=c[f'{which}_residual_m']), 'LineString'))
    collection(DERIVED/'controls.geojson', control_features)
    collection(DERIVED/'residuals.geojson', residual_features)
    collection(DERIVED/'stage0_comparison.geojson', [feature(
        (np.array(footprint_corners(i))+anchor).tolist(),
        {'feature_id': i['id'], 'kind': i['kind'], 'label': i['name'],
         'geometry_status': 'invented_placeholder', 'notes': i['notes']})
        for i in base['primitives']])

    city = {f['properties']['control_id']: f for f in json.loads(
        (DATA/'reference/candidate_controls.geojson').read_text())['features']}
    def node(control):
        return projected([city[control]['geometry']['coordinates']], WGS_UTM)[0]-anchor
    center = node('LA_INT_22506')
    east = node('LA_INT_22503')-center
    east /= np.linalg.norm(east)
    north = np.array([-east[1], east[0]])
    def street_ring(e0, n0, e1, n1):
        return [(center+e*east+n*north).tolist() for e, n in rectangle(e0, n0, e1, n1)]
    row = 30.48
    reservations = [
        ('hollywood_reservation', street_ring(-65, -row/2, 180, row/2),
         ['M19N','M19S','M50N','M50S'], '100 ft printed in both editions'),
        ('highland_reservation_1939', street_ring(-row/2, -90, row/2, 92),
         ['M50N','M50S','HWIDEN','PHWIDEN'], '100 ft widened reservation supported by 1937 dedication'),
        ('highland_reservation_1919', street_ring(-21.336/2, -90, 21.336/2, 92),
         ['M19N','M19S'], 'Earlier 70 ft reservation; comparison only; no 1939 claim')]
    row_features = []
    for rid, ring, sources, notes in reservations:
        row_features.append(feature((np.array(ring)+anchor).tolist(), {
            'feature_id': rid, 'label': notes, 'source_id': ';'.join(sources),
            'source_date': '1919' if rid.endswith('1919') else '1939-01 inference',
            'width_m': 21.336 if rid.endswith('1919') else row,
            'width_status': 'nominal_documentary_reservation',
            'placement_status': 'modern_axis_alignment_inferred',
            'position_allowance_m': 5.0,
            'notes': 'Nominal straight reservation guides, aligned to modern City axes. Not curb geometry; excludes surveyed corner returns and grade.'}))
    collection(DERIVED/'street_reservations.geojson', row_features)

    patch = {'review_schema_version': 1, 'scene_id': 'highland_sanborn_review',
        'target_date': '1939-01', 'base_scene_sha256': hashlib.sha256(base_bytes).hexdigest(),
        'coordinate_system': base['coordinate_system'], 'bounds_m': [-70, -95, 245, 100],
        'remove_feature_ids': [i['id'] for i in base['primitives'] if i['kind'] in
            ['road','sidewalk','mass','landmark']], 'features': [],
        'notes': 'Review candidate only. Ten building/frontage components use provisional map XY with independent evidence of their presence before January 1939. The new 6765-6773 front-region cutoff partly follows a pasted-map seam and is not a measured rear wall. The two Pickwick-group components retain their separate corrected-plan configurations as hypotheses. The 1950 northern sheet has 7.3 m RMS error against independent map checks and a 10 m working review allowance, not a guaranteed bound. Diagnostics from three vertices on one modern bank parcel show closer local agreement but do not prove historical correspondence. The bank upper placement uses a printed corner-tower region with inferred level assignment; its 24/22/6 m vertical segmentation remains synthetic. The former upper rectangles remain hidden comparison objects. Metric Z and carriageway/sidewalk division remain unmeasured for January 1939. The 1919/1950 maps are source states, not 1939 snapshots. Canonical Stage0 and Unreal bytes are unchanged.'}
    settings = {
        'n50_bank_ground': ('First National Bank: provisional ground envelope',24.0,['H01','P01','KEY50'],[.66,.46,.30]),
        'n50_toberman_west': ('Western commercial group: provisional',8.0,['H01','P01'],[.64,.52,.37]),
        'n50_toberman_east': ('Toberman commercial group: provisional',8.0,['H01','P01'],[.69,.58,.42]),
        'n50_frontage_6765_6773_region': ('6765-6773 frontage: provisional rear cutoff',8.0,['P01','CITYINV_EXP'],[.64,.54,.40]),
        'n50_mccadden_east_corner': ('6745-6747 corner: inferred Pickwick-group shell',6.0,['P01','CITYINV_EXP'],[.59,.47,.35]),
        'n50_store_6743': ('6743 store: inferred Pickwick-group shell',6.0,['P01','CITYINV_EXP'],[.61,.51,.38]),
        's50_bank_southeast': ('Bank of America: low 1935 conversion',5.5,['P01','H01'],[.69,.62,.46]),
        's50_hollywood_theatre': ('Hollywood Theatre: rear extent unresolved',7.0,['P01','H03'],[.63,.42,.32]),
        's50_millers_envelope': ('6740 commercial shell: provisional',9.0,['P01'],[.58,.49,.36]),
        's50_christie_hotel': ('Hotel Christie: provisional shell',30.0,['P01','H01','PHWIDEN'],[.64,.59,.46]),
    }
    def scene_feature(fid, name, ring, kind, height, sources, xy_status, transform,
                      allowance, notes, comparison=False, base_z=0.0, color=None, states=None):
        return {'id': fid, 'name': name, 'kind': kind,
            'footprint_local_m': [[round(x,5),round(y,5)] for x,y in ring],
            'base_z_m': base_z, 'height_m': height, 'xy_status': xy_status,
            'z_status': 'invented_placeholder',
            'target_date_status': 'not_asserted_for_1939' if comparison else 'inferred_for_1939',
            'source_ids': sources, 'map_states': states or [], 'transform_id': transform,
            'uncertainty_m': allowance, 'notes': notes, 'color_rgb': color or [.5,.5,.5],
            'collision': not comparison, 'comparison_only': comparison}

    def attach_trace_evidence(item, fid):
        trace = trace_records[fid]
        item['geometry_semantics'] = trace.get('geometry_semantics',
            'Source-date outer-shell trace transferred as a provisional target-date hypothesis.')
        item['source_trace_id'] = fid
        item['parent_trace_id'] = trace.get('parent_trace_id', '')
        item['provisional_cutoff_segments'] = trace.get('provisional_cutoff_segments', [])
        item['boundary_note'] = trace.get('boundary_note', '')
        item['evidence_ids'] = trace.get('evidence_ids', [])
        if trace.get('source_height_annotations'):
            item['source_height_annotations'] = trace['source_height_annotations']
        return item
    candidate_geo = []
    for fid, (name, height, corroboration, color) in settings.items():
        ft = trace_lookup[fid]; props = ft['properties']; ring = ft['geometry']['coordinates'][0]
        local = np.array(ring)-anchor
        item = scene_feature(fid, name, local, 'landmark' if 'bank' in fid or 'christie' in fid else 'mass',
            height, [props['source_id']]+corroboration, props['xy_status'],
            props['transform_id'], props['position_allowance_m'],
            props['notes']+' Height is an unmeasured review extrusion, not 1939 architectural evidence.',
            color=color, states=['1950-11'])
        patch['features'].append(attach_trace_evidence(item, fid))
        candidate_geo.append(feature(ring, dict(props, label=name,
            target_status='inferred_for_1939', review_height_m=height,
            height_status='invented_placeholder', corroborating_sources=';'.join(corroboration))))
    collection(DERIVED/'candidate_1939.geojson', candidate_geo)
    # Optional wireframe comparisons remain hidden and noncollidable. Clip only
    # by inclusion: no geometry is silently truncated to the scene boundary.
    for ft in date_layers[1950]:
        props = ft['properties']
        if props['feature_id'] in settings or props['geometry_role'] == 'upper_region_reference':
            continue
        local = np.array(ft['geometry']['coordinates'][0])-anchor
        if np.any(local[:,0]>244) or np.any(local[:,1]>99) or np.any(local[:,1]<-94):
            continue
        item = scene_feature(props['feature_id'], props['label'],
            local, 'mass', 3.0, [props['source_id']], props['xy_status'],
            props['transform_id'], props['position_allowance_m'],
            props['notes']+' Wire comparison extrusion only; no 1939 or height claim.',
            comparison=True, states=['1950-11'], color=[.22,.49,.62])
        item['comparison_reason'] = 'Source-date configuration is not admitted as January 1939 building geometry.'
        patch['features'].append(attach_trace_evidence(item, props['feature_id']))
    # Preserve the former upper-box arrangement for reversible comparison.
    # These are synthetic XY objects, never relabelled as map-derived geometry.
    bank = next(i for i in patch['features'] if i['id']=='n50_bank_ground')
    points = np.array(bank['footprint_local_m'])[:-1]
    lo, hi = points.min(0), points.max(0); mid=(lo+hi)/2
    for fid, fraction, z, height in [('bank_upper_provisional',.60,24,22),
                                      ('bank_crown_provisional',.40,46,6)]:
        half=(hi-lo)*fraction/2
        item = scene_feature(fid, 'Previous review: synthetic bank upper box',
            rectangle(*(mid-half), *(mid+half)), 'landmark', height,
            ['H01'], 'invented_placeholder', 'provisional_layout', 10.0,
            'Superseded first-review massing. Fractional footprint setbacks are invented. The 24/22/6 m vertical stack is inherited from Stage0 and is not measured for January 1939. Hidden for comparison with the new printed-region placement hypothesis.',
            comparison=True, base_z=z,color=[.70,.55,.38])
        item['geometry_semantics'] = 'Synthetic rectangular upper-box footprint from the initial review; no historical map XY claim.'
        item['comparison_reason'] = 'Previous synthetic review option, retained for rollback and placement comparison; not source-date geometry.'
        patch['features'].append(item)
    # Use the printed octagonal region for upper placement only. The two stacked
    # segments share its exact XY: their 22/6 m split is a display segmentation,
    # not evidence of a real crown setback, floor height, or roof elevation.
    tower_id = 'n50_bank_tower_plan_region'
    tower = trace_lookup[tower_id]
    props = tower['properties']
    tower_local = np.array(tower['geometry']['coordinates'][0])-anchor
    for fid, z, height in [('bank_tower_region_hypothesis',24,22),
                            ('bank_tower_continuation_hypothesis',46,6)]:
        item = scene_feature(fid, 'Bank corner tower: source-region placement hypothesis',
            tower_local, 'landmark', height, ['M50N','H01','P01','KEY50'], 'inferred',
            props['transform_id'], props['position_allowance_m'],
            props['notes']+' Upper-level assignment is inferred. Both upper segments use the same printed region; the 24/22/6 m stack preserves the previous 52 m synthetic comparison height. It does not adopt source roof-line annotations as January 1939 metric dimensions and does not imply a measured crown setback.',
            base_z=z,color=[.70,.55,.38],states=['1950-11'])
        item = attach_trace_evidence(item, tower_id)
        item['geometry_semantics'] += ' Reused for synthetic upper placement; this Z segmentation is illustrative, not an authenticated level footprint.'
        patch['features'].append(item)
    # Nominal reservations are documentary. Their division into driving surface
    # and sidewalk is a reversible development choice (20m carriageway).
    road_half=10.0
    # Three abutting slabs avoid coplanar overlap at the intersection.
    surfaces=[('review_road_hollywood','road',street_ring(-65,-road_half,180,road_half),-.24,.24),
              ('review_road_highland_south','road',street_ring(-road_half,-90,road_half,-road_half),-.24,.24),
              ('review_road_highland_north','road',street_ring(-road_half,road_half,road_half,92),-.24,.24)]
    for side in [-1,1]:
        a,b=sorted([side*road_half,side*row/2])
        for x0,x1,suffix in [(-65,-row/2,'west'),(row/2,180,'east')]:
            surfaces.append((f'review_sidewalk_hwood_{side}_{suffix}','sidewalk',street_ring(x0,a,x1,b),0,.16))
        for y0,y1,suffix in [(-90,-row/2,'south'),(row/2,92,'north')]:
            surfaces.append((f'review_sidewalk_highland_{side}_{suffix}','sidewalk',street_ring(a,y0,b,y1),0,.16))
    for fid,kind,ring,z,h in surfaces:
        patch['features'].append(scene_feature(fid,
            'Provisional driving surface' if kind=='road' else 'Provisional sidewalk division',
            ring,kind,h,['HWIDEN','PHWIDEN','M19S','M50S','LA_CITY'],
            'invented_placeholder','provisional_layout',5.0,
            'The nominal 100 ft / 30.48 m reservation is documented. The 20 m carriageway and 5.24 m sidewalk per side are development placeholders. The axis follows modern City nodes. Side streets and corner returns are incomplete; curb positions and grade are not surveyed.',
            base_z=z,color=[.19,.22,.23] if kind=='road' else [.55,.54,.49]))
    validate_patch(base, patch['base_scene_sha256'], patch, source_ids(ROOT/'research/sources.csv'))
    write_json(ROOT/'data/highland_sanborn_review.json', patch)
    write_json(DATA/'transform_validation.json', report)
    with (DATA/'footprint_dimensions.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(dimension_rows[0]));writer.writeheader();writer.writerows(dimension_rows)
    raster_records=[]
    if skip_rasters:
        for s in report['sheets']:
            target = OUTPUT/'rasters'/f"{s['sheet_id']}.tif"
            if not target.is_file():
                raise FileNotFoundError(f'Existing raster required by --skip-rasters: {target}')
            raster_records.append({'file': str(target.relative_to(ROOT)), 'resolution_m': .2,
                'sha256': hashlib.sha256(target.read_bytes()).hexdigest()})
    else:
        for s in report['sheets']:
            raster_records.append(make_raster(s,np.array(s['adopted_affine_native_pixel_to_utm'])))
            print('Rectified',s['sheet_id'],flush=True)
    manifest={'source_state_polygons':len(traces),'candidate_building_shells':len(settings),
        'source_state_polygon_counts':{str(year):len(items) for year,items in date_layers.items()},
        'source_region_reference_count':sum(t.get('scene_role')=='upper_region_reference' for t in traces),
        'hidden_source_date_comparisons':sum(x['comparison_only'] and x['xy_status']!='invented_placeholder' for x in patch['features']),
        'hidden_previous_review_options':sum(x['comparison_only'] and x['xy_status']=='invented_placeholder' for x in patch['features']),
        'scene_patch_sha256':hashlib.sha256((ROOT/'data/highland_sanborn_review.json').read_bytes()).hexdigest(),
        'scene_visible_features':sum(not x['comparison_only'] for x in patch['features']),
        'scene_hidden_comparison_features':sum(x['comparison_only'] for x in patch['features']),
        'base_scene_sha256':patch['base_scene_sha256'],'coordinate_origin_utm':anchor.tolist(),
        'rasters':raster_records,'dimensions':dimension_rows,
        'limits':'All source XY placements are provisional; Z and curb division are unmeasured. The main northern 1950 transform has 7.3 m RMS check error; its inset is excluded. Review allowances are not guaranteed bounds. Unreal was not executed.'}
    write_json(DATA/'evidence_build_manifest.json',manifest)
    print('Built',len(traces),'source polygons;',len(settings),'candidate shells;',
          manifest['scene_visible_features'],'visible scene features;',
          manifest['scene_hidden_comparison_features'],'hidden comparisons')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--skip-rasters',action='store_true')
    build(parser.parse_args().skip_rasters)
