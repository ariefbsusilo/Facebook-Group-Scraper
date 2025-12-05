import time
import random
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
import os
import re
import pytesseract
from PIL import Image
import io
import easyocr
import numpy as np


def scrape_facebook(keyword, jumlah_data, status_callback=None, filename="hasil_facebook.xlsx", debug=False):
    # --- Attach ke Chrome yang sudah terbuka (debugging port) ---
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)

    # --- Pencarian Keyword secara manusiawi ---
    try:
        if status_callback: status_callback('Mencari kolom pencarian...')
        else: print('Mencari kolom pencarian...')
        search_box = driver.find_element(By.XPATH, '//input[@aria-label="Search Facebook"]')
        search_box.clear()
        for char in keyword:
            search_box.send_keys(char)
            time.sleep(random.uniform(0.1, 0.3))  # delay antar karakter
        time.sleep(random.uniform(0.5, 1.2))
        # Klik tombol search (ikon kaca pembesar)
        try:
            if status_callback: status_callback('Klik tombol search...')
            else: print('Klik tombol search...')
            search_btn = driver.find_element(By.XPATH, '//button[@aria-label="Search"]')
            search_btn.click()
        except:
            if status_callback: status_callback('Tombol search tidak ditemukan, tekan ENTER...')
            else: print('Tombol search tidak ditemukan, tekan ENTER...')
            search_box.send_keys(Keys.RETURN)
        time.sleep(random.uniform(4, 7))
    except:
        if status_callback: status_callback('Kolom pencarian tidak ditemukan, lanjut ke proses filter...')
        else: print('Kolom pencarian tidak ditemukan, lanjut ke proses filter...')
        pass

    # --- Pilih tab Posts secara manusiawi ---
    try:
        if status_callback: status_callback('Mencari dan klik tab Posts...')
        else: print('Mencari dan klik tab Posts...')
        posts_tab = driver.find_element(By.XPATH, '//span[text()="Posts" or text()="Postingan"]/ancestor::a')
        posts_tab.click()
        time.sleep(random.uniform(3, 5))
        # Tunggu hingga toggle Recent Posts muncul (maks 10 detik)
        if status_callback: status_callback('Menunggu toggle Recent Posts muncul...')
        else: print('Menunggu toggle Recent Posts muncul...')
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((
                By.XPATH,
                '//span[contains(text(), "Recent posts") or contains(text(), "Postingan terbaru")]/ancestor::div[contains(@role, "switch")]'
            ))
        )
        time.sleep(random.uniform(1, 2))
    except:
        if status_callback: status_callback('Tab Posts tidak ditemukan atau sudah aktif.')
        else: print('Tab Posts tidak ditemukan atau sudah aktif.')
        pass

    # --- Aktifkan Recent Posts secara manusiawi ---
    recent_toggle = None
    try:
        if status_callback: status_callback('Mencari toggle Recent Posts (input aria-label)...')
        else: print('Mencari toggle Recent Posts (input aria-label)...')
        recent_toggle = driver.find_element(By.XPATH, '//input[@aria-label="Recent posts" and @role="switch"]')
        if status_callback: status_callback('Toggle Recent Posts ditemukan (input aria-label).')
        else: print('Toggle Recent Posts ditemukan (input aria-label).')
    except Exception:
        try:
            if status_callback: status_callback('Mencari toggle Recent Posts (cara fleksibel)...')
            else: print('Mencari toggle Recent Posts (cara fleksibel)...')
            recent_toggle = driver.find_element(By.XPATH, '//span[contains(text(), "Recent posts") or contains(text(), "Postingan terbaru")]/ancestor::div[contains(@role, "switch")]')
            if status_callback: status_callback('Toggle Recent Posts ditemukan (cara fleksibel).')
            else: print('Toggle Recent Posts ditemukan (cara fleksibel).')
        except Exception:
            try:
                if status_callback: status_callback('Mencari toggle Recent Posts (cara absolut)...')
                else: print('Mencari toggle Recent Posts (cara absolut)...')
                recent_toggle = driver.find_element(By.XPATH, '//*[@id="mount_0_0_Wf"]/div/div[1]/div/div[3]/div/div/div[1]/div[1]/div[1]/div/div[2]/div[1]/div[2]/div/div/div[2]/div/div[2]/div[2]/div[1]/div/div[2]/div/input')
                if status_callback: status_callback('Toggle Recent Posts ditemukan (cara absolut).')
                else: print('Toggle Recent Posts ditemukan (cara absolut).')
            except Exception:
                try:
                    if status_callback: status_callback('Mencari toggle Recent Posts (dengan CSS selector)...')
                    else: print('Mencari toggle Recent Posts (dengan CSS selector)...')
                    recent_toggle = driver.find_element(By.CSS_SELECTOR, '#mount_0_0_Wf > div > div:nth-child(1) > div > div.x9f619.x1n2onr6.x1ja2u2z > div > div > div.x78zum5.xdt5ytf.x1t2pt76.x1n2onr6.x1ja2u2z.x10cihs4 > div.x9f619.x2lah0s.x1nhvcw1.x1qjc9v5.xozqiw3.x1q0g3np.x78zum5.x1iyjqo2.x1t2pt76.x1n2onr6.x1ja2u2z.x1h6rjhl > div.x9f619.x1n2onr6.x78zum5.xdt5ytf.x193iq5w.xeuugli.x2lah0s.x1t2pt76.x1xzczws.x1cvmir6.x1vjfegm > div > div.xb57i2i.x1q594ok.x5lxg6s.x78zum5.xdt5ytf.x6ikm8r.x1ja2u2z.x1pq812k.x1rohswg.xfk6m8.x1yqm8si.xjx87ck.x1l7klhg.x1iyjqo2.xs83m0k.x2lwn1j.xx8ngbg.xwo3gff.x1oyok0e.x1odjw0f.x1e4zzel.x1n2onr6.xq1qtft > div.x78zum5.xdt5ytf.x1iyjqo2.x1n2onr6 > div.x1xmf6yo > div > div > div:nth-child(2) > div > div:nth-child(2) > div.xjpr12u.x1xegmmw.x1pyds6u.x1k70j0n > div:nth-child(1) > div > div.x1iyjqo2.x1hxoosp.x2vl965.x1yc453h > span > span')
                    if status_callback: status_callback('Toggle Recent Posts ditemukan (dengan CSS selector).')
                    else: print('Toggle Recent Posts ditemukan (dengan CSS selector).')
                except Exception:
                    if status_callback: status_callback('Toggle Recent Posts tidak ditemukan dengan cara apapun.')
                    else: print('Toggle Recent Posts tidak ditemukan dengan cara apapun.')

    if recent_toggle:
        try:
            aria_checked = recent_toggle.get_attribute('aria-checked')
            if aria_checked == 'false' or aria_checked is None:
                if status_callback: status_callback('Klik toggle Recent Posts...')
                else: print('Klik toggle Recent Posts...')
                recent_toggle.click()
                time.sleep(random.uniform(3, 5))  # Tambah delay setelah klik toggle
            else:
                if status_callback: status_callback('Toggle Recent Posts sudah aktif.')
                else: print('Toggle Recent Posts sudah aktif.')
        except:
            try:
                if status_callback: status_callback('Coba klik toggle Recent Posts meski tidak ada aria-checked...')
                else: print('Coba klik toggle Recent Posts meski tidak ada aria-checked...')
                recent_toggle.click()
                time.sleep(random.uniform(3, 5))
            except:
                if status_callback: status_callback('Gagal klik Recent Posts.')
                else: print('Gagal klik Recent Posts.')

    time.sleep(random.uniform(2, 4))

    # --- Scroll dan Ambil Data (Hanya di hasil pencarian, tanpa feed utama) ---
    results = []
    seen_links = set()
    scroll_count = 0
    max_scroll = 50  # scroll lebih banyak
    no_new_post_count = 0
    max_no_new_post = 7
    last_post_count = 0
    while len(results) < jumlah_data and scroll_count < max_scroll and no_new_post_count < max_no_new_post:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(3, 5))  # delay lebih lama agar post termuat
        # posts = driver.find_elements(By.XPATH, '//div[@role="article"]')
        posts = driver.find_elements(By.CSS_SELECTOR, 'div.xdj266r.x14z9mp.xat24cr.x1lziwak.xexx8yu.xyri2b.x18d9i69.x1c1uobl')
        # Filter hanya yang mengandung <blockquote>
        filtered_posts = []
        for post in posts:
            try:
                if post.find_elements(By.TAG_NAME, 'blockquote'):
                    filtered_posts.append(post)
            except Exception:
                continue
        if status_callback:
            status_callback(f"[SCROLL {scroll_count+1}] Jumlah kandidat post: {len(posts)} | Setelah filter: {len(filtered_posts)} | Data terkumpul: {len(results)}")
        else:
            print(f"[SCROLL {scroll_count+1}] Jumlah kandidat post: {len(posts)} | Setelah filter: {len(filtered_posts)} | Data terkumpul: {len(results)}")
        # DEBUG: tampilkan class utama dari 5 elemen post pertama
        if debug and filtered_posts:
            print("[DEBUG] 5 class utama dari elemen post pertama (setelah filter):")
            for i, post in enumerate(filtered_posts[:5]):
                try:
                    class_name = post.get_attribute('class')
                    print(f"  Post {i+1}: {class_name}")
                except Exception as e:
                    print(f"  Post {i+1}: Gagal ambil class ({e})")
        new_data_found = False
        for idx, post in enumerate(filtered_posts):
            grup = ""
            nama_akun = ""
            try:
                group_links = post.find_elements(By.XPATH, ".//a[contains(@href, '/groups/') and @aria-label]")
                if group_links:
                    grup = group_links[0].get_attribute('aria-label').strip()
            except Exception as e:
                pass
            try:
                a_links = post.find_elements(By.XPATH, ".//a[@role='link' and @tabindex='-1']")
                for a in a_links:
                    try:
                        span = a.find_element(By.XPATH, ".//span[contains(@class, 'xjp7ctv')]")
                        div = span.find_element(By.XPATH, ".//div[contains(@class, 'x1rg5ohu') and contains(@class, 'x1n2onr6') and contains(@class, 'x3ajldb') and contains(@class, 'x1ja2u2z')]")
                        svg = div.find_element(By.TAG_NAME, 'svg')
                        aria_label = svg.get_attribute('aria-label')
                        if aria_label:
                            nama_akun = aria_label.strip()
                            break
                    except Exception as e:
                        continue
            except Exception as e:
                pass
            if not grup:
                try:
                    nama_links = post.find_elements(By.XPATH, ".//a[@aria-label and not(contains(@href, '/groups/'))]")
                    if nama_links:
                        nama_akun = nama_links[0].get_attribute('aria-label').strip()
                except Exception as e:
                    pass
            try:
                # caption_elem = post.find_element(By.XPATH, './/div[@data-ad-preview="message"] | .//span[@dir="auto" and not(ancestor::a)]')
                # caption = caption_elem.text
                # if not caption:
                #     caption = caption_elem.get_attribute('innerHTML')
                
                # Coba ambil caption dengan cara yang lebih reliable
                caption = ""
                
                # Cara 1: Cari blockquote (isi post utama)
                try:
                    blockquote_elem = post.find_element(By.TAG_NAME, 'blockquote')
                    caption = blockquote_elem.text.strip()
                except:
                    pass
                
                # Cara 2: Jika blockquote kosong, cari span dengan dir="auto"
                if not caption:
                    try:
                        span_elems = post.find_elements(By.XPATH, './/span[@dir="auto"]')
                        for span in span_elems:
                            # Skip jika span ada di dalam link
                            if not span.find_elements(By.XPATH, './/ancestor::a'):
                                text = span.text.strip()
                                if text and len(text) > 10:  # Minimal 10 karakter
                                    caption = text
                                    break
                    except:
                        pass
                
                # Cara 3: Cari div dengan class yang mengandung text
                if not caption:
                    try:
                        div_elems = post.find_elements(By.XPATH, './/div[contains(@class, "x193iq5w") and contains(@class, "xeuugli")]')
                        for div in div_elems:
                            text = div.text.strip()
                            if text and len(text) > 10 and not text.startswith('//'):  # Skip XPath
                                caption = text
                                break
                    except:
                        pass
                
                # Bersihkan caption dari selector/XPath yang tidak sengaja tertangkap
                if caption and ('//' in caption or 'xpath' in caption.lower() or 'selector' in caption.lower()):
                    caption = ""
                    
            except:
                caption = ""
            link = ''
            try:
                link_elems = post.find_elements(By.XPATH, ".//a[contains(@class, 'x1i10hfl')]")
                if link_elems:
                    link = link_elems[0].get_attribute('href')
            except Exception as e:
                link = ''
            if link and link not in seen_links:
                results.append({
                    "Nama": nama_akun,
                    "Group": grup,
                    "Caption": caption,
                    "Link": link
                })
                seen_links.add(link)
                new_data_found = True
        if len(results) >= jumlah_data:
            break
        if not new_data_found:
            no_new_post_count += 1
            # Tambahan: Coba klik tombol 'Lihat hasil lainnya' jika ada
            try:
                see_more_btn = driver.find_element(By.XPATH, "//span[contains(text(), 'Lihat hasil lainnya') or contains(text(), 'See more results')]/ancestor::div[@role='button']")
                if see_more_btn:
                    if status_callback: status_callback('Klik tombol Lihat hasil lainnya...')
                    else: print('Klik tombol Lihat hasil lainnya...')
                    driver.execute_script("arguments[0].scrollIntoView();", see_more_btn)
                    time.sleep(1)
                    see_more_btn.click()
                    time.sleep(random.uniform(3, 5))
                    no_new_post_count = 0  # reset counter karena ada kemungkinan post baru
            except Exception:
                pass
        else:
            no_new_post_count = 0
        scroll_count += 1

    # Setelah selesai scroll, jika debug aktif, simpan HTML terakhir
    if debug:
        try:
            with open("debug_facebook_last.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            if status_callback:
                status_callback("[DEBUG] HTML hasil scroll terakhir disimpan ke debug_facebook_last.html")
            else:
                print("[DEBUG] HTML hasil scroll terakhir disimpan ke debug_facebook_last.html")
        except Exception as e:
            if status_callback:
                status_callback(f"[DEBUG] Gagal simpan HTML debug: {e}")
            else:
                print(f"[DEBUG] Gagal simpan HTML debug: {e}")

    # Jeda sebelum simpan ke Excel
    time.sleep(random.uniform(2, 5))
    
    # --- Simpan ke Excel ---
    if results:
        # Hapus duplikat berdasarkan link
        unique_results = []
        seen_links = set()
        for result in results:
            if result["Link"] not in seen_links and result["Link"]:
                unique_results.append(result)
                seen_links.add(result["Link"])
        
        # Batasi jumlah data sesuai permintaan
        final_results = unique_results[:jumlah_data]
        
        df = pd.DataFrame(final_results)
        df.to_excel(filename, index=False)
        if status_callback: status_callback(f"Selesai! {len(final_results)} data tersimpan di {filename}")
        else: print(f"Selesai! {len(final_results)} data tersimpan di {filename}")
    else:
        if status_callback: status_callback("Tidak ada data yang berhasil diambil.")
        else: print("Tidak ada data yang berhasil diambil.")

    driver.quit()

# --- Blok eksekusi langsung ---
if __name__ == '__main__':
    KEYWORD = "promo motor honda 2025"
    JUMLAH_DATA = 15   # Ganti sesuai kebutuhan
    scrape_facebook(KEYWORD, JUMLAH_DATA) 