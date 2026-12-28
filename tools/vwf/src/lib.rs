//! Proportional text for Busou Shinki Battle Masters Mk.2 (replaces the EBOOT text object code, 0x08915f54-0x08917c93).
//! Characters below 0x3000 that have an entry in ADV are Latin: they are drawn at the pen and move it by their own width.
//! Everything else keeps the original 14-pixel cell behaviour, so untranslated text looks exactly as before.
#![no_std]
#![allow(clippy::missing_safety_doc)]
use core::ptr::{addr_of, addr_of_mut, read_volatile, write_volatile};
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! { loop {} }
include!("adv.rs"); // pub static ADV: [u8; 224]

#[repr(C)]
pub struct Text { buf: *mut u16, count: u16, cap: u16, x: i16, y: i16, color: u32, colors: *mut u32, sx: f32, sy: f32, visible: i16, spx: u8, spy: u8, font: *const Font, own: u8, use_colors: u8, fixed: u8, align: u8, extra: u16, ncols: i8, col: u8 }
#[repr(C)]
pub struct Font { tex: *const u32, _a: [u32; 2], pages: u8, cell: u8, half: u8, _b: u8, _c: [u32; 3], map: *const u16, _d: [u8; 0x80], glyphs: *const Glyph }
#[repr(C)]
pub struct Glyph { code: [u8; 2], u: u8, v: u8, w: u8, h: u8, xo: u8, yo: u8, page: u8 }
#[repr(C)]
pub struct Vert { u: u16, v: u16, c: u32, x: i16, y: i16, z: i16, pad: i16 }
#[repr(C)]
pub struct Batch { total: u16, n: u8, _p: u8, cap: u16, _q: u16, list: *mut *mut Text }

const PAGE_CAP: usize = 508;
const CHOICE_CAP: usize = 64;
static mut PAGE: [u16; PAGE_CAP] = [0; PAGE_CAP];
static mut PAGE_LEN: u32 = 0;
static mut CHOICE: [[u16; CHOICE_CAP]; 3] = [[0; CHOICE_CAP]; 3];
static mut NAME: [u16; 32] = [0; 32];

#[inline(always)]
unsafe fn rd(p: *const u16, i: usize) -> u32 { read_volatile(p.add(i)) as u32 }
#[inline(always)]
unsafe fn wr(p: *mut u16, i: usize, v: u32) { write_volatile(p.add(i), v as u16) }

/// width of a Latin character, 0 for everything that keeps the 14-pixel cell
#[inline(never)]
unsafe fn latin(c: u32) -> u32 {
    let i = if c.wrapping_sub(0x20) < 0x60 { c - 0x20 } else if c.wrapping_sub(0xa0) < 0x60 { c - 0x40 } else if c.wrapping_sub(0x2010) < 0x20 { c - 0x2010 + 0xc0 } else { return 0 };
    *(addr_of!(ADV) as *const u8).add(i as usize) as u32
}
/// Latin width of character i of a line; spaces that pad a number (from %3d) are as wide as a digit, so columns stay aligned
#[inline(never)]
unsafe fn adv(b: *const u16, i: usize, n: usize) -> u32 {
    let c = rd(b, i);
    if c == 0x20 && (i == 0 || matches!(rd(b, i - 1), 0x20 | 0x0a | 0x3a)) {
        let mut k = i;
        while k < n && rd(b, k) == 0x20 { k += 1 }
        if k < n && rd(b, k).wrapping_sub(0x30) < 10 { return latin(0x30) }
    }
    latin(c)
}

