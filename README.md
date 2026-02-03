# Order Exporter (京东/淘宝订单导出工具)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

这是一个基于 [Playwright](https://playwright.dev/) 开发的工具，旨在帮助用户轻松抓取并导出京东（JD.com）和淘宝（Taobao.com）的订单历史数据。

## 📸 项目预览

| 场景 | 预览截图 |
| :--- | :--- |
| **京东订单执行过程**<br>展示脚本在终端运行及扫描状态 | ![京东执行](assets/screenshots/jd.png) |
| **京东订单导出结果**<br>展示自动保存的 HTML 与格式化 JSON | ![京东结果](assets/screenshots/jd_orders.png) |
| **淘宝订单拦截结果**<br>展示捕获的 API 原始数据与汇总 JSON | ![淘宝结果](assets/screenshots/taobao_orders.png) |



## 🌟 功能特性

- **京东 (JD.py)**:
  - 支持按年份抓取历史订单数据。
  - 支持特殊时间段：近三个月、今年内、2014年以前。
  - 自动保存原始 HTML 页面以备查验。
  - 数据导出为结构化的 JSON 格式。
- **淘宝 (Taobao.py)**:
  - 采用网络拦截技术，直接捕获淘宝 API 的原始 JSON 响应，确保数据完整性。
  - 支持指定起始和结束页码进行抓取。
  - 导出各页原始 API 响应数据及汇总信息。
- **通用特性**:
  - **持久化记录**: 使用 `user_data` 目录保存登录状态，避免频繁扫码。
  - **反爬策略**: 内置随机延时、多样的 User-Agent 以及模拟人工操作，降低风控风险。
  - **交互式验证**: 检测到验证码时会自动暂停，方便手动处理。

## 🛠️ 环境准备

确保您的系统中已安装 Python 3.8 或更高版本。

1. **克隆项目**:
   ```bash
   git clone https://github.com/your-username/order-exporter.git
   cd order-exporter
   ```

2. **安装依赖**:
   ```bash
   pip install playwright
   ```

3. **安装浏览器内核**:
   ```bash
   playwright install chromium
   ```

## 🚀 快速开始

### 京东订单抓取

首次运行需按照提示在弹出的浏览器窗口中扫码登录。

```bash
# 查看所有可抓取的年份/时间段
python jd.py

# 抓取 2024 年全年的订单
python jd.py --year 2024

# 抓取近三个月的订单
python jd.py --year recent
```

*数据将保存至 `./jd_orders/` 目录。*

### 淘宝订单抓取

首次运行需进入页面后手动扫码登录。

```bash
# 抓取所有页码的订单数据
python taobao.py

# 抓取第 1 页到第 10 页的订单数据
python taobao.py --start 1 --end 10
```

*数据将保存至 `./taobao_orders/` 目录。*

## 📂 项目结构

```text
.
├── jd.py              # 京东抓取主脚本
├── taobao.py           # 淘宝抓取主脚本
├── docs/               # 详细文档
│   ├── jd.md           # 京东抓取进阶说明
│   └── taobao.md       # 淘宝抓取进阶说明
├── jd_orders/          # [自动生成] 京东订单输出目录
├── taobao_orders/      # [自动生成] 淘宝订单输出目录
└── user_data/          # [自动生成] 浏览器 session 数据（含 Cookie）
```

## ⚠️ 注意事项

1. **隐私安全**: 脚本运行过程中产生的 `user_data` 目录包含您的登录凭证（Cookies），请勿将其泄露给他人。项目默认已将其加入 `.gitignore`。
2. **风控建议**: 请勿短时间内频繁、大量抓取数据。建议分时段、按年份逐步操作。
3. **免责声明**: 本工具仅供个人学习和交流使用。请遵守相关平台的《用户协议》及国家法律法规，严禁用于商业用途。

## 📄 开源协议

该项目采用 [MIT License](LICENSE) 协议。
