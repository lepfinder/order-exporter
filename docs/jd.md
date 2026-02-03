# 京东订单抓取工具 (jd.py)

基于 Playwright 的京东订单数据抓取脚本，支持按年份抓取历史订单。

## 运行环境

- Python 3.8+
- Playwright

```bash
pip install playwright
playwright install chromium
```

## 使用方法

### 查看可用年份
```bash
python jd.py
```

### 抓取指定年份订单
```bash
# 抓取 2024 年订单
python jd.py --year 2024

# 抓取 2023 年订单
python jd.py --year 2023

# 抓取近三个月订单
python jd.py --year recent

# 抓取今年内订单
python jd.py --year this_year

# 抓取 2014 年以前订单
python jd.py --year before_2014
```

## 参数说明

| 参数 | 类型 | 说明 |
|------|------|------|
| `--year` | string | 指定年份，如 `2024`、`2023`，或特殊值 `recent`(近三个月)、`this_year`(今年内)、`before_2014`(2014年以前) |

## 输出文件

数据保存到 `./orders/` 目录：

```
orders/
├── jd_orders_2024.json    # 2024年订单
├── jd_orders_2023.json    # 2023年订单
├── jd_orders_recent_3m.json  # 近三个月订单
└── ...
```

### 数据格式

```json
[
  {
    "order_id": "3380240011369118",
    "price": "¥708.90",
    "items": ["商品名称1", "商品名称2"],
    "date": "2026-01-16 13:13:58",
    "status": "已完成",
    "year": "2024年订单"
  }
]
```

## 反爬机制

- 每页抓取延时 5-8 秒
- 翻页延时 3-5 秒
- 使用持久化登录状态（首次需扫码）

## 注意事项

1. 首次运行需要扫码登录，登录状态会保存到 `./user_data/` 目录
2. 建议每次只抓取一年数据，避免触发风控
3. 如遇验证码，请手动完成验证后重新运行
