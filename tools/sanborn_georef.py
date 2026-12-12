"""Reproducible MapSnap interpretation and independent control analysis.

Run with /usr/bin/python3 (NumPy, PyProj, GDAL). Coordinates of source picks
are native downloaded JPEG pixels. MapSnap's annotation-declared resource
extent is assumed to correspond to the current raster's full extent.
"""
from pathlib import Path
import json
import math
import numpy as np
from PIL import Image
from pyproj import Transformer

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'research/sanborn_highland'
WGS_MERC = Transformer.from_crs(4326, 3857, always_xy=True)
MERC_UTM = Transformer.from_crs(3857, 32611, always_xy=True)
WGS_UTM = Transformer.from_crs(4326, 32611, always_xy=True)


def projected(points, transformer):
    a = np.asarray(points, dtype=float)
    return np.array(transformer.transform(a[:, 0], a[:, 1])).T


def affine(source, target):
    p = np.asarray(source, dtype=float)
    return np.linalg.lstsq(np.c_[p, np.ones(len(p))], target, rcond=None)[0]


def similarity(source, target):
    """Four-parameter reflection-aware image-to-ground similarity as affine B."""
    p = np.asarray(source, dtype=float) * [1, -1]
    q = np.asarray(target, dtype=float)
    c, d = p.mean(axis=0), q.mean(axis=0)
    x, y = p-c, q-d
    denominator = np.sum(x*x)
    if denominator <= 0:
        raise ValueError('Degenerate similarity fit')
    a = np.sum(x*y)/denominator
    b = np.sum(x[:, 0]*y[:, 1]-x[:, 1]*y[:, 0])/denominator
    m = np.array([[a, -b], [b, a]])
    translation = d-m@c
    return np.vstack((np.diag([1, -1])@m.T, translation))


def apply(points, matrix):
    p = np.asarray(points, dtype=float)
    return np.c_[p, np.ones(len(p))] @ matrix


def annotation_matrix(sheet_id):
    annotation = json.loads((DATA/'raw'/f'{sheet_id}_annotation.json').read_text())
    gcps = annotation['body']['features']
    pixels = np.array([g['properties']['resourceCoords'] for g in gcps])
    target = projected([g['geometry']['coordinates'] for g in gcps], WGS_MERC)
    method = annotation['body']['transformation']['type']
    matrix = similarity(pixels, target) if method == 'helmert' else affine(pixels, target)
    native = Image.open(DATA/'raw'/f'{sheet_id}.jpg').size
    resource = annotation['target']['source']
    # Assume corresponding full extents. The downloaded JPEG and saved LoC
    # info.json agree; MapSnap declares a resource 2–3 pixels larger. A resize
    # lineage has not been demonstrated. Apply this convention exactly once.
    matrix[0] *= resource['width']/native[0]
    matrix[1] *= resource['height']/native[1]
    return annotation, matrix


def original_prediction(sheet_id, pixels):
    _, matrix = annotation_matrix(sheet_id)
    return projected(apply(pixels, matrix), MERC_UTM)


def get_controls():
    city = {f['properties']['control_id']: f for f in json.loads(
        (DATA/'reference/candidate_controls.geojson').read_text())['features']}
    records = []
    for item in json.loads((DATA/'south_control_pixels.json').read_text())['controls']:
        c = dict(item)
        c['reference_lonlat'] = city[c['control_id']]['geometry']['coordinates']
        c['source_id'] = 'LA_CITY'
        records.append(c)
    north = json.loads((DATA/'reference/north_control_pixels.json').read_text())['records']
    for sheet in north:
        for item in sheet['independent_checks']:
            records.append({'sheet_id': sheet['sheet'], 'control_id': item['control_id'],
                'pixel': item['pixel_xy'], 'role': 'check',
                'reference_lonlat': item['geographic_control_lonlat'],
                'pixel_uncertainty': item['picking_uncertainty_px'],
                'method': item['observed_feature'], 'source_id': 'LA_CITY',
                'historical_caveat': item['notes']})
        for item in sheet['parcel_diagnostics']:
            records.append({'sheet_id': sheet['sheet'], 'control_id': item['control_id'],
                'pixel': item['pixel_xy'], 'role': 'diagnostic_only_not_fit',
                'reference_lonlat': item['geographic_control_lonlat'],
                'pixel_uncertainty': item['picking_uncertainty_px'],
                'method': item['reference_kind'], 'source_id': 'LA_PARCEL',
                'historical_caveat': item['notes']})
    return records


def metrics(errors):
    e = np.asarray(errors, dtype=float)
    if len(e) == 0:
        return {'count': 0, 'rmse_m': None, 'max_m': None}
    return {'count': len(e), 'rmse_m': float(np.sqrt(np.mean(e*e))),
            'max_m': float(e.max()), 'median_m': float(np.median(e))}


