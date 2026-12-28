"""Japanese strings inside the executables, replaced in their own slots (a longer text fails the build).
0x18f8e4-0x18f8fe in the EBOOT look like katakana but are unreferenced fragments of a unit table: left alone."""
EBOOT = [(0x18b3b7, '決定', 'utf-8', 'OK', 7), (0x18b3be, 'キャンセル', 'utf-8', 'Cancel', 16), (0x1944e9, 'はい', 'utf-8', 'Yes', 7), (0x1944f0, 'いいえ', 'utf-8', 'No', 10),
    (0x18f840, '名前を入力してください。', 'utf-16le', 'Enter a name', 26),                       # on-screen keyboard prompt
    (0x18b4b0, '「', 'utf-8', '"', 4), (0x18b4b4, '」', 'utf-8', '"', 4),   # around Shinki names in the record lists (menu.elf only)
    (0x19419c, '武装神姫バトルマスターズMk.2', 'cp932', 'Busou Shinki Battle Masters Mk.2', 36)]   # save data title
MENU = [(0x7c19c, 'ゲームデータ', 'cp932', 'Game Data', 16), (0x7c1ac, 'クリアデータ', 'cp932', 'Clear Data', 16),
    (0x7c1bc, 'プレイ時間\u3000%s\n試合数\u3000\u3000\u3000%s\nプレイヤー\u3000', 'cp932', 'Play time: %s\nBattles: %s\nPlayer: ', 44),
    (0x12f3c0, '読み込みに失敗しました', 'cp932', 'Failed to load.', 24), (0x12f3d8, 'イベントが再生できませんでした', 'cp932', "Couldn't replay the event.", 32)]
def apply(e, m):
    for mod, L in ((e, EBOOT), (m, MENU)):
        for off, jp, enc, en, size in L:
            z = '\0'.encode(enc); a = jp.encode(enc) + z; b = en.encode(enc) + z
            assert mod.b[off:off+len(a)] == a, (hex(off), jp); assert len(b) <= size, en; assert not any(mod.b[off+len(a):off+size]), hex(off)
            mod.b[off:off+size] = b.ljust(size, b'\0')