/// copies characters into the object, breaking lines at spaces once they are wider than ncols cells
struct Put { t: *mut Text, n: usize, w: u32, space: usize, max: u32 }
impl Put {
    unsafe fn new(t: *mut Text) -> Put {
        (*t).count = 0; (*t).col = 0;
        let c = (*t).ncols;
        Put { t, n: 0, w: 0, space: 0, max: if c > 0 { c as u32 * 14 } else { 0xffff } }
    }
    #[inline(never)]
    unsafe fn add(&mut self, c: u32) {
        let t = self.t;
        let cap = (*t).cap as usize;
        if c == 9 || self.n >= cap { return }
        let b = (*t).buf;
        if c == 10 { wr(b, self.n, c); self.n += 1; self.w = 0; self.space = 0; (*t).count = self.n as u16; return }
        let l = latin(c); let a = if l != 0 { l } else { 14 };
        if self.w + a > self.max && c != 0x20 {
            if self.space != 0 { // move the last word to the next line
                wr(b, self.space - 1, 10);
                let mut w = 0; let mut i = self.space;
                while i < self.n { let l = latin(rd(b, i)); w += if l != 0 { l } else { 14 }; i += 1 }
                self.w = w; self.space = 0;
            } else { wr(b, self.n, 10); self.n += 1; self.w = 0; if self.n >= cap { (*t).count = self.n as u16; return } }
        }
        wr(b, self.n, c); self.n += 1; self.w += a;
        if c == 0x20 { self.space = self.n }
        (*t).count = self.n as u16;
    }
}
/// the dialogue window stores markers 1-3 (choice) and 4 (speaker name) where the short text buffers used to be
#[inline(always)]
unsafe fn real(s: *const u16) -> *const u16 {
    match rd(s, 0) { c @ 1..=3 => addr_of!(CHOICE[c as usize - 1]) as *const u16, 4 => addr_of!(NAME) as *const u16, _ => s }
}
#[no_mangle]
pub unsafe extern "C" fn set_text16(t: *mut Text, s: *const u16) { set_text16n(t, s, 0xffff) }
#[no_mangle]
pub unsafe extern "C" fn set_text16n(t: *mut Text, s: *const u16, n: u32) {
    let s = real(s); let mut p = Put::new(t); let mut i = 0;
    while i < (n & 0xffff) as usize { let c = rd(s, i); if c == 0 { break } p.add(c); i += 1 }
}
#[no_mangle]
pub unsafe extern "C" fn set_text8(t: *mut Text, s: *const u8) {
    let mut p = Put::new(t); let mut s = s;
    loop {
        let a = *s as u32; s = s.add(1);
        if a == 0 { break }
        let (mut c, mut k) = if a < 0x80 { (a, 0) } else if a < 0xe0 { (a & 0x1f, 1) } else { (a & 15, 2) };
        while k > 0 { let b = *s as u32; if b & 0xc0 != 0x80 { break } c = c << 6 | (b & 0x3f); s = s.add(1); k -= 1 }
        p.add(c);
    }
}

// ---- menu labels (layout object at 0x088f10c8): cells are 15/14 of the character size (gap included) ----
/// width of a label line in pixels; n counts the final 0. Lines without Latin characters give the original n * (size + gap) - gap
#[no_mangle]
#[link_section = ".lab1"]
pub unsafe extern "C" fn label_width(b: *const u16, e: *const u16, size: u32) -> u32 {
    let n = (e as usize - b as usize) >> 1;
    if n < 2 { return 0 }
    let n = n - 1; let mut w = 0; let mut i = 0; let mut l = 0;
    while i < n { l = adv(b, i, n); w += if l != 0 { l } else { 15 }; i += 1 }
    if l == 0 { w -= 1 }
    w * size / 14
}
/// automatic line break of a label: takes n characters from b[at..], cols cells per line. Low word: characters on this line, high word: 1 = skip the next one (space or line feed)
#[no_mangle]
#[link_section = ".lab2"]
pub unsafe extern "C" fn label_fit(b: *const u16, at: usize, cols: u32, n: usize) -> u64 {
    let b = b.add(at); let max = cols * 15; let mut w = 0; let mut i = 0; let mut sp = 0;
    while i < n {
        let c = rd(b, i); let l = latin(c); w += if l != 0 { l } else { 15 };
        if c == 0x20 { sp = i }
        if w > max && c != 0x20 { return if sp != 0 { sp as u64 | 1 << 32 } else { i as u64 } }
        i += 1;
    }
    n as u64 | 1 << 32
}

