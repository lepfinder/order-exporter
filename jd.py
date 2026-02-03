import json
import time
import random
import os
import argparse
from playwright.sync_api import sync_playwright

# 用户数据目录，用于保存 Cookie，实现免登录
USER_DATA_DIR = "./user_data"
# 订单数据保存目录
OUTPUT_DIR = "./jd_orders"
# 原始 HTML 保存目录
RAW_HTML_DIR = "./jd_orders/raw_html"

def run(year_filter=None):
    """
    主函数
    :param year_filter: 指定要抓取的年份，如 "2025" 或 "2024"，None 则列出可选年份
    """
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(RAW_HTML_DIR, exist_ok=True)
    
    with sync_playwright() as p:
        # 创建上下文，指定 user_data_dir 以保存会话状态
        context = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            viewport={"width": 1920, "height": 1080},
            headless=False,  # 必须有头模式，否则触发风控
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        page = context.pages[0]
        
        # 抓取京东订单
        scrape_jd_by_year(page, year_filter)
        
        context.close()

def scrape_jd_by_year(page, year_filter):
    """按指定年份抓取京东订单"""
    print("正在打开京东订单页...")
    page.goto("https://order.jd.com/center/list.action")
    
    # 等待页面加载完成
    page.wait_for_load_state("networkidle")
    random_delay(2, 4)  # 反爬：随机延时
    
    # 检查登录状态
    try:
        page.wait_for_selector("table.order-tb, .order-tb", timeout=5000)
        print("检测到已登录状态")
    except:
        print("未检测到登录状态，请在浏览器窗口中扫码登录...")
        page.wait_for_selector("table.order-tb, .order-tb", timeout=300000)
    
    print("登录成功\n")
    
    # 获取所有年份选项
    years = get_year_options(page)
    year_texts = [y['text'] for y in years]
    print(f"可选时间段: {year_texts}\n")
    
    # 如果没有指定年份，列出可选项并退出
    if not year_filter:
        print("请使用 --year 参数指定要抓取的年份，例如：")
        print("  python jd.py --year 2025")
        print("  python jd.py --year 2024")
        print("  python jd.py --year recent  # 近三个月")
        print("  python jd.py --year this_year  # 今年内")
        return
    
    # 找到匹配的年份
    target_year = None
    for y in years:
        text = y['text']
        if year_filter == "recent" and "近三个月" in text:
            target_year = text
            break
        elif year_filter == "this_year" and "今年内" in text:
            target_year = text
            break
        elif year_filter == "before_2014" and "2014年以前" in text:
            target_year = text
            break
        elif f"{year_filter}年订单" == text:
            target_year = text
            break
    
    if not target_year:
        print(f"未找到年份: {year_filter}")
        print(f"可选: {year_texts}")
        return
    
    print(f"{'='*50}")
    print(f"开始抓取: {target_year}")
    print(f"{'='*50}\n")
    
    # 选择年份
    if not select_year(page, target_year):
        print(f"无法选择年份: {target_year}")
        return
    
    # 抓取该年份的所有订单
    year_orders = scrape_year_orders(page, target_year)
    
    # 保存订单数据
    year_filename = target_year.replace("年", "").replace("订单", "").replace("以前", "_before").replace("近三个月", "recent_3m").replace("今年内", "this_year")
    output_file = f"{OUTPUT_DIR}/jd_orders_{year_filename}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(year_orders, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*50}")
    print(f"抓取完成！{target_year} 共 {len(year_orders)} 条订单")
    print(f"数据已保存到: {output_file}")
    print(f"{'='*50}")

def random_delay(min_sec, max_sec):
    """随机延时，模拟人工操作，防止被检测为爬虫"""
    delay = random.uniform(min_sec, max_sec)
    print(f"  [反爬] 等待 {delay:.1f} 秒...")
    time.sleep(delay)

def save_raw_html(page, year_tag, page_num):
    """保存当前页面的原始 HTML"""
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{RAW_HTML_DIR}/{year_tag}_page{page_num:03d}_{timestamp}.html"
    html_content = page.content()
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"  [原始HTML] 已保存: {filename}")
    return filename

def get_year_options(page):
    """获取时间筛选下拉菜单中的所有年份选项"""
    # 先点击时间筛选触发器展开下拉菜单
    time_trigger = page.query_selector(".time-txt")
    if time_trigger:
        time_trigger.click()
        time.sleep(0.5)
    
    # 获取所有选项（在 .time-list 下的 li a）
    options = page.query_selector_all(".time-list li a")
    years = []
    for opt in options:
        text = opt.inner_text().strip()
        val = opt.get_attribute("_val") or ""
        if text:
            years.append({"text": text, "val": val})
    
    # 关闭下拉菜单（点击其他地方）
    page.keyboard.press("Escape")
    time.sleep(0.3)
    
    return years

