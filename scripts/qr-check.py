import sys, cv2, ctypes
z = ctypes.CDLL("libzbar.so.0")
z.zbar_image_scanner_create.restype = ctypes.c_void_p; z.zbar_image_create.restype = ctypes.c_void_p
z.zbar_image_first_symbol.restype = ctypes.c_void_p; z.zbar_symbol_next.restype = ctypes.c_void_p; z.zbar_symbol_get_data.restype = ctypes.c_char_p
for f in ("zbar_image_scanner_set_config","zbar_image_set_format","zbar_image_set_size","zbar_image_set_data","zbar_scan_image","zbar_image_first_symbol","zbar_symbol_next","zbar_symbol_get_data","zbar_image_destroy","zbar_image_scanner_destroy"):
    pass
def zbar(gray):
    sc = ctypes.c_void_p(z.zbar_image_scanner_create()); z.zbar_image_scanner_set_config(sc, 0, 0, 1)
    img = ctypes.c_void_p(z.zbar_image_create()); z.zbar_image_set_format(img, ctypes.c_uint(0x30303859))
    h, w = gray.shape; z.zbar_image_set_size(img, ctypes.c_uint(w), ctypes.c_uint(h))
    buf = gray.tobytes(); z.zbar_image_set_data(img, buf, ctypes.c_ulong(len(buf)), None)
    n = z.zbar_scan_image(sc, img); out = []
    s = z.zbar_image_first_symbol(img)
    while s: out.append(z.zbar_symbol_get_data(ctypes.c_void_p(s)).decode("utf8", "replace")); s = z.zbar_symbol_next(ctypes.c_void_p(s))
    return out
def decode(path):
    im = cv2.imread(path); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    w = cv2.wechat_qrcode_WeChatQRCode(); r1 = w.detectAndDecode(im)[0]
    r2 = cv2.QRCodeDetector().detectAndDecode(im)[0]
    return {"zbar": zbar(g), "wechat": list(r1), "opencv": r2}
if __name__ == "__main__":
    for p in sys.argv[1:]: print(p, decode(p))
