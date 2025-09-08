
---

# 🧬 工具知识图谱构建器 (Tool Knowledge Graph Builder)

> 一个轻量级、可配置的 Python 脚本，用于从 YAML/JSON/API/Python 模块中自动提取工具元数据，构建“工具-输入-输出”结构化知识图谱，支持一键生成 `.txt` 或 `.json` 格式输出。

适用于：AI平台工具编排、自动化流程管理、API文档中心、生物/化学/材料计算工具链元数据管理。

---

## 📁 项目结构

```
tool_kg_builder/
│
├── build_graph.py              # 核心构建脚本
├── config/                     # 工具元数据配置文件目录
│   └── tools_config.yaml       # 主配置文件（示例）
├── specs/                      # API 规范文件（可选）
├── output/                     # 生成的知识图谱输出目录
├── requirements.txt            # Python 依赖
└── README.md                   # 本说明文档
```

---

## ⚙️ 快速开始

### 1. 克隆或下载项目

```bash
git clone https://github.com/yourname/tool_kg_builder.git
cd tool_kg_builder
```

或直接下载 ZIP 并解压。

---

### 2. 安装依赖

推荐使用虚拟环境：

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
# 或
venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

> 当前依赖：`PyYAML`

---

### 3. 配置工具元数据

编辑 `config/tools_config.yaml`，按如下格式添加您的工具：

```yaml
tools:
  - name: "PredictDrugTargetInteraction"
    description: "预测药物与靶点蛋白的相互作用"
    inputs: ["SELFIES", "protein sequence"]
    outputs: ["True or False"]
    source: "AI Model"
    needs_safety_check: false

  - name: "GetChi0v"
    description: "计算分子的Chi0v拓扑指数"
    inputs: ["SMILES"]
    outputs: ["Chi-zero-v valence molecular graph index"]
    source: "Python Package(rdkit)"
    needs_safety_check: false
```

支持字段：

- `name`：工具名称（必填）
- `description`：功能描述
- `inputs`：输入数据类型列表
- `outputs`：输出数据类型列表
- `source`：来源（如 Web API, AI Model, Python Package）
- `needs_safety_check`：是否需要安全检查（布尔值）

---

### 4. 配置运行参数（可选）

打开 `build_graph.py`，定位到文件底部的 `CONFIG` 字典，可自定义：

```python
CONFIG = {
    'config_files': ['config/tools_config.yaml'],  # 支持多个配置文件
    'output_file': 'output/tool_kg.txt',           # 输出路径
    'output_format': 'txt'                         # 支持 'txt' 或 'json'
}
```

---

### 5. 在 PyCharm 中运行（推荐）

1. 打开项目。
2. 配置运行项：
   - 名称：`构建工具知识图谱`
   - 脚本路径：`build_graph.py`
   - 工作目录：项目根目录（如 `F:/Auto_KG`）
3. 点击 ▶️ 运行按钮。

---

### 6. 命令行运行

```bash
python build_graph.py
```

成功后将在 `output/` 目录生成图谱文件。

---

## 📜 输出示例（TXT 格式）

```txt
['PredictDrugTargetInteraction', ['has the functionality that', '预测药物与靶点蛋白的相互作用'], ['inputs', 'SELFIES'], ['inputs', 'protein sequence'], ['outputs', 'True or False'], ['is sourced from', 'AI Model'], ['does not need', 'safety check']]
['SELFIES', ['is the input of', 'PredictDrugTargetInteraction']]
['protein sequence', ['is the input of', 'PredictDrugTargetInteraction']]
['True or False', ['is the output of', 'PredictDrugTargetInteraction']]
```

---

## 🛠️ 高级功能

### ✅ 支持多种数据源（可扩展）

- [x] YAML 配置文件（推荐）
- [x] JSON 配置文件
- [x] Swagger/OpenAPI 规范（需实现解析）
- [x] Python 模块 Docstring 解析（需定制）

### ✅ 自动构建数据流链接

脚本会自动生成：

- `X 是工具 Y 的输入` → `['X', ['is the input of', 'Y']]`
- `Z 是工具 Y 的输出` → `['Z', ['is the output of', 'Y']]`

便于后续可视化或工具链编排。

---

## 🧩 扩展与定制

您可以通过修改 `build_graph.py` 中的以下方法进行扩展：

- `load_tool_metadata_from_config_files()`：支持更多配置格式（如 TOML、JSON）
- `load_tool_metadata_from_api_specs()`：解析您的内部 API 文档
- `load_tool_metadata_from_python_modules()`：从代码注释提取元数据
- `_parse_docstring_for_metadata()`：定制您的 docstring 解析规则
- `build_graph()`：添加新的关系类型或图谱结构

---

## ❓ 常见问题

### Q：为什么运行时报错 “File not found”？

A：请确保在 PyCharm 的运行配置中设置了正确的 **工作目录（Working Directory）** 为项目根目录。

### Q：如何支持更多字段（如版本、作者）？

A：在 YAML 配置中添加字段，然后在 `_parse_docstring_for_metadata` 和 `build_graph` 中添加对应逻辑。

### Q：能输出成 Neo4j / RDF 格式吗？

A：当前不支持，但您可以在 `save_graph_to_file` 中扩展支持。欢迎提交 PR！

---

## 📄 许可证

MIT License — 免费用于个人或商业项目。

---

## 🙌 贡献

欢迎提交 Issue 或 Pull Request！一起让这个小工具变得更强大！

---

> 项目作者：您的名字/团队名  
> 最后更新：2025年4月  
> 项目状态：✅ 生产可用 | 🚀 持续维护

---

📋 **提示**：将此内容复制保存为项目根目录下的 `README.md`，即可在 GitHub、GitLab 或本地获得完美的项目说明页面！

如需我帮您生成 Word/PDF 版本、添加 Logo、或适配企业模板，也可以告诉我！