# CSV2KML

将飞常准 (Variflight) 导出的 CSV 航迹数据转换为 KML 文件，可在 Google Earth 中查看 3D 飞行轨迹。

## 功能

- 生成带高度信息的 3D 航迹线
- 每个航迹点包含时间、高度、速度、航向等详细信息
- 自动标注起降点
- 输出格式化的 KML 文件，兼容 Google Earth / Google Maps

## 使用方法

```bash
python3 csv2kml.py <输入.csv> [输出.kml]
```

输出文件名可选，默认与输入文件同名、扩展名改为 `.kml`。

### 示例

```bash
python3 csv2kml.py Variflight_EU1868_20260225.csv
# → Variflight_EU1868_20260225.kml

python3 csv2kml.py Variflight_EU1868_20260225.csv output/flight.kml
```

## CSV 格式要求

脚本接受飞常准导出的标准 CSV 格式，表头如下：

| 字段 | 说明 |
|------|------|
| Time | 时间戳 |
| UTC TIME | UTC 时间 |
| Anum | 飞机注册号 |
| Fnum | 航班号 |
| Height | 高度 (米) |
| Speed | 速度 (km/h) |
| Angle | 航向角 (度) |
| Longitude | 经度 |
| Latitude | 纬度 |

## KML 输出结构

```
Document
├── Flight Path/          # 航迹线 (红色 3D 路径)
├── Track Points/         # 各航迹点 (默认隐藏)
├── Departure: ...        # 起点标记
└── Arrival: ...          # 终点标记
```

## 依赖

仅使用 Python 标准库，无需安装第三方依赖。

- Python 3.6+
