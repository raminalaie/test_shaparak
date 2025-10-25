#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
تست سرویس استعلام کد مالیاتی شاپرک
Test Shaparak Tax Inquiry API
"""

import requests
import json
import base64
import time

# ═══════════════════════════════════════════════════════════
# تنظیمات - اینجا را ویرایش کنید
# ═══════════════════════════════════════════════════════════

# اطلاعات احراز هویت شاپرک
SHAPARAK_USERNAME = "your_username_here"  # یوزر خود را اینجا بگذارید
SHAPARAK_PASSWORD = "rads_pf"  # پسورد خود را اینجا بگذارید

# اطلاعات تست
NATIONAL_ID = "2610227078"    # کد ملی 10 رقمی
POSTAL_CODE = "4391997351"    # کد پستی 10 رقمی

# تنظیمات پروکسی
USE_PROXY = True
PROXY_URL = "socks5://46.245.84.37:500"

# ═══════════════════════════════════════════════════════════
# کد اصلی - نیازی به تغییر نیست
# ═══════════════════════════════════════════════════════════

# URL و endpoint
BASE_URL = "http://mms.shaparak.ir"
ENDPOINT = "/merchant/webService/tax/api/inquiry"

def tax_inquiry(national_id, postal_code):
    """
    استعلام کد مالیاتی از شاپرک
    
    Args:
        national_id: کد ملی 10 رقمی
        postal_code: کد پستی 10 رقمی
    
    Returns:
        dict: پاسخ سرویس شاپرک
    """
    
    # ساخت شماره پیگیری (timestamp)
    tracking_number = int(time.time())
    
    # آماده‌سازی داده برای ارسال
    payload = {
        "trackingNumber": tracking_number,
        "nationalId": national_id,
        "postalCode": postal_code
    }
    
    # ساخت Authorization Header (Basic Auth)
    credentials = f"{SHAPARAK_USERNAME}:{SHAPARAK_PASSWORD}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    # Headers
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Basic {encoded_credentials}"
    }
    
    # تنظیم پروکسی
    proxies = None
    if USE_PROXY:
        proxies = {
            "http": PROXY_URL,
            "https": PROXY_URL
        }
    
    # URL کامل
    url = f"{BASE_URL}{ENDPOINT}"
    
    print("=" * 60)
    print("📡 ارسال درخواست به شاپرک...")
    print("=" * 60)
    print(f"🔗 URL: {url}")
    print(f"📋 Tracking Number: {tracking_number}")
    print(f"🆔 کد ملی: {national_id}")
    print(f"📮 کد پستی: {postal_code}")
    if USE_PROXY:
        print(f"🔐 پروکسی: {PROXY_URL}")
    print("=" * 60)
    print()
    
    try:
        # ارسال درخواست
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            proxies=proxies,
            verify=False,  # SSL verification disabled (like PHP code)
            timeout=40
        )
        
        # بررسی وضعیت HTTP
        print(f"✅ HTTP Status: {response.status_code}")
        print()
        
        # نمایش پاسخ
        if response.status_code == 200:
            try:
                result = response.json()
                print("📥 پاسخ JSON:")
                print(json.dumps(result, indent=2, ensure_ascii=False))
                print()
                
                # تفسیر پاسخ
                interpret_response(result)
                
                return {
                    "success": True,
                    "data": result
                }
                
            except json.JSONDecodeError:
                print("❌ خطا در parse کردن JSON!")
                print("📄 پاسخ خام:")
                print(response.text)
                return {
                    "success": False,
                    "error": "Invalid JSON response"
                }
        else:
            print(f"❌ خطای HTTP: {response.status_code}")
            print("📄 پاسخ:")
            print(response.text)
            return {
                "success": False,
                "error": f"HTTP {response.status_code}"
            }
            
    except requests.exceptions.ProxyError as e:
        print(f"❌ خطای پروکسی: {e}")
        return {"success": False, "error": str(e)}
        
    except requests.exceptions.Timeout:
        print("❌ Timeout! سرور پاسخ نداد.")
        return {"success": False, "error": "Timeout"}
        
    except requests.exceptions.RequestException as e:
        print(f"❌ خطای اتصال: {e}")
        return {"success": False, "error": str(e)}


def interpret_response(result):
    """تفسیر و نمایش نتیجه به فارسی"""
    print("=" * 60)
    print("📊 تفسیر نتیجه:")
    print("=" * 60)
    
    if "errorStatus" in result:
        error_status = result.get("errorStatus")
        
        if error_status == 0:
            # موفق
            print("✅ وضعیت: موفقیت‌آمیز")
            
            status_id = result.get("statusId")
            follow_code = result.get("followCode", "")
            
            print(f"📌 statusId: {status_id}")
            
            if status_id == 0:
                print("⚠️  کاربر تا کنون ثبت نام مالیاتی نداشته است")
            elif status_id == 1:
                print("✅ کاربر دارای ثبت نام فعال می‌باشد")
                print(f"🎯 کد رهگیری مالیاتی: {follow_code}")
            elif status_id == -1:
                print("⛔ کاربر دارای ثبت نام غیرفعال می‌باشد")
            else:
                print(f"❓ وضعیت نامشخص: {status_id}")
        else:
            # خطا
            print(f"❌ وضعیت خطا: {error_status}")
            error_code = result.get("errorMessage", "")
            print(f"🔴 کد خطا: {error_code}")
            print(f"📝 توضیح: {get_error_description(error_code)}")
    else:
        print("⚠️  فرمت پاسخ ناشناخته است")
    
    print("=" * 60)


def get_error_description(error_code):
    """برگرداندن توضیحات کد خطا"""
    errors = {
        1: "کدپستی قابل قبول نمی باشد",
        2: "نام واحد کسبی یا شرکت باید تکمیل گردد",
        3: "نوع مودی قابل قبول نمی باشد",
        4: "امکان ثبت نام یک شخص انفرادی در یک مکان بیش از یکبار وجود ندارد",
        5: "امکان تشخیص اطلاعات ثبت نام از روی شماره پستی فراهم نمی باشد",
        6: "شماره ملی با تاریخ تولد مطابقت ندارد",
        7: "در صورت عدم استعلام شماره ملی و تاریخ تولد از ثبت احوال خطای ثبت احوال نمایش داده خواهد شد"
    }
    return errors.get(error_code, "خطای نامشخص")


if __name__ == "__main__":
    # غیرفعال کردن هشدار SSL
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    print()
    print("╔═════════════════════════════════════════════════════════╗")
    print("║     🔍 تست سرویس استعلام کد مالیاتی شاپرک            ║")
    print("╚═════════════════════════════════════════════════════════╝")
    print()
    
    # اجرای استعلام
    result = tax_inquiry(NATIONAL_ID, POSTAL_CODE)
    
    print()
    print("🏁 پایان تست")
    print()