def analyze():
    records = get_controls()
    summary = {'analysis_date': '2026-12-12', 'analysis_crs': 'EPSG:32611',
        'method': 'MapSnap projected-default interpretation: fit GCPs in EPSG:3857; account for image y handedness; convert predictions to UTM zone 11N for metre residuals. Assume the annotation-declared resource extent corresponds to the native JPEG full extent. This is an explicit normalization convention, not a verified derivative-resize history or exact reproduction of Allmaps browser rendering.',
        'independence': 'City controls and manual pixels selected independently of MapSnap GCPs. South fit/check split fixed before fitting. Held-out points share one modern reference dataset and are not statistically independent surveys. Three county diagnostics are correlated vertices on one bank parcel; none enters a fit and historic correspondence remains uncertain.',
        'accuracy_limit': 'Residuals measure agreement with modern cartographic controls, not surveyed 1939 accuracy, cadastral/legal correctness, or uncertainty of feature dates. The 5/10 m working review allowances are neither guaranteed bounds nor statistical confidence intervals.',
        'mask_limit': 'Some checks lie just outside the annotation clipping mask but on the same principal map: two northern 1950 checks by about 107/118 annotation pixels and several southern controls by about 11–72 pixels. These are diagnostics of the transformation extension, not all observations inside the rendered mask. The separate 1950 northern inset is excluded.',
        'sheets': [], 'controls': []}
    for sid in ['1919_1019', '1919_1048', '1950_1019', '1950_1048']:
        rows = [c for c in records if c['sheet_id'] == sid]
        pixels = np.array([c['pixel'] for c in rows])
        targets = projected([c['reference_lonlat'] for c in rows], WGS_UTM)
        original = original_prediction(sid, pixels)
        original_error = np.linalg.norm(original-targets, axis=1)
        diagnostic = np.array([c['role'] == 'diagnostic_only_not_fit' for c in rows])
        fit = np.array([c['role'] == 'fit' for c in rows])
        a, merc = annotation_matrix(sid)
        # Mercator-to-UTM is mildly nonlinear. A grid fit produces a raster
        # geotransform; retain and report its maximum approximation separately.
        width, height = Image.open(DATA/'raw'/f'{sid}.jpg').size
        grid = np.array([[x, y] for x in np.linspace(0, width, 5)
                         for y in np.linspace(0, height, 5)])
        grid_ground = original_prediction(sid, grid)
        adopted = affine(grid, grid_ground)
        mode = 'mapsnap_original_projected_approximation'
        transform_id = sid + '_mapsnap_projected'
        # North remains the original placement for an honest comparison until
        # a supported local placement has been chosen by the review.
        local = None
        if np.any(fit):
            adopted = affine(pixels[fit], targets[fit])
            local_predictions = apply(pixels, adopted)
            local_errors = np.linalg.norm(local_predictions-targets, axis=1)
            local = {'fit': metrics(local_errors[fit]),
                     'withheld_checks': metrics(local_errors[~fit & ~diagnostic])}
            mode = 'local_affine_four_city_controls'
            transform_id = sid + '_independent_affine'
        adopted_prediction = apply(pixels, adopted)
        adopted_error = np.linalg.norm(adopted_prediction-targets, axis=1)
        record = {'sheet_id': sid, 'original_transform_type': a['body']['transformation'],
            'original_gcps': len(a['body']['features']),
            'original_independent_checks': metrics(original_error[~diagnostic]),
            'original_parcel_diagnostics': metrics(original_error[diagnostic]),
            'local_affine': local, 'adopted_transform_id': transform_id,
            'adopted_method': mode, 'adopted_affine_native_pixel_to_utm': adopted.tolist(),
            'adopted_withheld_checks': metrics(adopted_error[~fit & ~diagnostic]),
            'adopted_parcel_diagnostics': metrics(adopted_error[diagnostic]),
            'native_jpeg_size': [width, height],
            'annotation_resource_size': [a['target']['source']['width'], a['target']['source']['height']],
            'dimension_normalization': 'Assumed correspondence of annotation resource and native JPEG full extents. Available saved LoC info.json files agree with native JPEG dimensions; no info.json was obtained for 1950_1048.',
            'mercator_utm_grid_approximation_max_m': float(np.max(np.linalg.norm(
                apply(grid, affine(grid, grid_ground))-grid_ground, axis=1))),
            'uncertainty_m': 10.0 if sid == '1950_1019' else 5.0,
            'uncertainty_kind': 'Working review allowance; neither a guaranteed bound nor a statistical confidence interval',
            'scope_note': 'Georeferenced source-state tracing only; every 1939 transfer is provisional.'}
        summary['sheets'].append(record)
        for row, target, pred0, pred1, e0, e1 in zip(rows, targets, original,
                adopted_prediction, original_error, adopted_error):
            summary['controls'].append(dict(row, reference_utm=target.tolist(),
                original_utm=pred0.tolist(), adopted_utm=pred1.tolist(),
                original_residual_m=float(e0), adopted_residual_m=float(e1)))
    return summary


if __name__ == '__main__':
    report = analyze()
    (DATA/'transform_validation.json').write_text(json.dumps(report, indent=2)+'\n')
    for sheet in report['sheets']:
        print(sheet['sheet_id'], 'original:', sheet['original_independent_checks'],
              'adopted:', sheet['adopted_withheld_checks'],
              'parcel:', sheet['adopted_parcel_diagnostics'])
