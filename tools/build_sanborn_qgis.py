#!/usr/bin/env python3
"""Create and verify a portable, offline QGIS Sanborn review project.

Run with a Python interpreter that includes PyQGIS, e.g. /usr/bin/python3.
Input GeoJSONs must declare EPSG:32611; the four corrected source rasters must
already exist in the review output's rasters/ directory. No online basemap is
requested, and no canonical Stage 0 GIS data is changed.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from qgis.PyQt.QtCore import QSize, Qt
from qgis.PyQt.QtGui import QColor, QFont, QImage, QPainter, QPen
from qgis.core import (
    Qgis, QgsApplication, QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem,
    QgsCoordinateTransform, QgsFillSymbol, QgsLineSymbol, QgsMapRendererSequentialJob,
    QgsMapSettings, QgsMarkerSymbol, QgsPointXY, QgsProject, QgsRasterLayer,
    QgsRectangle, QgsReferencedRectangle, QgsRendererCategory, QgsSingleSymbolRenderer,
    QgsVectorFileWriter, QgsVectorLayer, QgsWkbTypes, NULL,
)

ROOT = Path(__file__).resolve().parents[1]
CRS = "EPSG:32611"
LAYER_SPECS = [
    ("candidate_1939", "January 1939 candidates - XY and heights provisional", "candidate", True),
    ("street_reservations", "Street reservations - not curb or carriageway edges", "candidate", True),
    ("footprints_1919", "1919 mapped footprints - earlier source state", "1919", True),
    ("footprints_1950", "1950 mapped footprints - later source state", "1950", False),
    ("controls", "Modern reference controls - fit and independent checks", "checks", True),
    ("residuals", "Transformation residuals - vectors at actual scale", "checks", True),
]
RASTER_IDS = ["1919_1019", "1919_1048", "1950_1019", "1950_1048"]
FOLLOWUP_SPECS = [
    ("frontage_diagnostics", "Toberman modern-parcel correspondence - provisional, diagnostic only (not fit)", "followup", False),
    ("frontage_residuals", "Toberman adopted residuals - actual scale, diagnostic only (not fit)", "followup", False),
]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalized(value):
    """Stable attribute values for readback verification, including QGIS NULL."""
    if value is None or value is NULL:
        return None
    if hasattr(value, "isNull") and value.isNull():
        return None
    if hasattr(value, "toString"):
        try:
            return value.toString(Qt.ISODateWithMs)
        except TypeError:
            return value.toString()
    if isinstance(value, (list, tuple)):
        return [normalized(v) for v in value]
    if isinstance(value, dict):
        return {str(k): normalized(v) for k, v in value.items()}
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def field_schema(layer):
    return [{"name": field.name(), "qvariant_type": int(field.type()),
             "subtype": int(field.subType()), "provider_type": field.typeName()}
            for field in layer.fields()]


def attribute_rows(layer, field_names):
    return Counter(json.dumps([normalized(feature[name]) for name in field_names],
                              ensure_ascii=False, sort_keys=True)
                   for feature in layer.getFeatures())


def check_geometries(layer):
    invalid, empty, count = [], [], 0
    for feature in layer.getFeatures():
        count += 1
        geometry = feature.geometry()
        if geometry.isNull() or geometry.isEmpty():
            empty.append(feature.id())
        elif not geometry.isGeosValid():
            invalid.append(feature.id())
    if invalid or empty:
        raise ValueError(f"{layer.name()}: invalid geometries {invalid}; empty geometries {empty}")
    return count


def write_vector(source, gpkg, layer_id, project, first):
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.layerName = layer_id
    options.fileEncoding = "UTF-8"
    options.actionOnExistingFile = (QgsVectorFileWriter.CreateOrOverwriteFile if first
                                    else QgsVectorFileWriter.CreateOrOverwriteLayer)
    # Keep the complete provider schema/attributes instead of reconstructing an
    # ad hoc memory layer with string-only evidence fields.
    result = QgsVectorFileWriter.writeAsVectorFormatV3(
        source, str(gpkg), project.transformContext(), options)
    if result[0] != QgsVectorFileWriter.NoError:
        raise RuntimeError(f"Cannot write {layer_id}: {result}")
    saved = QgsVectorLayer(f"{gpkg}|layername={layer_id}", source.name(), "ogr")
    if not saved.isValid() or saved.crs().authid() != CRS:
        raise RuntimeError(f"Invalid GeoPackage layer or CRS: {layer_id}")
    if saved.featureCount() != source.featureCount():
        raise RuntimeError(f"Feature count changed for {layer_id}")
    incoming = {field.name(): field for field in source.fields()}
    outgoing = {field.name(): field for field in saved.fields()}
    for name, field in incoming.items():
        if name not in outgoing:
            raise RuntimeError(f"Field lost from {layer_id}: {name}")
        if field.type() != outgoing[name].type() or field.subType() != outgoing[name].subType():
            raise RuntimeError(f"Field type changed in {layer_id}: {name}: {field.typeName()} -> {outgoing[name].typeName()}")
    if attribute_rows(source, list(incoming)) != attribute_rows(saved, list(incoming)):
        raise RuntimeError(f"Attribute values changed in GeoPackage layer {layer_id}")
    source_geometry = Counter(bytes(feature.geometry().asWkb()) for feature in source.getFeatures())
    saved_geometry = Counter(bytes(feature.geometry().asWkb()) for feature in saved.getFeatures())
    if source_geometry != saved_geometry:
        raise RuntimeError(f"Geometry coordinates/type changed in GeoPackage layer {layer_id}")
    check_geometries(saved)
    return saved


def describe(layer, title, explanation):
    metadata = layer.metadata()
    metadata.setTitle(title)
    metadata.setAbstract(explanation)
    metadata.setKeywords({"subject": ["Sanborn", "Hollywood", "January 1939", "provisional reconstruction"]})
    layer.setMetadata(metadata)
    layer.setCustomProperty("review_scope", explanation)


def style_vector(layer, layer_id):
    kind = QgsWkbTypes.geometryType(layer.wkbType())
    colors = {"candidate_1939": "#bd1d59", "footprints_1919": "#1370af",
              "footprints_1950": "#d18b24", "street_reservations": "#536469",
              "controls": "#27a29d", "residuals": "#c83d31", "stage0_comparison": "#655987",
              "frontage_diagnostics": "#b87813", "frontage_residuals": "#8c5605"}
    color = colors[layer_id]
    if kind == QgsWkbTypes.PolygonGeometry:
        fill = "189,29,89,34" if layer_id == "candidate_1939" else "255,255,255,0"
        symbol = QgsFillSymbol.createSimple({"color": fill, "outline_color": color,
                                             "outline_width": "0.50" if layer_id == "candidate_1939" else "0.30",
                                             "outline_style": "dash" if layer_id == "street_reservations" else "solid"})
    elif kind == QgsWkbTypes.LineGeometry:
        symbol = QgsLineSymbol.createSimple({"line_color": color, "line_width": "0.55",
                                             "line_style": "dash" if layer_id == "street_reservations" else "solid"})
    else:
        symbol = QgsMarkerSymbol.createSimple({"name": "triangle" if layer_id == "frontage_diagnostics" else "circle", "color": color,
                                               "outline_color": "#ffffff", "outline_width": "0.25", "size": "3.4"})
    layer.setRenderer(QgsSingleSymbolRenderer(symbol))
    if layer_id == "controls":
        role_name = next((name for name in ["role", "control_role", "usage", "fit_or_check"]
                          if name in layer.fields().names()), None)
        if role_name:
            values = sorted({str(feature[role_name]) for feature in layer.getFeatures()})
            categories = []
            for value in values:
                is_check = "check" in value.lower() or "withheld" in value.lower()
                is_diagnostic = "diagnostic" in value.lower()
                marker = QgsMarkerSymbol.createSimple({
                    "name": "diamond" if is_check else ("triangle" if is_diagnostic else "circle"),
                    "color": "#bd1d59" if is_check else ("#c68e19" if is_diagnostic else "#119990"),
                    "outline_color": "white", "outline_width": "0.3", "size": "3.8"})
                categories.append(QgsRendererCategory(value, marker, value))
            layer.setRenderer(QgsCategorizedSymbolRenderer(role_name, categories))
    if layer_id == "residuals" and "placement" in layer.fields().names():
        categories = []
        values = sorted({str(feature["placement"]) for feature in layer.getFeatures()})
        for value in values:
            line = QgsLineSymbol.createSimple({
                "line_color": "#147f91" if value == "adopted" else "#c83d31",
                "line_width": "0.6", "line_style": "solid" if value == "adopted" else "dash"})
            categories.append(QgsRendererCategory(value, line, value + " transformation residual"))
        layer.setRenderer(QgsCategorizedSymbolRenderer("placement", categories))


def render_overview(output, crs, extent, layers):
    settings = QgsMapSettings()
    settings.setLayers(layers)
    settings.setDestinationCrs(crs)
    settings.setBackgroundColor(QColor("#f7f5ee"))
    settings.setOutputSize(QSize(1560, 1020))
    settings.setExtent(extent)
    job = QgsMapRendererSequentialJob(settings)
    job.start()
    job.waitForFinished()
    errors = [error.message for error in job.errors()]
    if errors:
        raise RuntimeError(f"QGIS overview render errors: {errors}")
    canvas = QImage(1600, 1270, QImage.Format_ARGB32)
    canvas.fill(QColor("#f7f5ee"))
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QColor("#18333e"))
    painter.setFont(QFont("DejaVu Sans", 22, QFont.Bold))
    painter.drawText(24, 40, "Hollywood / Highland - January 1939 review")
    painter.setFont(QFont("DejaVu Sans", 12))
    painter.drawText(24, 72, "Provisional candidate outlines over 1950 source rasters | UTM zone 11N metres | Offline QGIS project")
    painter.drawImage(20, 92, job.renderedImage())
    painter.setPen(QPen(QColor("#a0a8a4"), 1))
    painter.drawRect(20, 92, 1560, 1020)
    painter.setPen(QColor("#18333e"))
    painter.setFont(QFont("DejaVu Sans", 11))
    painter.drawText(24, 1142, "Rose: provisional 1939 candidates    Dashed grey: street reservations (not curbs)    Background: revised 1950 sheets")
    painter.drawText(24, 1169, "Source-date outlines do not establish January 1939 continuity. The 6765-6773 front-region back edge includes a provisional cutoff.")
    painter.drawText(24, 1198, "Working positional review allowances are not confidence intervals or guaranteed bounds. Toggle dates, controls and Stage 0 for comparison.")
    painter.drawText(24, 1234, "Library of Congress, Geography and Map Division, Sanborn Maps Collection. Modern reference controls are optional layers.")
    # A geometric scale and explicit grid-north symbol; no true-north claim.
    metres_per_pixel = settings.visibleExtent().width() / 1560
    length = 50 / metres_per_pixel
    scale_x, scale_y = 50, 1076
    painter.setPen(QPen(QColor("white"), 7))
    painter.drawLine(scale_x, scale_y, round(scale_x + length), scale_y)
    painter.setPen(QPen(QColor("#18333e"), 3))
    painter.drawLine(scale_x, scale_y, round(scale_x + length), scale_y)
    painter.drawLine(scale_x, scale_y - 7, scale_x, scale_y + 7)
    painter.drawLine(round(scale_x + length), scale_y - 7, round(scale_x + length), scale_y + 7)
    painter.fillRect(scale_x - 4, scale_y - 29, round(length + 45), 21, QColor(255, 255, 255, 220))
    painter.drawText(scale_x - 3, scale_y - 12, "0")
    painter.drawText(round(scale_x + length - 18), scale_y - 12, "50 m")
    north_x, north_y = 1515, 158
    painter.fillRect(north_x - 45, north_y - 42, 92, 110, QColor(255, 255, 255, 225))
    painter.drawLine(north_x, north_y + 42, north_x, north_y)
    painter.drawLine(north_x, north_y, north_x - 9, north_y + 16)
    painter.drawLine(north_x, north_y, north_x + 9, north_y + 16)
    painter.drawText(north_x - 30, north_y - 13, "Grid N")
    painter.end()
    if not canvas.save(str(output / "qgis_overview.png")):
        raise RuntimeError("Could not save overview PNG")
    return [settings.visibleExtent().xMinimum(), settings.visibleExtent().yMinimum(),
            settings.visibleExtent().xMaximum(), settings.visibleExtent().yMaximum()]


def verify_relocation(output, expected):
    with tempfile.TemporaryDirectory(prefix="sanborn_qgis_portable_") as directory:
        target = Path(directory)
        for name in ["highland_sanborn.qgz", "highland_sanborn.gpkg"]:
            shutil.copy2(output / name, target / name)
        shutil.copytree(output / "rasters", target / "rasters")
        probe = QgsProject()
        try:
            if not probe.read(str(target / "highland_sanborn.qgz")):
                raise RuntimeError("Relocated QGIS project could not be opened")
            if len(probe.mapLayers()) != len(expected):
                raise RuntimeError("Relocated project lost layers")
            results = []
            for layer in probe.mapLayers().values():
                key = layer.customProperty("review_layer_id")
                if key not in expected or not layer.isValid():
                    raise RuntimeError(f"Relocated layer is invalid or unrecognized: {layer.name()}")
                local_path = Path(layer.source().split("|", 1)[0]).resolve()
                if target.resolve() not in local_path.parents:
                    raise RuntimeError(f"Relocated layer still depends on original path: {layer.name()}")
                if layer.crs().authid() != CRS:
                    raise RuntimeError(f"Relocated CRS changed: {key}")
                entry = {"layer_id": key, "valid": True, "resolved_under_relocation_directory": True,
                         "crs": layer.crs().authid()}
                if isinstance(layer, QgsVectorLayer):
                    entry["feature_count"] = check_geometries(layer)
                    if entry["feature_count"] != expected[key]["feature_count"]:
                        raise RuntimeError(f"Relocated feature count changed: {key}")
                    if field_schema(layer) != expected[key]["output_fields"]:
                        raise RuntimeError(f"Relocated field schema changed: {key}")
                else:
                    entry.update({"width": layer.width(), "height": layer.height()})
                results.append(entry)
            return {"passed": True, "copied_assets": "qgz + gpkg + complete rasters directory",
                    "layers": sorted(results, key=lambda entry: entry["layer_id"])}
        finally:
            probe.clear()


def build(source_dir, output):
    specs = list(LAYER_SPECS)
    if (source_dir / "stage0_comparison.geojson").is_file():
        specs.append(("stage0_comparison", "Stage 0 boxes - invented dimensions (before comparison)", "stage0", True))
    source_paths = {name: source_dir / f"{name}.geojson" for name, _, _, _ in specs}
    followup_ids = set()
    for spec in FOLLOWUP_SPECS:
        name = spec[0]
        path = source_dir.parent / "followup" / "north_frontage" / f"{name}.geojson"
        if path.is_file():
            specs.append(spec)
            source_paths[name] = path
            followup_ids.add(name)
    raster_paths = {name: output / "rasters" / f"{name}.tif" for name in RASTER_IDS}
    missing = [str(path) for path in list(source_paths.values()) + list(raster_paths.values()) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Required prepared inputs missing:\n" + "\n".join(missing))
    if output == (ROOT / "examples/highland_stage0").resolve():
        raise ValueError("Review GIS must not overwrite the canonical Stage 0 examples")
    project = QgsProject.instance()
    project.clear()
    crs = QgsCoordinateReferenceSystem(CRS)
    project.setCrs(crs)
    root = project.layerTreeRoot()
    groups = {
        "candidate": root.addGroup("January 1939 - provisional review"),
        "1919": root.addGroup("1919 Sanborn - earlier source state (toggle)"),
        "1950": root.addGroup("1950 Sanborn - later source state (toggle)"),
        "checks": root.addGroup("Modern controls and transformation checks (optional)"),
        "stage0": root.addGroup("Synthetic Stage 0 comparison (optional)"),
        "followup": root.addGroup("Toberman parcel diagnostics - provisional correspondence, not fit (optional)"),
    }
    gpkg = output / "highland_sanborn.gpkg"
    prepared = {}
    # Read/validate every input before replacing any review GeoPackage.
    for name, title, group, visible in specs:
        source = QgsVectorLayer(str(source_paths[name]), title, "ogr")
        if not source.isValid() or source.crs().authid() != CRS:
            raise ValueError(f"{name} must be valid GeoJSON explicitly declared {CRS}")
        check_geometries(source)
        prepared[name] = source
    raster_layers = {}
    for name, path in raster_paths.items():
        raster = QgsRasterLayer(str(path), f"{name.replace('_', ' - sheet ')} georeferenced source", "gdal")
        if not raster.isValid() or raster.crs().authid() != CRS:
            raise ValueError(f"Raster must be valid {CRS}: {name}")
        raster_layers[name] = raster
    report = {"qgis_version": Qgis.QGIS_VERSION, "projected_crs": CRS,
              "target_date": "1939-01", "historical_accuracy_claim": False,
              "canonical_stage0_modified": False, "network_basemap_used": False,
              "project_relative_paths": True, "vector_layers": {}, "followup_vector_layers": {}, "rasters": {},
              "limitations": "Registration to modern controls does not prove historical stability. Candidate January 1939 continuity and metric heights remain provisional. The 6765-6773 front region has a partly pasted-seam cutoff, not a measured rear wall; geometry_semantics and provisional_cutoff_segments_json preserve this distinction. Street reservations are not curb lines. Positional allowances are working review allowances, not confidence intervals or guaranteed bounds. Candidate-outline disagreements with nominal street-reservation guides remain visible rather than being snapped to an assumed curb. The optional Toberman parcel diagnostics are a separate provisional modern-property correspondence group, not fitting controls or independent evidence of historical wall identity."}
    saved_vectors, expected = {}, {}
    for index, (name, title, group, visible) in enumerate(specs):
        source = prepared[name]
        saved = write_vector(source, gpkg, name, project, first=index == 0)
        saved.setCustomProperty("review_layer_id", name)
        style_vector(saved, name)
        explanation = ("Original Stage 0 synthetic geometry, retained only for before/after comparison. Its positions and dimensions are invented placeholders, not historical map measurements."
                       if name == "stage0_comparison" else report["limitations"] + " Complete source/date/uncertainty attributes are preserved from the derived GeoJSON. See the research evidence tables for source-state decisions.")
        if name in followup_ids:
            explanation = ("Three modern County parcel references compared with the unchanged adopted northern transformation. Their correspondence to historical Toberman walls is provisional. These are diagnostic-only, correlated parcel observations, not fitting controls; they remain separate from the earlier bank parcel diagnostic group and original independent map checks. The 10 m working allowance is not a confidence interval or guaranteed bound. All source attributes and actual-scale residual geometry are preserved.")
        describe(saved, title, explanation)
        project.addMapLayer(saved, False)
        node = groups[group].addLayer(saved)
        node.setItemVisibilityChecked(visible)
        saved_vectors[name] = saved
        result_group = "followup_vector_layers" if name in followup_ids else "vector_layers"
        report[result_group][name] = {
            "feature_count": saved.featureCount(), "valid_geometries": True,
            "crs": saved.crs().authid(), "input_sha256": digest(source_paths[name]),
            "input_fields": field_schema(source), "output_fields": field_schema(saved),
            "source_field_types_preserved": True, "attribute_values_preserved": True,
            "geometry_bytes_preserved": True,
            "geometry_type": QgsWkbTypes.displayString(saved.wkbType()),
            "default_visibility": visible and group not in {"checks", "stage0", "1919", "followup"},
        }
        expected[name] = report[result_group][name]
    for name, raster in raster_layers.items():
        raster.setCustomProperty("review_layer_id", name)
        describe(raster, raster.name(), "Sanborn source raster transformed to UTM 11N. Source year is a map state, not proof of January 1939 conditions. Raster registration and independent check residuals are documented in the research report.")
        project.addMapLayer(raster, False)
        groups[name[:4]].addLayer(raster)
        report["rasters"][name] = {"crs": raster.crs().authid(), "width": raster.width(),
                                   "height": raster.height(), "bands": raster.bandCount(),
                                   "sha256": digest(raster_paths[name]), "valid": True}
        expected[name] = report["rasters"][name]
    groups["1919"].setItemVisibilityChecked(False)
    groups["checks"].setItemVisibilityChecked(False)
    groups["stage0"].setItemVisibilityChecked(False)
    groups["followup"].setItemVisibilityChecked(False)
    groups["candidate"].setExpanded(True)
    groups["1950"].setExpanded(True)
    groups["1919"].setExpanded(False)
    groups["checks"].setExpanded(False)
    groups["stage0"].setExpanded(False)
    groups["followup"].setExpanded(False)
    transform = QgsCoordinateTransform(QgsCoordinateReferenceSystem("EPSG:4326"), crs, project)
    anchor = transform.transform(QgsPointXY(-118.338695, 34.101545))
    extent = QgsRectangle(anchor.x() - 60, anchor.y() - 100, anchor.x() + 250, anchor.y() + 110)
    report["original_stage0_origin_utm_m"] = [anchor.x(), anchor.y()]
    report["requested_local_view_m"] = [-60, -100, 250, 110]
    project.setTitle("California Auto Club - Highland Sanborn review (January 1939 provisional)")
    metadata = project.metadata()
    metadata.setTitle(project.title())
    metadata.setAbstract(report["limitations"] + " Default view shows provisional candidates over 1950 scans. Toggle date groups and optional control/residual layers for review. This project is independent of Stage 0.")
    project.setMetadata(metadata)
    project.setFileName(str(output / "highland_sanborn.qgz"))
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent, crs))
    if not project.write():
        raise RuntimeError("Could not save review QGIS project")
    report["rendered_extent_utm_m"] = render_overview(output, crs, extent, [
        saved_vectors["candidate_1939"], saved_vectors["street_reservations"],
        raster_layers["1950_1019"], raster_layers["1950_1048"],
    ])
    report["relocation_check"] = verify_relocation(output, expected)
    report["vector_layer_count"] = len(report["vector_layers"]) + len(report["followup_vector_layers"])
    report["project_layer_count"] = len(expected)
    (output / "qgis_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"project": "highland_sanborn.qgz", "qgis_version": Qgis.QGIS_VERSION,
                      "vector_counts": {k: v["feature_count"] for k, v in report["vector_layers"].items()},
                      "followup_vector_counts": {k: v["feature_count"] for k, v in report["followup_vector_layers"].items()},
                      "raster_count": len(raster_layers), "relative_paths": True,
                      "portable_relocation_passed": report["relocation_check"]["passed"]}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "research/sanborn_highland/derived")
    parser.add_argument("--output", type=Path, default=ROOT / "examples/highland_sanborn_review")
    args = parser.parse_args()
    app = QgsApplication([], False)
    app.initQgis()
    try:
        build(args.input.resolve(), args.output.resolve())
    finally:
        QgsProject.instance().clear()
        app.exitQgis()


if __name__ == "__main__":
    main()