def select_year(page, year_text):
    """选择指定的年份"""
    try:
        # 点击时间筛选触发器展开下拉菜单
        time_trigger = page.query_selector(".time-txt")
        if time_trigger:
            time_trigger.click()
            time.sleep(0.8)
        
        # 找到并点击对应的年份选项
        options = page.query_selector_all(".time-list li a")
        for opt in options:
            if opt.inner_text().strip() == year_text:
                # 滚动使元素可见（解决旧年份不可见的问题）
                opt.scroll_into_view_if_needed()
                time.sleep(0.3)
                # 使用 force=True 强制点击
                opt.click(force=True)
                # 反爬：选择年份后随机延时
                random_delay(4, 6)
                page.wait_for_load_state("networkidle")
                random_delay(2, 4)
                return True
        
        return False
    except Exception as e:
        print(f"选择年份出错: {e}")
        return False

def scrape_year_orders(page, year):
    """抓取指定年份的所有订单"""
    all_orders = []
    page_num = 1
    max_pages = 100  # 防止死循环
    
    # 生成年份标签用于文件命名
    year_tag = year.replace("年", "").replace("订单", "").replace("以前", "_before").replace("近三个月", "recent_3m").replace("今年内", "this_year")
    
    while page_num <= max_pages:
        print(f"正在抓取第 {page_num} 页...")
        
        # 确保页面加载完成
        page.wait_for_load_state("networkidle")
        random_delay(5, 8)  # 反爬：每页抓取前随机延时
        
        # 保存原始 HTML
        save_raw_html(page, year_tag, page_num)
        
        # 检查是否有订单
        orders = page.query_selector_all("tbody[id^='tb-']")
        if not orders:
            print(f"  第 {page_num} 页没有订单")
            break
        
        order_count = 0
        for order in orders:
            try:
                order_id_attr = order.get_attribute("id")
                # 跳过 parent 类型的 tbody
                if order_id_attr.startswith("parent-"):
                    continue
                
                order_id = order_id_attr.replace("tb-", "")
                
                # 获取金额
                price_ele = order.query_selector(".amount span")
                price = price_ele.inner_text().strip() if price_ele else "0.00"
                
                # 获取商品列表（详细信息）
                items = []
                product_rows = order.query_selector_all("tr.product-item, tr.tr-bd")
                for row in product_rows:
                    item_data = {}
                    
                    # 商品名称
                    name_ele = row.query_selector(".p-name a")
                    if name_ele:
                        item_data["name"] = name_ele.inner_text().strip()
                        item_data["url"] = name_ele.get_attribute("href") or ""
                    
                    # 商品图片
                    img_ele = row.query_selector(".p-img img")
                    if img_ele:
                        img_src = img_ele.get_attribute("src") or img_ele.get_attribute("data-lazy-img") or ""
                        # 处理图片 URL：移除尺寸后缀，获取原图
                        if img_src:
                            # 将 //xxx 转换为 https://xxx
                            if img_src.startswith("//"):
                                img_src = "https:" + img_src
                            # 移除 _s100x100 等后缀以获取更大图片
                            img_src = img_src.replace("_s100x100", "").replace("s100x100", "")
                        item_data["image"] = img_src
                    
                    # 商品价格（单价）
                    item_price_ele = row.query_selector(".p-price")
                    if item_price_ele:
                        item_data["unit_price"] = item_price_ele.inner_text().strip()
                    
                    # 商品数量
                    qty_ele = row.query_selector(".p-num")
                    if qty_ele:
                        item_data["quantity"] = qty_ele.inner_text().strip().replace("x", "").strip()
                    
                    # SKU 规格信息
                    sku_ele = row.query_selector(".p-name .p-props")
                    if sku_ele:
                        item_data["sku"] = sku_ele.inner_text().strip()
                    
                    # 只有包含名称的才添加
                    if item_data.get("name"):
                        items.append(item_data)
                
                # 如果上面没抓到，回退到简单模式
                if not items:
                    product_links = order.query_selector_all(".p-name a")
                    for link in product_links:
                        items.append({"name": link.inner_text().strip()})
                
                # 获取时间
                date_ele = order.query_selector(".dealtime")
                date = date_ele.inner_text().strip() if date_ele else ""
                
                # 获取订单状态
                status_ele = order.query_selector(".order-status")
                status = status_ele.inner_text().strip() if status_ele else ""
                
                # 获取店铺名称
                shop_ele = order.query_selector(".shop-txt a, .seller-name a")
                shop_name = shop_ele.inner_text().strip() if shop_ele else ""
                
                order_data = {
                    "order_id": order_id,
                    "price": price,
                    "items": items,
                    "date": date,
                    "status": status,
                    "shop_name": shop_name,
                    "year": year
                }
                all_orders.append(order_data)
                order_count += 1
            except Exception as e:
                print(f"  解析订单出错: {e}")
        
        print(f"  第 {page_num} 页抓取到 {order_count} 条订单")
        
        # 翻页逻辑
        next_btn = page.query_selector("a.next")
        if next_btn:
            class_attr = next_btn.get_attribute("class") or ""
            if "disabled" in class_attr:
                print(f"  到达最后一页")
                break
            
            # 反爬：翻页前随机延时
            random_delay(3, 5)
            next_btn.click()
            page_num += 1
            random_delay(3, 5)  # 反爬：点击后等待
        else:
            print(f"  没有下一页按钮")
            break
    
    return all_orders

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="京东订单抓取工具")
    parser.add_argument("--year", type=str, help="指定要抓取的年份，如 2025、2024、recent（近三个月）、this_year（今年内）")
    args = parser.parse_args()
    
    run(year_filter=args.year)