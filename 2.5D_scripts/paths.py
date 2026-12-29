"""Đường dẫn/cấu hình dùng chung cho bộ script 2.5D.

Mặc định mọi thứ tính tương đối từ thư mục ``2.5D_scripts`` nên clone về
máy nào cũng chạy được. Muốn trỏ sang chỗ khác thì đặt biến trong file
``2.5D_scripts/.env`` (chép từ ``.env.example``) hoặc biến môi trường:

- ``STUDIO_DIR``: thư mục ``growkaz-stickman-studio`` chứa ``projects/...``
  (words.json, mix.wav). Đường dẫn tương đối tính từ ``2.5D_scripts``.
- ``FONT_DIR``: thư mục chứa phông chữ.
- ``FONT_BLACK`` / ``FONT_BOLD`` / ``FONT_SEMI`` / ``FONT_REG`` /
  ``FONT_MONO`` / ``FONT_MONOR``: file phông cụ thể cho từng kiểu chữ.
- ``CAPTION_FONT``: tên phông phụ đề ASS (mặc định suy từ file phông black).
"""
import glob
import os

ROOT = os.path.dirname(os.path.abspath(__file__))


def _load_env():
    p = os.path.join(ROOT, '.env')
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            for ln in f:
                ln = ln.strip()
                if ln and not ln.startswith('#') and '=' in ln:
                    k, v = ln.split('=', 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_env()


def env_path(name, default):
    """Đường dẫn từ biến môi trường ``name``; tương đối tính từ ROOT."""
    v = os.environ.get(name, '').strip()
    if not v:
        return default
    v = os.path.expanduser(os.path.expandvars(v))
    return v if os.path.isabs(v) else os.path.join(ROOT, v)


# Thư mục studio ngoài repo (words.json, mix.wav). Mặc định giữ nguyên
# vị trí cũ: 2.5D_scripts/growkaz-stickman-studio
STUDIO_DIR = env_path('STUDIO_DIR', os.path.join(ROOT, 'growkaz-stickman-studio'))

_FONT_FILES = {
    'black': ['seguibl.ttf', 'NotoSans-Black.ttf', 'DejaVuSans-Bold.ttf',
              'LiberationSans-Bold.ttf', 'Arial Bold.ttf'],
    'bold': ['segoeuib.ttf', 'NotoSans-Bold.ttf', 'DejaVuSans-Bold.ttf',
             'LiberationSans-Bold.ttf', 'Arial Bold.ttf'],
    'semi': ['seguisb.ttf', 'NotoSans-SemiBold.ttf', 'DejaVuSans-Bold.ttf',
             'LiberationSans-Bold.ttf'],
    'reg': ['segoeui.ttf', 'NotoSans-Regular.ttf', 'DejaVuSans.ttf',
            'LiberationSans-Regular.ttf', 'Arial.ttf'],
    'mono': ['consolab.ttf', 'NotoSansMono-Bold.ttf', 'DejaVuSansMono-Bold.ttf',
             'LiberationMono-Bold.ttf'],
    'monor': ['consola.ttf', 'NotoSansMono-Regular.ttf', 'DejaVuSansMono.ttf',
              'LiberationMono-Regular.ttf'],
}

_FONT_DIRS = [
    'C:/Windows/Fonts',
    '/usr/share/fonts/truetype/dejavu',
    '/usr/share/fonts/truetype/liberation',
    '/usr/share/fonts/truetype/noto',
    '/usr/share/fonts',
    '/Library/Fonts',
    os.path.expanduser('~/Library/Fonts'),
    os.path.expanduser('~/.fonts'),
    os.path.expanduser('~/.local/share/fonts'),
]


def font_path(style='black'):
    """File phông cho kiểu chữ ``style`` trên Windows/macOS/Linux.

    Ưu tiên biến ``FONT_<STYLE>``, rồi ``FONT_DIR``, rồi phông hệ thống
    (Segoe UI/Consolas trên Windows, DejaVu/Liberation/Noto trên Linux).
    """
    direct = env_path('FONT_' + style.upper(), '')
    if direct:
        if os.path.exists(direct):
            return direct
        raise FileNotFoundError(
            f'FONT_{style.upper()} trỏ tới file không tồn tại: {direct}')
    names = _FONT_FILES[style]
    dirs = []
    font_dir = env_path('FONT_DIR', '')
    if font_dir:
        dirs.append(font_dir)
    dirs += _FONT_DIRS
    for d in dirs:
        for name in names:
            p = os.path.join(d, name)
            if os.path.exists(p):
                return p
    # Linux hay xếp phông trong thư mục con: quét một lượt /usr/share/fonts
    for name in names:
        hits = glob.glob(os.path.join('/usr/share/fonts', '**', name),
                         recursive=True)
        if hits:
            return sorted(hits)[0]
    raise FileNotFoundError(
        f'Không tìm thấy phông cho kiểu "{style}" ({", ".join(names)}). '
        f'Đặt FONT_DIR hoặc FONT_{style.upper()} trong '
        f'{os.path.join(ROOT, ".env")} (xem .env.example).')


def ffmpeg_fontsdir(style='black'):
    """Thư mục phông cho filter subtitles/drawtext của FFmpeg (đã escape)."""
    d = os.path.dirname(font_path(style)).replace('\\', '/')
    return d.replace(':', '\\:').replace("'", "\\'")


_CAPTION_FONT_NAMES = {
    'seguibl.ttf': 'Segoe UI Black',
    'NotoSans-Black.ttf': 'Noto Sans Black',
    'DejaVuSans-Bold.ttf': 'DejaVu Sans',
    'LiberationSans-Bold.ttf': 'Liberation Sans',
    'Arial Bold.ttf': 'Arial',
}


def caption_font_name():
    """Tên phông phụ đề ASS khớp file phông black đang dùng."""
    name = os.environ.get('CAPTION_FONT', '').strip()
    if name:
        return name
    return _CAPTION_FONT_NAMES.get(os.path.basename(font_path('black')),
                                   'Segoe UI Black')
