# -*- coding: utf-8 -*-
"""
TỰ CẬP NHẬT WEB KHI DỮ LIỆU ĐỔI.
Bấm đúp mở file này rồi cứ để cửa sổ chạy (thu nhỏ cũng được). Đóng cửa sổ là dừng.
Theo dõi du_lieu/data.json (hoặc thư mục ghi trong thu_muc_du_lieu.txt).
"""
import time
import hashlib
import datetime

import export_web

CHECK = 5          # mấy giây xem lại dữ liệu 1 lần
SETTLE = 15        # dữ liệu đứng yên bấy nhiêu giây mới xuất (tránh lúc đang chép dở)
GAP = 60           # hai lần đẩy cách nhau ít nhất bấy nhiêu giây
PER_HOUR = 9       # GitHub Pages giới hạn khoảng 10 lần dựng trang mỗi giờ
RETRY = 60         # đẩy lỗi thì bao lâu thử lại


def log(text):
    print(f"[{datetime.datetime.now():%d/%m %H:%M:%S}] {text}", flush=True)


def fingerprint():
    try:
        with open(export_web.data_file(), "rb") as f:
            return hashlib.sha1(f.read()).hexdigest()
    except OSError:
        return None


class Watcher:
    def __init__(self):
        self.seen, self.since = None, 0.0      # bản vừa thấy, thấy từ lúc nào
        self.done, self.next_try = None, 0.0   # bản đã đưa lên web, sớm nhất được đẩy tiếp
        self.pushes, self.told = [], False

    def step(self, now):
        """Một lần kiểm tra. Trả về True nếu vừa đưa dữ liệu mới lên."""
        fp = fingerprint()
        if fp != self.seen:
            self.seen, self.since = fp, now
            if fp is None:
                log(f"Chưa thấy file dữ liệu: {export_web.data_file()}")
        if not fp or fp == self.done or now - self.since < SETTLE or now < self.next_try:
            return False
        self.pushes = [t for t in self.pushes if now - t < 3600]
        if len(self.pushes) >= PER_HOUR:
            if not self.told:
                log("Đã đẩy nhiều lần trong 1 giờ, đợi một lúc rồi đẩy tiếp.")
                self.told = True
            return False
        self.told = False
        try:
            ok, msg = export_web.export_data(auto_push=True)
        except Exception as e:
            ok, msg = False, f"Lỗi: {e}"
        log(msg)
        if ok:
            self.done, self.next_try = fp, now + GAP
            self.pushes.append(now)
        else:
            self.next_try = now + RETRY
            log(f"Sẽ thử lại sau {RETRY} giây.")
        return ok


def main():
    log(f"Đang theo dõi: {export_web.data_file()}")
    log("Cứ để cửa sổ này chạy. Đóng cửa sổ là dừng tự cập nhật.")
    watcher = Watcher()
    while True:
        watcher.step(time.monotonic())
        time.sleep(CHECK)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        log(f"Dừng vì lỗi: {e}")
        input("Bấm Enter để đóng...")
