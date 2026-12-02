"""
Download ALL product images locally for reliable display.
Run with: python manage.py download_images
"""

import os
import ssl
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from django.core.management.base import BaseCommand
from django.conf import settings


# ALL Product images - using reliable CDN sources
PRODUCT_IMAGES = {
    # iPhones (Apple CDN - works well)
    'iphone_15_blue': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-finish-select-202309-6-1inch-blue?wid=400&hei=400&fmt=jpeg&qlt=90',
    'iphone_15_black': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-finish-select-202309-6-1inch-black?wid=400&hei=400&fmt=jpeg&qlt=90',
    'iphone_15_pink': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-finish-select-202309-6-1inch-pink?wid=400&hei=400&fmt=jpeg&qlt=90',
    'iphone_15_pro': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-pro-finish-select-202309-6-1inch-naturaltitanium?wid=400&hei=400&fmt=jpeg&qlt=90',
    'iphone_15_pro_max': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-pro-finish-select-202309-6-7inch-blacktitanium?wid=400&hei=400&fmt=jpeg&qlt=90',
    
    # Samsung Galaxy (Samsung CDN)
    'samsung_s24_ultra': 'https://images.samsung.com/is/image/samsung/p6pim/in/2401/gallery/in-galaxy-s24-ultra-sm-s928-sm-s928bzkcins-thumb-539573163?$172_172_PNG$',
    'samsung_s24': 'https://images.samsung.com/is/image/samsung/p6pim/in/2401/gallery/in-galaxy-s24-sm-s921-sm-s921bzkqins-thumb-539573175?$172_172_PNG$',
    'samsung_s23_ultra': 'https://images.samsung.com/is/image/samsung/p6pim/in/2302/gallery/in-galaxy-s23-ultra-s918-sm-s918bzgcins-thumb-534856063?$172_172_PNG$',
    'samsung_a54': 'https://images.samsung.com/is/image/samsung/p6pim/in/sm-a546elvcins/gallery/in-galaxy-a54-5g-sm-a546-sm-a546elvcins-thumb-534933433?$172_172_PNG$',
    'samsung_m34': 'https://images.samsung.com/is/image/samsung/p6pim/in/sm-m346bzkhins/gallery/in-galaxy-m34-5g-sm-m346-sm-m346bzkhins-thumb-537243633?$172_172_PNG$',
    
    # Google Pixel (Google Store)
    'pixel_8': 'https://lh3.googleusercontent.com/wdh6jgsKCwwUaKWlxKLNWdGP6pN5ZW6qK5zvTLBp4Hcd7h6TzVqj8KlDHgfKq7q5dYW8=w400',
    'pixel_8_pro': 'https://lh3.googleusercontent.com/wdh6jgsKCwwUaKWlxKLNWdGP6pN5ZW6qK5zvTLBp4Hcd7h6TzVqj8KlDHgfKq7q5dYW8=w400',
    'pixel_7a': 'https://lh3.googleusercontent.com/qSxN2tnGLT7v_5WS8r9sBF5D2nfbUhknfVGLBnB6KqK9VCKBrSvPCJLvL6xQSJhO=w400',
    
    # OnePlus
    'oneplus_12': 'https://oasis.opstatics.com/content/dam/oasis/page/2024/in/smartphones/12-5g/specs/Silky-Black-front.png',
    'oneplus_11': 'https://oasis.opstatics.com/content/dam/oasis/page/2023/in/smartphone/11-5g/specs/titan-black.png',
    'oneplus_nord': 'https://oasis.opstatics.com/content/dam/oasis/page/2024/in/smartphones/nord-ce4/specs/dark-chrome.png',
    
    # Laptops
    'hp_laptop': 'https://ssl-product-images.www8-hp.com/digmedialib/prodimg/lowres/c08467761.png',
    'dell_laptop': 'https://i.dell.com/is/image/DellContent/content/dam/ss2/product-images/dell-client-products/notebooks/inspiron-notebooks/15-3520/media-gallery/notebook-inspiron-15-3520-gallery-1.psd?fmt=png-alpha&wid=400',
    'asus_laptop': 'https://dlcdnwebimgs.asus.com/gain/e26d8b6c-1f91-4c8e-914e-0f893a5b3d2f/w400',
    'lenovo_laptop': 'https://p1-ofp.static.pub/fes/cms/2022/08/23/gpgqyp6k1s7rvj6mxv0q7bx6lxf6mo385652.png',
    'macbook_air': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/mba13-midnight-select-202402?wid=400&hei=400&fmt=jpeg&qlt=90',
    
    # Headphones
    'sony_headphones': 'https://sony.scene7.com/is/image/sonyglobalsolutions/wh-1000xm5_Primary_image?$categorypdpnav$',
    'airpods_pro': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/MQD83?wid=400&hei=400&fmt=jpeg&qlt=90',
    'jbl_headphones': 'https://www.jbl.com/dw/image/v2/AAUJ_PRD/on/demandware.static/-/Sites-masterCatalog_Harman/default/dw2c7e8c7b/JBL_TUNE_510BT_Hero_Blue.png?sw=400',
    'boat_headphones': 'https://cdn.shopify.com/s/files/1/0057/8938/4802/products/main-black.png?v=1609933614&width=400',
    
    # TVs
    'samsung_tv': 'https://images.samsung.com/is/image/samsung/p6pim/in/ua43aue65akxxl/gallery/in-crystal-uhd-au7002-ua43aue65akxxl-thumb-532703551?$172_172_PNG$',
    'sony_tv': 'https://sony.scene7.com/is/image/sonyglobalsolutions/01_KD-X75K_Primary-image?$categorypdpnav$',
    'lg_tv': 'https://www.lg.com/in/images/tvs/md07556156/gallery/medium01.jpg',
    
    # Watches
    'apple_watch': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/watch-s9-aluminum-midnight-aluminum-midnight-band-sport?wid=400&hei=400&fmt=jpeg&qlt=90',
    'samsung_watch': 'https://images.samsung.com/is/image/samsung/p6pim/in/2306/gallery/in-galaxy-watch6-classic-r960-sm-r960nzkains-thumb-537207844?$172_172_PNG$',
    'noise_watch': 'https://cdn.shopify.com/s/files/1/0291/6346/5765/products/1_d4a48eb7-2e07-4d08-8c15-8a0d7e0f2c0e_600x.png?v=1667298437',
    
    # iPads/Tablets
    'ipad': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/ipad-10th-gen-finish-select-202212-blue-wifi?wid=400&hei=400&fmt=jpeg&qlt=90',
    'samsung_tab': 'https://images.samsung.com/is/image/samsung/p6pim/in/sm-x710nzaainu/gallery/in-galaxy-tab-s9-wifi-sm-x710-sm-x710nzaainu-thumb-537244189?$172_172_PNG$',
    
    # Gaming
    'ps5': 'https://gmedia.playstation.com/is/image/SIEPDC/ps5-product-thumbnail-01-en-14sep21?$100px$',
    'xbox': 'https://compass-ssl.xbox.com/assets/a1/9c/a19c98e4-0c1d-40d5-bd23-c4f2ad66f50e.png?n=Xbox-Series-X_Image-702_304x456.png',
    'nintendo_switch': 'https://assets.nintendo.com/image/upload/c_fill,w_400/q_auto:best/f_auto/dpr_2.0/ncom/en_US/switch/site-design-update/switch-background',
    
    # Cameras
    'canon_camera': 'https://static.bhphoto.com/images/images500x500/canon_eos_r6_mark_ii_1667858521_1729100.jpg',
    'sony_camera': 'https://sony.scene7.com/is/image/sonyglobalsolutions/Primary_image-2?$categorypdpnav$',
    'gopro': 'https://gopro.com/content/dam/help/hero-12-black/HERO-12-Black_Primary_image.png',
}


