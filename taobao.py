"""
淘宝订单抓取脚本
使用网络拦截方式抓取订单数据，避免解析复杂的 DOM 结构

用法:
    python taobao.py                  # 抓取所有页
    python taobao.py --start 1 --end 10   # 抓取第1-10页
    python taobao.py --start 5            # 从第5页开始抓取
    python taobao.py --end 20             # 抓取到第20页为止
"""
import json
import time
import random
import os
import argparse
from datetime import datetime
from playwright.sync_api import sync_playwright

# ===================== 配置 =====================
USER_DATA_DIR = "./user_data"  # 用户数据目录，保存登录状态
OUTPUT_DIR = "./taobao_orders"  # 订单数据保存目录
TARGET_URL = "https://buyertrade.taobao.com/trade/itemlist/list_bought_items.htm"

# 用于存储拦截到的订单数据
captured_data = []
current_page = 1


def random_delay(min_sec, max_sec):
    """随机延时，模拟人工操作"""
    delay = random.uniform(min_sec, max_sec)
    print(f"  [反爬] 等待 {delay:.1f} 秒...")
    time.sleep(delay)


def handle_response(response):
    """
    响应拦截处理器
    拦截包含订单数据的 API 响应
    """
    global captured_data, current_page
    
    url = response.url
    
    # 拦截淘宝订单相关的 API 响应
    # 目标接口通常包含 mtop.taobao.order 或 queryboughtlist
    if ("mtop.taobao.order" in url or "queryboughtlist" in url) and response.status == 200:
        try:
            content_type = response.headers.get("content-type", "")
            if "json" in content_type or "javascript" in content_type:
                text = response.text()
                
                # 淘宝的响应可能是 JSONP 格式，需要提取 JSON 部分
                # 格式通常是: mtopjsonp1({"api":"...","data":...})
                if text.startswith("mtopjsonp"):
                    # 提取括号内的 JSON
                    start = text.find("(")
                    end = text.rfind(")")
                    if start != -1 and end != -1:
                        text = text[start + 1:end]
                
                data = json.loads(text)
                
                # 检查是否包含订单数据
                if "data" in data and data.get("data"):
                    print(f"  ✓ 拦截到订单数据！")
                    
                    # 保存原始数据到文件
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"{OUTPUT_DIR}/page_{current_page:03d}_{timestamp}.json"
                    with open(filename, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    print(f"  ✓ 已保存到: {filename}")
                    
                    captured_data.append({
                        "page": current_page,
                        "file": filename,
                        "api": data.get("api", "unknown")
                    })
                    
        except Exception as e:
            # 忽略解析错误（可能是非 JSON 响应）
            pass


def check_for_captcha(page):
    """
    检测是否出现滑块验证
    如果检测到验证码，暂停等待人工处理
    """
    current_url = page.url
    
    # 检测常见的验证页面特征
    captcha_indicators = [
        "login.taobao.com",
        "sec.taobao.com",
        "captcha",
        "验证"
    ]
    
    for indicator in captcha_indicators:
        if indicator in current_url:
            print("\n" + "=" * 50)
            print("⚠️  检测到验证页面！")
            print("请在浏览器中手动完成验证...")
            print("=" * 50)
            input("完成验证后按回车继续...")
            return True
    
    # 检查页面内容是否包含验证提示
    try:
        captcha_element = page.query_selector(".nc-container, .J_MIDDLEWARE_FRAME_WIDGET")
        if captcha_element:
            print("\n" + "=" * 50)
            print("⚠️  检测到滑块验证！")
            print("请在浏览器中手动完成验证...")
            print("=" * 50)
            input("完成验证后按回车继续...")
            return True
    except:
        pass
    
    return False


def scrape_taobao(start_page=1, end_page=None):
    """
    主抓取函数
    :param start_page: 起始页码，默认从第1页开始
    :param end_page: 结束页码，默认抓取到最后一页
    """
    global current_page, captured_data
    
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 设置起始页
    current_page = start_page
    max_pages = end_page if end_page else 9999  # 如果未指定结束页，设置一个很大的值
    
    print("=" * 60)
    print("淘宝订单抓取工具")
    print("=" * 60)
    print(f"数据保存目录: {OUTPUT_DIR}")
    if start_page > 1 or end_page:
        print(f"抓取范围: 第 {start_page} 页 ~ 第 {end_page if end_page else '最后'} 页")
    print()
    
    with sync_playwright() as p:
        # 使用持久化上下文，加载本地用户数据（包含登录状态）
        context = p.chromium.launch_persistent_context(
            user_data_dir=USER_DATA_DIR,
            viewport={"width": 1920, "height": 1080},
            headless=False,  # 必须有头模式
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        page = context.pages[0]
        
        # 注册响应拦截器
        page.on("response", handle_response)
        
        print("正在打开淘宝订单页...")
        page.goto(TARGET_URL)
        
        # 等待页面加载
        try:
            page.wait_for_load_state("domcontentloaded", timeout=10000)
        except:
            pass
        random_delay(3, 5)
        
        # 检查登录状态
        if "login.taobao.com" in page.url:
            print("\n" + "=" * 50)
            print("⚠️  未检测到登录状态！")
            print("请在浏览器中扫码登录...")
            print("=" * 50)
            
            # 等待登录完成（通过检测 URL 变化）
            page.wait_for_url("**/trade/itemlist/**", timeout=300000)
            print("✓ 登录成功！")
            random_delay(2, 3)
        
        # 检查是否有验证码
        check_for_captcha(page)
        
        # 如果起始页不是第1页，需要先跳转到指定页
        if start_page > 1:
            print(f"\n正在跳转到第 {start_page} 页...")
            
            # 使用页码输入框跳转
            try:
                # 找到页码输入框并跳转
                jumper_input = page.query_selector(".ant-pagination-options-quick-jumper input")
                if jumper_input:
                    jumper_input.fill(str(start_page))
                    jumper_input.press("Enter")
                    try:
                        page.wait_for_load_state("domcontentloaded", timeout=10000)
                    except:
                        pass
                    random_delay(3, 5)
                    print(f"✓ 已跳转到第 {start_page} 页")
                else:
                    # 备选方案：点击页码直接跳转（如果页码可见）
                    page_item = page.query_selector(f"li.ant-pagination-item-{start_page}")
                    if page_item:
                        page_item.click()
                        try:
                            page.wait_for_load_state("domcontentloaded", timeout=10000)
                        except:
                            pass
                        random_delay(3, 5)
                        print(f"✓ 已跳转到第 {start_page} 页")
                    else:
                        print(f"⚠️  无法直接跳转到第 {start_page} 页，将逐页翻到目标页...")
                        # 逐页翻到目标页
                        while current_page < start_page:
                            next_btn = page.query_selector("li.ant-pagination-next:not(.ant-pagination-disabled) button")
                            if next_btn:
                                next_btn.click()
                                current_page += 1
                                try:
                                    page.wait_for_load_state("domcontentloaded", timeout=5000)
                                except:
                                    pass
                                random_delay(1, 2)
                                print(f"  翻到第 {current_page} 页...")
                            else:
                                print(f"⚠️  无法继续翻页，当前在第 {current_page} 页")
                                break
            except Exception as e:
                print(f"⚠️  跳转失败: {e}")
        
        print("\n开始抓取订单数据...")
        print("（通过网络拦截自动捕获 API 响应）\n")
        
        while current_page <= max_pages:
            print(f"正在处理第 {current_page} 页...")
            
            # 等待页面数据加载（使用较短超时，避免阻塞）
            try:
                page.wait_for_load_state("domcontentloaded", timeout=10000)
            except:
                pass  # 忽略超时，继续执行
            random_delay(2, 4)
            
            # 检查验证码
            if check_for_captcha(page):
                # 验证通过后重新加载当前页
                page.reload()
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=10000)
                except:
                    pass
                random_delay(2, 3)
                continue
            
            # 检查是否已达到结束页
            if end_page and current_page >= end_page:
                print(f"\n✓ 已到达指定的结束页（第 {end_page} 页）")
                break
            
            # 查找下一页按钮
            # 使用多种选择器策略确保鲁棒性
            next_button = None
            next_selectors = [
                "li.ant-pagination-next:not(.ant-pagination-disabled) button",
                ".ant-pagination-next:not(.ant-pagination-disabled)",
                "button.ant-pagination-item-link[aria-label='right']",
                "li[title='Next Page']:not(.ant-pagination-disabled)"
            ]
            
            for selector in next_selectors:
                try:
                    btn = page.query_selector(selector)
                    if btn:
                        # 检查按钮是否禁用
                        parent_li = page.query_selector(f"li.ant-pagination-next")
                        if parent_li:
                            is_disabled = "ant-pagination-disabled" in (parent_li.get_attribute("class") or "")
                            if not is_disabled:
                                next_button = btn
                                break
                except:
                    continue
            
            if not next_button:
                print(f"\n✓ 已到达最后一页（第 {current_page} 页）")
                break
            
            # 点击下一页
            print(f"  点击下一页...")
            current_page += 1
            
            # 随机延时后点击（模拟人工）
            random_delay(3, 6)
            
            try:
                next_button.click()
                # 等待新数据加载
                random_delay(2, 4)
            except Exception as e:
                print(f"  点击下一页失败: {e}")
                break
        
        # 等待最后一页的API响应被拦截（异步响应可能有延迟）
        print("\n等待数据拦截完成...")
        random_delay(3, 5)
        
        # 抓取完成
        print("\n" + "=" * 60)
        print("抓取完成！")
        print("=" * 60)
        print(f"共抓取 {len(captured_data)} 页数据")
        print(f"数据已保存到: {OUTPUT_DIR}/")
        
        # 保存汇总信息
        summary = {
            "total_pages": len(captured_data),
            "start_page": start_page,
            "end_page": end_page,
            "capture_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "files": captured_data
        }
        with open(f"{OUTPUT_DIR}/summary.json", "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print(f"汇总信息已保存到: {OUTPUT_DIR}/summary.json")
        
        context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="淘宝订单抓取工具")
    parser.add_argument("--start", type=int, default=1, help="起始页码，默认为 1")
    parser.add_argument("--end", type=int, default=None, help="结束页码，默认抓取到最后一页")
    args = parser.parse_args()
    
    scrape_taobao(start_page=args.start, end_page=args.end)

