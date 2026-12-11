"""Create a real QGIS project and GeoPackage for the provisional Highland scene.

Run with a Python interpreter that can import PyQGIS, e.g. /usr/bin/python3 on
the validated Linux setup. No network basemap or archival image is fetched.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from qgis.PyQt.QtCore import QSize, QVariant
from qgis.PyQt.QtGui import QColor
from qgis.core import (
    Qgis, QgsApplication, QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem,
    QgsCoordinateTransform, QgsFeature, QgsField, QgsFillSymbol, QgsGeometry,
    QgsMapRendererSequentialJob, QgsMapSettings, QgsPointXY, QgsProject,
    QgsRectangle, QgsReferencedRectangle, QgsRendererCategory, QgsVectorFileWriter,
    QgsVectorLayer,
)
from scene_contract import footprint_corners, load_scene, source_digest

ROOT = Path(__file__).resolve().parents[1]


def write_layer(layer, gpkg, name, project, first=False):
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.layerName = name
    options.fileEncoding = "UTF-8"
    options.actionOnExistingFile = (
        QgsVectorFileWriter.CreateOrOverwriteFile if first
        else QgsVectorFileWriter.CreateOrOverwriteLayer
    )
    result = QgsVectorFileWriter.writeAsVectorFormatV3(
        layer, str(gpkg), project.transformContext(), options
    )
    if result[0] != QgsVectorFileWriter.NoError:
        raise RuntimeError(f"Writing {name} failed: {result}")
    saved = QgsVectorLayer(f"{gpkg}|layername={name}", layer.name(), "ogr")
    if not saved.isValid() or saved.featureCount() != layer.featureCount():
        raise RuntimeError(f"Reopening {name} failed or lost features")
    return saved


def build(scene_path, output):
    scene = load_scene(scene_path, ROOT / "research/sources.csv")
    output.mkdir(parents=True, exist_ok=True)
    project = QgsProject.instance()
    project.clear()
    crs = QgsCoordinateReferenceSystem("EPSG:32611")
    project.setCrs(crs)
    origin = scene["coordinate_system"]["geographic_origin"]
    wgs = QgsCoordinateReferenceSystem("EPSG:4326")
    forward = QgsCoordinateTransform(wgs, crs, project)
    reverse = QgsCoordinateTransform(crs, wgs, project)
    anchor = forward.transform(QgsPointXY(origin["longitude"], origin["latitude"]))
    check = reverse.transform(anchor)
    if abs(check.x()-origin["longitude"]) > 1e-8 or abs(check.y()-origin["latitude"]) > 1e-8:
        raise RuntimeError("Coordinate transform round-trip failed")
    footprints = QgsVectorLayer("Polygon?crs=EPSG:32611", "Stage 0 boxes — unmeasured", "memory")
    provider = footprints.dataProvider()
    fields = [
        QgsField("feature_id", QVariant.String), QgsField("label", QVariant.String),
        QgsField("kind", QVariant.String), QgsField("geometry_status", QVariant.String),
        QgsField("source_ids", QVariant.String), QgsField("center_z_m", QVariant.Double),
        QgsField("height_m", QVariant.Double), QgsField("notes", QVariant.String),
    ]
    provider.addAttributes(fields); footprints.updateFields()
    for item in scene["primitives"]:
        points = [QgsPointXY(anchor.x()+x, anchor.y()+y) for x, y in footprint_corners(item)]
        geom = QgsGeometry.fromPolygonXY([points])
        if not geom.isGeosValid() or geom.area() <= 0:
            raise RuntimeError(f"Invalid footprint for {item['id']}")
        expected_area = item["size_m"][0] * item["size_m"][1]
        if abs(geom.area()-expected_area) > 1e-4:
            raise RuntimeError(f"Scale error for {item['id']}")
        feat = QgsFeature(footprints.fields())
        feat.setGeometry(geom)
        feat.setAttributes([
            item["id"], item["name"], item["kind"], item["geometry_status"],
            ";".join(item["source_ids"]), item["center_m"][2], item["size_m"][2], item["notes"]
        ])
        if not provider.addFeature(feat): raise RuntimeError("Could not add feature")
    footprints.updateExtents()
    gpkg = output / "highland_stage0.gpkg"
    saved = write_layer(footprints, gpkg, "stage0_boxes", project, first=True)
    colours = {"ground":"#dedfd5", "road":"#4f5a5c", "sidewalk":"#c9bfa9",
               "landmark":"#b49358", "mass":"#baa789", "boundary":"#c67365"}
    categories = []
    for kind, colour in colours.items():
        sym = QgsFillSymbol.createSimple({"color":colour,"outline_color":"#756d5b","outline_width":"0.15"})
        categories.append(QgsRendererCategory(kind, sym, kind + " (placeholder)"))
    saved.setRenderer(QgsCategorizedSymbolRenderer("kind", categories))
    # Draw taller objects last, so ground does not obscure the streets/masses.
    renderer = saved.renderer()
    from qgis.core import QgsFeatureRequest
    renderer.setOrderBy(QgsFeatureRequest.OrderBy([QgsFeatureRequest.OrderByClause('"center_z_m"', True)]))
    renderer.setOrderByEnabled(True)
    project.addMapLayer(saved)
    anchor_layer = QgsVectorLayer("Point?crs=EPSG:32611", "Origin and spawn — approximate", "memory")
    ap = anchor_layer.dataProvider()
    ap.addAttributes([QgsField("name",QVariant.String),QgsField("status",QVariant.String)]); anchor_layer.updateFields()
    for name, pt, status in [
        ("Modern intersection anchor", [0,0], "G01 approximate; not a survey or camera position"),
        ("Driving test spawn", scene["spawn"]["position_m"][:2], "Synthetic development placement"),
    ]:
        feat = QgsFeature(anchor_layer.fields()); feat.setAttributes([name,status])
        feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(anchor.x()+pt[0],anchor.y()+pt[1])))
        ap.addFeature(feat)
    anchor_layer.updateExtents()
    anchors = write_layer(anchor_layer,gpkg,"stage0_anchors",project)
    project.addMapLayer(anchors)
    # Preserve the old geographic route as a separate, hidden planning layer.
    route_path = ROOT / "research/route_audit_2026-12-10/route_options.geojson"
    routes = QgsVectorLayer(str(route_path),"Earlier route options — approximate", "ogr")
    if not routes.isValid(): raise RuntimeError("Cannot load original route options")
    planned = write_layer(routes,gpkg,"route_options_approximate",project)
    project.addMapLayer(planned)
    project.layerTreeRoot().findLayer(planned.id()).setItemVisibilityChecked(False)
    xmin,ymin,xmax,ymax=scene["bounds_m"]
    extent=QgsRectangle(anchor.x()+xmin-8,anchor.y()+ymin-8,anchor.x()+xmax+8,anchor.y()+ymax+8)
    project.setTitle("California Auto Club — Stage 0 (unmeasured geometry)")
    project.setFileName(str(output / "highland_stage0.qgz"))
    project.setFilePathStorage(Qgis.FilePathType.Relative)
    project.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(extent,crs))
    if not project.write(): raise RuntimeError("Could not save QGIS project")
    settings=QgsMapSettings();settings.setLayers([anchors,saved]);settings.setDestinationCrs(crs)
    settings.setBackgroundColor(QColor("#f6f3e9"));settings.setOutputSize(QSize(1400,1000));settings.setExtent(extent)
    job=QgsMapRendererSequentialJob(settings);job.start();job.waitForFinished()
    if not job.renderedImage().save(str(output/"qgis_overview.png")): raise RuntimeError("Could not save GIS preview")
    report={"scene_id":scene["scene_id"],"qgis_version":Qgis.QGIS_VERSION,
            "input_sha256":source_digest(scene_path),"projected_crs":crs.authid(),
            "origin_easting_m":anchor.x(),"origin_northing_m":anchor.y(),
            "origin_roundtrip_error_degrees":[check.x()-origin["longitude"],check.y()-origin["latitude"]],
            "box_count":saved.featureCount(),"anchor_count":anchors.featureCount(),
            "route_option_count":planned.featureCount(),"geometry_valid":True,
            "historical_georeferencing_performed":False,
            "limitations":"Synthetic box footprints and dimensions; no historic raster was aligned; no real road measurements."}
    (output/"qgis_report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=ROOT/"data/highland_stage0.json")
    parser.add_argument("--output",type=Path,default=ROOT/"build/highland")
    args=parser.parse_args()
    app=QgsApplication([],False);app.initQgis()
    try: build(args.input.resolve(),args.output.resolve())
    finally:
        QgsProject.instance().clear()
        app.exitQgis()


if __name__ == "__main__": main()