// ---- dialogue window (menu.elf): o = window object ----
#[inline(always)]
unsafe fn b8(o: *mut u8, k: usize) -> *mut u8 { o.add(k) }
#[inline(always)]
unsafe fn clear(o: *mut u8, k: usize) { write_volatile(o.add(k), 0) }
/// native 9: append one line to the page. The byte counter at +0xcc counts PAIRS of characters, so text types twice as fast
#[no_mangle]
pub unsafe extern "C" fn page_add(o: *mut u8, s: *const u16) {
    if *b8(o, 0xc7) != 0 { clear(o, 0xcd); clear(o, 0xcc); clear(o, 0xcb); clear(o, 0xca); clear(o, 0xbb) }
    *b8(o, 0xc7) = 0;
    if rd(s, 0) == 0 { return } // the English text of a page may leave a call empty: no line for it
    let p = addr_of_mut!(PAGE) as *mut u16;
    let mut n = if *b8(o, 0xcc) == 0 { 0 } else { PAGE_LEN as usize };
    let mut i = 0;
    while n < PAGE_CAP - 3 { let c = rd(s, i); if c == 0 { break } wr(p, n, c); n += 1; i += 1 }
    wr(p, n, 10); wr(p, n + 1, 0); n += 1;
    PAGE_LEN = n as u32; *b8(o, 0xcb) = 0; *b8(o, 0xcc) = ((n + 1) >> 1) as u8;
}
/// replaces the two calls of 0x08ae029c(widget, buffer, n)
#[no_mangle]
pub unsafe extern "C" fn page_show(w: *mut u8, _b: *const u16, n: u32) {
    let f: extern "C" fn(*mut u8, *const u16, u32) = core::mem::transmute(0x08ae029cusize);
    f(w, addr_of!(PAGE) as *const u16, n * 2)
}
/// native 0xb: add a choice; the wide window is used once a line does not fit the narrow one (10 cells)
#[no_mangle]
pub unsafe extern "C" fn choice_add(o: *mut u8, s: *const u16, id: u32) {
    if *b8(o, 0xc7) != 1 {
        clear(o, 0xcd); clear(o, 0xcf); clear(o, 0xc9); clear(o, 0xc3);
        for k in 0..3 { wr(o.add(0x18e + 0x28 * k) as *mut u16, 0, 0) }
    }
    *b8(o, 0xc7) = 1;
    let k = *b8(o, 0xcd) as usize;
    if k > 2 { return }
    let d = addr_of_mut!(CHOICE[k]) as *mut u16; let mut n = 0; let mut w = 0;
    while n < CHOICE_CAP - 1 { let c = rd(s, n); if c == 0 { break } wr(d, n, c); n += 1; let l = latin(c); w += if l != 0 { l } else { 14 } }
    wr(d, n, 0); wr(o.add(0x18e + 0x28 * k) as *mut u16, 0, k as u32 + 1);
    if w > 140 { *b8(o, 0xc3) = 1 }
    *(o.add(0xec + 4 * k) as *mut u32) = id; *b8(o, 0xdc + k) = n as u8; *b8(o, 0xcd) = k as u8 + 1;
}
#[no_mangle]
pub unsafe extern "C" fn name_set(o: *mut u8, s: *const u16) {
    let d = addr_of_mut!(NAME) as *mut u16; let mut n = 0;
    while n < 31 { let c = rd(s, n); if c == 0 { break } wr(d, n, c); n += 1 }
    wr(d, n, 0); wr(o.add(0x206) as *mut u16, 0, if n != 0 { 4 } else { 0 });
    *b8(o, 0xce) = n as u8; *b8(o, 0xbc) = 1;
}

