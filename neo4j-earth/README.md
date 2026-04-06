# Neo4j 地球可视化

一个结合 Neo4j 图数据库和 D3.js 的国家边界关系可视化项目。

## 功能特点

### 地球展示
- 使用 GeoJSON 和 D3.js 绘制 3D 地球仪
- 显示所有国家边界线
- 交互式拖拽旋转
- 鼠标悬停显示国家信息

### Neo4j 图数据库
- 将国家数据存储为图节点
- 国家边界存储为关系 (BORDERS)
- 实时连接状态显示
- 图数据可视化预览

### 数据同步
- 一键同步 GeoJSON 数据到 Neo4j
- 自动计算国家边界关系
- 清空数据库功能

## 前置要求

### Neo4j 数据库

需要安装并运行 Neo4j 数据库：

1. 下载 Neo4j: https://neo4j.com/download/
2. 启动 Neo4j 服务
3. 默认连接信息：
   - URI: bolt://localhost:7687
   - 用户名: neo4j
   - 密码: password (首次启动时设置)

### Python 依赖（可选，用于批量导入）

```bash
pip install neo4j geojson requests
```

## 使用方法

### 1. 启动 Neo4j

确保 Neo4j 数据库正在运行：

```bash
# 使用 Docker
docker run -d \
    --name neo4j \
    -p 7474:7474 \
    -p 7687:7687 \
    neo4j:latest

# 或直接启动已安装的服务
neo4j start
```

### 2. 打开前端页面

直接在浏览器中打开 `index.html` 文件，或使用本地服务器：

```bash
python -m http.server 8000
```

访问 http://localhost:8000

### 3. 连接 Neo4j

在页面的 Neo4j 配置面板中：
1. 输入服务器地址 (默认: bolt://localhost:7687)
2. 输入用户名 (默认: neo4j)
3. 输入密码
4. 点击"连接 Neo4j"

### 4. 同步数据

连接成功后，点击"同步到Neo4j"按钮将 GeoJSON 国家数据导入到数据库。

## 批量导入工具

除了前端界面，还可以使用 Python 脚本进行批量导入：

```bash
# 基本用法
python import_to_neo4j.py

# 导入前清空数据库
python import_to_neo4j.py --clear

# 限制导入数量（用于测试）
python import_to_neo4j.py --limit 50

# 自定义连接信息
python import_to_neo4j.py \
    --uri bolt://localhost:7687 \
    --user neo4j \
    --password your_password \
    --database neo4j
```

## 数据模型

### 节点: Country
```cypher
(c:Country {
    id: String,      // 国家唯一标识
    name: String    // 国家名称
})
```

### 关系: BORDERS
```cypher
(c1:Country)-[:BORDERS]->(c2:Country)
```

表示两个国家共享边界。

## 技术栈

- D3.js v7 - 地球可视化
- TopoJSON - 地理数据格式
- Neovis.js - Neo4j 可视化（可选）
- Neo4j Driver - Python 数据库驱动

## 项目结构

```
neo4j-earth/
├── index.html           # 主页面，包含地球可视化和Neo4j连接
├── import_to_neo4j.py   # Python批量导入脚本
└── README.md            # 项目文档
```

## 浏览器兼容性

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## 常见问题

### Q: 连接 Neo4j 失败？
A: 确保：
1. Neo4j 数据库正在运行
2. 连接信息正确（URI、用户名、密码）
3. Neo4j 配置允许远程连接（编辑 `neo4j.conf` 中的 `dbms.connector.bolt.listen_address`）

### Q: 同步数据很慢？
A: 由于需要计算所有国家两两之间的边界关系，数据量较大时可能需要几分钟。
可以先使用 `--limit 50` 参数测试。

## 许可

MIT License
