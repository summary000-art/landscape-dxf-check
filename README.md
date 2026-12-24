# Landscape DXF Check

Read-only checks for landscape CAD exports. Python 3.9+, standard library only.

景观图纸出图前自查。将 DWG 另存为 UTF-8 文本 DXF（建议 2013 版），在本地运行。支持多个文件，原图保持不变。

~~~sh
python check.py plan.dxf detail.dxf
python -m unittest -v
~~~

每个文件输出一行 JSON。按 line（文本行号）和 handle（对象句柄）定位。退出码 0 表示未触发规则，1 表示有待复核项，2 表示读取或解析异常。

| Rule | 人工复核内容 |
|---|---|
| CHECK_MM | 插入单位未声明为毫米，无单位图纸请量取已知尺寸 |
| NON_ACI_COLOR | 检查真彩色或色书字段是否影响按索引色打印 |
| ZERO_LENGTH | LINE 两端三维坐标相同 |
| REVIEW_TEXT | 空文字、连续问号或解码替换符，请对照原图 |

仅扫描部分显式组码。旧编码可能误报。不展开外参，不解析天正对象或实际字形，不验证打印结果、设计合规性或文件完整性。反馈问题时请仅提交脱敏的最小复现样例。