// ---- drawing ----
#[inline(always)]
unsafe fn glyph(f: *const Font, c: u32) -> *const Glyph {
    let m = (*f).map; let mut i = *m.add(c as usize);
    if i == 0xffff { i = *m.add(0x2d) }
    (*f).glyphs.add(i as usize)
}
unsafe fn step(t: *const Text, i: usize, n: usize) -> f32 {
    let l = adv((*t).buf, i, n);
    if l != 0 { return l as f32 * (*t).sx }
    let sp = (*t).spx as f32 * (*t).sx; let f = (*t).font;
    if (*t).fixed != 0 { (*f).cell as f32 * (*t).sx + sp } else { (*glyph(f, rd((*t).buf, i))).w as f32 * (*t).sx + sp }
}
/// first pen position of the line that starts at i
#[inline(never)]
unsafe fn start(t: *const Text, mut i: usize, n: usize) -> f32 {
    if (*t).align == 0 { return (*t).x as f32 }
    let mut w = 0.0f32;
    while i < n && rd((*t).buf, i) != 10 { w += step(t, i, n); i += 1 }
    let c = (*t).ncols as i32;
    let bx = (*(*t).font).cell as f32 * (*t).sx * c as f32 + ((*t).spx as i32 * (c - 1)) as f32 + (*t).extra as f32 - w;
    (*t).x as f32 + if (*t).align == 1 { bx * 0.5 } else { bx }
}
#[inline(always)]
unsafe fn vcall(r: *mut u8, off: usize) -> (*mut u8, usize) {
    let v = (*(r as *const *const u8)).add(off);
    (r.offset(*(v as *const i16) as isize), *(v.add(4) as *const usize))
}
#[no_mangle]
pub unsafe extern "C" fn draw(b: *mut Batch, r: *mut u8) {
    let (o, f) = vcall(r, 0x18);
    let alloc: extern "C" fn(*mut u8, u32) -> *mut Vert = core::mem::transmute(f);
    let mut v = alloc(o, ((*b).total as u32) << 5);
    let mut from = v; let mut nv = 0u32;
    for k in 0..(*b).n as usize {
        let t = *(*b).list.add(k); let font = (*t).font;
        if (*t).align > 2 { continue }
        let mut page = 255u8;
        let n = (*t).count as usize; let vis = if (*t).visible < 0 { 0 } else { (*t).visible as usize };
        let vis = if vis < n { vis } else { n };
        let cell = (*font).cell as i32; let half = (*font).half;
        let (mut px, mut py) = (start(t, 0, n), (*t).y as f32);
        for i in 0..vis {
            let c = rd((*t).buf, i);
            if c == 10 { px = start(t, i + 1, n); py += (cell as f32 + (*t).spy as f32) * (*t).sy; continue }
            let l = latin(c); let g = glyph(font, c);
            if c != 0x20 && (*g).page < (*font).pages {
                if page != (*g).page {
                    if nv != 0 { flush(r, font, page, nv, from) }
                    from = v; nv = 0; page = (*g).page;
                }
                let (w, h) = ((*g).w, (*g).h);
                let off = if l != 0 { 0.0 } else if w > half || h >= half { (cell - w as i32) as f32 * 0.5 } else { (*g).xo as f32 };
                let x = px + off * (*t).sx; let y = py + (*g).yo as f32 * (*t).sy;
                let col = if (*t).use_colors != 0 { *(*t).colors.add(i) } else { (*t).color };
                *v = Vert { u: (*g).u as u16, v: (*g).v as u16, c: col, x: ti(x), y: ti(y), z: 0, pad: 0 };
                *v.add(1) = Vert { u: (*g).u as u16 + w as u16, v: (*g).v as u16 + h as u16, c: col, x: ti(x + w as f32 * (*t).sx), y: ti(y + h as f32 * (*t).sy), z: 0, pad: 0 };
                v = v.add(2); nv += 2;
            }
            px += step(t, i, n);
        }
        if nv != 0 { flush(r, font, page, nv, from); from = v; nv = 0 }
    }
    let reset: extern "C" fn(*mut Batch) = core::mem::transmute(0x08916c30usize);
    reset(b)
}
#[inline(always)]
fn ti(x: f32) -> i16 { unsafe { x.to_int_unchecked::<i32>() as i16 } }
#[inline(never)]
unsafe fn flush(r: *mut u8, f: *const Font, page: u8, n: u32, v: *const Vert) {
    let (o, d) = vcall(r, 0x20);
    let d: extern "C" fn(*mut u8, u32, u32, *const Vert) = core::mem::transmute(d);
    d(o, *(*f).tex.add(page as usize), n, v)
}
