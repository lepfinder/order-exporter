# 淘宝订单抓取工具 (taobao.py)

基于 Playwright 的淘宝订单数据抓取脚本，使用网络拦截方式捕获原始 API 响应。

## 运行环境

- Python 3.8+
- Playwright

```bash
pip install playwright
playwright install chromium
```

## 使用方法

```bash
# 抓取所有页
python taobao.py

# 抓取第1-10页
python taobao.py --start 1 --end 10

# 从第5页开始抓取到最后
python taobao.py --start 5

# 只抓取前20页
python taobao.py --end 20
```

## 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--start` | int | 1 | 起始页码 |
| `--end` | int | 无 | 结束页码，不指定则抓取到最后一页 |

## 工作原理

### 网络拦截模式

脚本不解析 DOM，而是通过 `page.on("response")` 拦截淘宝的订单数据 API：

- 目标接口：`mtop.taobao.order.queryboughtlistv2`
- 自动解析 JSONP 格式响应
- 保留完整的原始数据结构

## 输出文件

数据保存到 `./taobao_orders/` 目录：

```
taobao_orders/
├── page_001_20260116_173000.json  # 第1页原始数据
├── page_002_20260116_173015.json  # 第2页原始数据
├── ...
└── summary.json                    # 抓取汇总信息
```

### 数据格式

```json
{
  "api": "mtop.taobao.order.queryboughtlistv2",
  "data": {
    "data": {
      "shopInfo_{orderId}": {
        "fields": {
          "orderId": "订单号",
          "createTime": "2025-09-25 20:11:26",
          "shopName": "店铺名称",
          "tradeTitle": "交易成功"
        }
      },
      "orderItemInfo_{orderId}_{itemId}": {
        "fields": {
          "item": {
            "title": "商品名称",
            "quantity": "1",
            "priceInfo": { "actualTotalFee": "￥44.90" }
          }
        }
      }
    }
  }
}
```

## 反爬机制

- 每页抓取延时 2-4 秒
- 翻页延时 3-6 秒
- 自动检测滑块验证码

## 验证码处理

当检测到验证码时，脚本自动暂停，请在浏览器中手动完成验证后按回车继续。

## 注意事项

1. 首次运行需扫码登录淘宝，登录状态保存在 `./user_data/`
2. 建议在非高峰时段运行
3. 如频繁触发验证码，请增加延时间隔
