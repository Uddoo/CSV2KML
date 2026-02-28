#!/usr/bin/env python3
"""
将飞常准 (Variflight) CSV 航迹数据转换为 KML 文件。

用法: python csv2kml.py <input.csv> [output.kml]
"""

import csv
import sys
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom


def parse_csv(filepath):
    """读取 CSV 文件，返回航迹点列表。"""
    points = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            points.append(
                {
                    "utc_time": row["UTC TIME"],
                    "anum": row["Anum"],
                    "fnum": row["Fnum"],
                    "height": float(row["Height"]),   # 米
                    "speed": float(row["Speed"]),      # km/h
                    "angle": float(row["Angle"]),      # 航向角
                    "lon": float(row["Longitude"]),
                    "lat": float(row["Latitude"]),
                }
            )
    return points


def build_kml(points):
    """根据航迹点构建 KML ElementTree。"""
    fnum = points[0]["fnum"]
    anum = points[0]["anum"]
    start_time = points[0]["utc_time"]
    end_time = points[-1]["utc_time"]

    kml = ET.Element("kml", xmlns="http://www.opengis.net/kml/2.2")
    doc = ET.SubElement(kml, "Document")
    ET.SubElement(doc, "name").text = f"{fnum} ({anum}) - {start_time[:10]}"
    ET.SubElement(doc, "description").text = (
        f"Flight {fnum} | Aircraft {anum}\n"
        f"From {start_time} to {end_time} UTC\n"
        f"Track points: {len(points)}"
    )

    # ── 样式：航迹线 ──
    style_line = ET.SubElement(doc, "Style", id="flightPath")
    line_style = ET.SubElement(style_line, "LineStyle")
    ET.SubElement(line_style, "color").text = "ff0000ff"  # 红色 (aabbggrr)
    ET.SubElement(line_style, "width").text = "3"

    # ── 样式：航迹点 ──
    style_pt = ET.SubElement(doc, "Style", id="trackPoint")
    icon_style = ET.SubElement(style_pt, "IconStyle")
    ET.SubElement(icon_style, "scale").text = "0.4"
    icon = ET.SubElement(icon_style, "Icon")
    ET.SubElement(icon, "href").text = (
        "http://maps.google.com/mapfiles/kml/shapes/shaded_dot.png"
    )
    label_style = ET.SubElement(style_pt, "LabelStyle")
    ET.SubElement(label_style, "scale").text = "0"

    # ── 航迹线 (LineString) ──
    folder_line = ET.SubElement(doc, "Folder")
    ET.SubElement(folder_line, "name").text = "Flight Path"

    pm_line = ET.SubElement(folder_line, "Placemark")
    ET.SubElement(pm_line, "name").text = f"{fnum} Track"
    ET.SubElement(pm_line, "styleUrl").text = "#flightPath"
    ls = ET.SubElement(pm_line, "LineString")
    ET.SubElement(ls, "extrude").text = "1"
    ET.SubElement(ls, "tessellate").text = "1"
    ET.SubElement(ls, "altitudeMode").text = "absolute"
    coords_text = "\n".join(
        f"{p['lon']},{p['lat']},{p['height']}" for p in points
    )
    ET.SubElement(ls, "coordinates").text = coords_text

    # ── 航迹点 (Placemarks) ──
    folder_pts = ET.SubElement(doc, "Folder")
    ET.SubElement(folder_pts, "name").text = "Track Points"
    ET.SubElement(folder_pts, "visibility").text = "0"  # 默认折叠隐藏

    for i, p in enumerate(points):
        pm = ET.SubElement(folder_pts, "Placemark")
        ET.SubElement(pm, "name").text = f"#{i+1}"
        ET.SubElement(pm, "styleUrl").text = "#trackPoint"
        ET.SubElement(pm, "description").text = (
            f"Time: {p['utc_time']} UTC\n"
            f"Altitude: {p['height']:.0f} m\n"
            f"Speed: {p['speed']:.0f} km/h\n"
            f"Heading: {p['angle']:.0f}°"
        )
        point = ET.SubElement(pm, "Point")
        ET.SubElement(point, "altitudeMode").text = "absolute"
        ET.SubElement(point, "coordinates").text = (
            f"{p['lon']},{p['lat']},{p['height']}"
        )

    # ── 起点 / 终点标记 ──
    for label, p in [("Departure", points[0]), ("Arrival", points[-1])]:
        pm = ET.SubElement(doc, "Placemark")
        ET.SubElement(pm, "name").text = f"{label}: {p['utc_time']}"
        point = ET.SubElement(pm, "Point")
        ET.SubElement(point, "coordinates").text = (
            f"{p['lon']},{p['lat']},{p['height']}"
        )

    return ET.ElementTree(kml)


def prettify(tree):
    """返回格式化后的 XML 字符串。"""
    raw = ET.tostring(tree.getroot(), encoding="unicode")
    parsed = minidom.parseString(raw)
    return parsed.toprettyxml(indent="  ", encoding=None)


def main():
    if len(sys.argv) < 2:
        print(f"用法: python {sys.argv[0]} <input.csv> [output.kml]")
        sys.exit(1)

    csv_path = sys.argv[1]
    if len(sys.argv) >= 3:
        kml_path = sys.argv[2]
    else:
        kml_path = os.path.splitext(csv_path)[0] + ".kml"

    points = parse_csv(csv_path)
    tree = build_kml(points)
    xml_str = prettify(tree)

    with open(kml_path, "w", encoding="utf-8") as f:
        f.write(xml_str)

    print(f"✔ 已转换 {len(points)} 个航迹点 → {kml_path}")


if __name__ == "__main__":
    main()