class Command(BaseCommand):
    help = 'Download ALL product images to local static folder'

    def handle(self, *args, **options):
        products_dir = os.path.join(settings.BASE_DIR, 'static', 'images', 'products')
        os.makedirs(products_dir, exist_ok=True)
        
        self.stdout.write(f"Downloading {len(PRODUCT_IMAGES)} images to: {products_dir}")
        
        # Create SSL context
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        success_count = 0
        fail_count = 0
        
        for name, url in PRODUCT_IMAGES.items():
            filepath = os.path.join(products_dir, f"{name}.jpg")
            
            if os.path.exists(filepath):
                self.stdout.write(f"  [EXISTS] {name}.jpg")
                success_count += 1
                continue
            
            try:
                req = Request(url)
                req.add_header('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
                req.add_header('Accept', 'image/*')
                
                response = urlopen(req, timeout=15, context=ctx)
                content = response.read()
                
                with open(filepath, 'wb') as f:
                    f.write(content)
                
                self.stdout.write(self.style.SUCCESS(f"  [OK] {name}.jpg"))
                success_count += 1
                
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"  [FAIL] {name}: {str(e)[:50]}"))
                fail_count += 1
        
        self.stdout.write(self.style.SUCCESS(f"\nDone! Success: {success_count}, Failed: {fail_count}"))
