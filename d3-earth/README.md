# D3.js 地球可视化

一个使用 D3.js 实现的交互式 3D 地球可视化项目。

## 功能特点

- 3D 地球仪：使用 D3.js 的 Orthographic 投影实现真实的 3D 效果
- 国家边界线：显示所有国家的边界线
- 交互功能：
  - 拖拽旋转地球仪
  - 点击国家查看信息
  - 自动旋转/停止旋转控制
  - 显示/隐藏边界线
- 视觉效果：
  - 海洋和陆地渐变背景
  - 发光效果和阴影
  - 平滑的动画过渡

## 使用方法

### 直接打开（推荐）

直接在浏览器中打开 `index.html` 文件：

```bash
# macOS
open index.html

# Linux
xdg-open index.html

# Windows
start index.html
```

### 使用本地服务器

```bash
# Python 3
python -m http.server 8000

# Node.js (npx)
npx serve .
```

然后访问 http://localhost:8000

## 技术栈

- D3.js v7 - 数据可视化库
- TopoJSON - 地理数据格式
- SVG - 矢量图形渲染

## 数据来源

世界国家边界数据来自 [World Atlas](https://github.com/topojson/world-atlas)，
该数据基于 [Natural Earth](https://www.naturalearthdata.com/)。

## 项目结构

```
d3-earth/
├── index.html    # 主页面，包含完整的 D3.js 地球可视化代码
└── README.md      # 项目文档
```

## 浏览器兼容性

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## 许可

MIT License
