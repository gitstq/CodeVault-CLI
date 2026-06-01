# 🚀 CodeVault-CLI

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT">
  <img src="https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg" alt="Platform">
</p>

<p align="center">
  <b>🗂️ 轻量级智能代码片段管理引擎</b><br>
  <b>Lightweight Intelligent Code Snippet Management Engine</b><br>
  <b>輕量級智能代碼片段管理引擎</b>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> |
  <a href="#繁体中文">繁體中文</a> |
  <a href="#english">English</a>
</p>

---

<a name="简体中文"></a>
## 🇨🇳 简体中文

### 🎉 项目介绍

**CodeVault-CLI** 是一款专为开发者打造的轻量级智能代码片段管理工具。灵感来源于开发者日常工作中频繁遇到的代码复用需求——那些经常使用的函数、配置模板、正则表达式，总是散落在各处，查找困难。

CodeVault 解决了这一痛点，让您能够：
- 📝 **快速保存** 常用代码片段
- 🔍 **智能搜索** 通过关键词、标签、语言快速定位
- 🎨 **语法高亮** 支持 50+ 编程语言
- 📋 **一键复制** 到剪贴板
- 📊 **使用统计** 追踪最常用的代码

**差异化亮点**：
- ✅ 零依赖核心，可选功能按需安装
- ✅ 本地 SQLite 存储，数据安全私密
- ✅ 支持 JSON/Markdown 导入导出
- ✅ 彩色终端界面，操作直观友好

### ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🚀 **极速添加** | 交互式或命令行快速添加代码片段 |
| 🔍 **智能搜索** | 支持全文搜索、语言过滤、标签筛选 |
| 🎨 **语法高亮** | 基于 Pygments 的代码高亮显示 |
| 📋 **剪贴板集成** | 一键复制代码到系统剪贴板 |
| 📊 **使用统计** | 追踪代码片段使用频率 |
| 💾 **数据导出** | 支持 JSON 和 Markdown 格式导出 |
| 🏷️ **标签管理** | 灵活的标签分类系统 |
| 🔒 **本地存储** | SQLite 数据库存储，数据完全本地 |

### 🚀 快速开始

#### 环境要求
- Python 3.8 或更高版本
- pip 包管理器

#### 安装步骤

```bash
# 克隆仓库
git clone https://github.com/yourusername/codevault-cli.git
cd codevault-cli

# 安装基础版本
pip install -e .

# 安装完整版本（推荐）
pip install -e ".[full]"
```

#### 快速使用

```bash
# 添加代码片段
codevault add

# 列出所有片段
codevault list

# 搜索代码
codevault search "function"

# 获取并复制代码
codevault get <snippet-id> --copy

# 查看统计
codevault stats
```

### 📖 详细使用指南

#### 添加代码片段

**交互式添加：**
```bash
codevault add
```

**从文件添加：**
```bash
codevault add -f ./script.py -t "Python工具函数" -g "utils,python"
```

**命令行完整添加：**
```bash
codevault add \
  -t "快速排序算法" \
  -c "def quicksort(arr):..." \
  -l python \
  -g "algorithm,sort" \
  -d "经典的快速排序实现"
```

#### 搜索代码片段

```bash
# 关键词搜索
codevault search "regex"

# 按语言搜索
codevault search -l python

# 按标签搜索
codevault search -t "utils,helper"

# 组合搜索
codevault search "validation" -l python -t "form"
```

#### 导出与导入

```bash
# 导出为 JSON
codevault export backup.json

# 导出为 Markdown
codevault export docs.md -F markdown

# 导入代码片段
codevault import backup.json
```

### 💡 设计思路与迭代规划

**设计理念**：
- **简洁至上**：核心功能零依赖，降低使用门槛
- **开发者优先**：命令行原生体验，无需离开终端
- **数据主权**：本地存储，用户完全掌控自己的代码库

**技术选型原因**：
- **SQLite**：轻量、无需配置、单文件存储
- **Pygments**：业界标准代码高亮库
- **Argparse**：Python 内置，无需额外依赖

**后续迭代计划**：
- [ ] 模糊搜索（Fuzzy Search）
- [ ] 代码片段分享功能
- [ ] VS Code 插件
- [ ] 云同步备份
- [ ] AI 智能标签推荐

### 📦 打包与部署

CodeVault-CLI 是纯 Python 工具，无需打包：

```bash
# 直接运行
python codevault.py

# 安装后使用
codevault --help

# 快捷命令
cv --help
```

### 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: add some feature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---


<a name="繁体中文"></a>
## 🇹
