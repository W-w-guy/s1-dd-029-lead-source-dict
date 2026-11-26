解压说明（重要，请先读我）

本包内文件名含中文。Linux / macOS 命令行请【不要】直接用 unzip：
  Info-ZIP unzip 6.00 会把 UTF-8 文件名按 CP437 解码，中文全部变乱码，
  随后运行 verify_3000.py 会报 FileNotFoundError。（此问题已实测复现）

任选一种方式：
  A) 已经用 unzip 解开了：在本目录执行
         python3 unpack.py
     它会把包内文件以正确文件名解到 ./out
  B) 还没解开：在本目录执行
         python3 -m zipfile -e 3000_deliver.zip ./out
  C) Windows 资源管理器 / 7-Zip / macOS 双击：文件名正常，无需处理

自检：
  cd out
  python3 verify_3000.py
  期望：通过 33 项 / 失败 0 项，退出码 0

依赖：Python 3.9+ 与 openpyxl（pip install openpyxl）
全部数据为虚构示例，不含任何真实个人信息或企业信息。
