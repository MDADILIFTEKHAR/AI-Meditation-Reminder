# Minimal replacement for the removed imghdr module (Python 3.13+)
import os

def what(file, h=None):
    if h is None:
        with open(file, 'rb') as f:
            h = f.read(32)
    if h.startswith(b'\xff\xd8'):
        return 'jpeg'
    if h.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    if h.startswith(b'GIF87a') or h.startswith(b'GIF89a'):
        return 'gif'
    if h[:2] == b'BM':
        return 'bmp'
    return None
