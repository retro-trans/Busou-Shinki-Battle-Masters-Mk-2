//! CRILAYLA compressor: crilayla <in> <out>   (built on demand by tools/cpk.py)
use std::{env, fs};
struct Bits { out: Vec<u8>, pool: u32, n: u32 }
impl Bits { fn put(&mut self, v: u32, k: u32) { for i in (0..k).rev() { self.pool = self.pool << 1 | (v >> i & 1); self.n += 1; if self.n == 8 { self.out.push(self.pool as u8); self.pool = 0; self.n = 0 } } } }
fn cost(l: usize) -> usize { let l = l - 3; 14 + if l < 3 { 2 } else if l < 10 { 5 } else if l < 41 { 10 } else { 18 + (l - 41) / 255 * 8 } }
fn main() {
    let a: Vec<String> = env::args().collect(); let d = fs::read(&a[1]).unwrap(); assert!(d.len() > 256);
    let r: Vec<u8> = d[256..].iter().rev().cloned().collect(); let n = r.len(); const W: usize = 8194;
    let mut head = vec![usize::MAX; 1 << 16]; let mut prev = vec![usize::MAX; n]; let h = |i: usize| ((r[i] as usize) << 8 ^ (r[i + 1] as usize) << 4 ^ (r[i + 2] as usize).wrapping_mul(0x9d)) & 0xffff;
    let mut best = vec![(0usize, 0usize); n]; // longest match at every position
    for i in 0..n { if i + 2 >= n { continue } let k = h(i); let mut c = head[k]; let mut t = 0;
        if i > 0 && best[i - 1].0 > 3 { best[i] = (best[i - 1].0 - 1, best[i - 1].1) } if best[i].0 >= 96 { t = 999 } // inside a long match: keep it
        while c != usize::MAX && i - c <= W && t < 128 { let ds = i - c; let m = best[i].0; if ds >= 3 && (i + m < n && r[c + m] == r[i + m]) { let mut l = 0; while i + l < n && r[c + l] == r[i + l] && l < 1024 { l += 1 } if l >= 3 && l > best[i].0 { best[i] = (l, ds); if l >= 256 { break } } } c = prev[c]; t += 1 }
        prev[i] = head[k]; head[k] = i; }
    let mut dp = vec![usize::MAX; n + 1]; let mut ch = vec![0usize; n]; dp[n] = 0;
    for i in (0..n).rev() { dp[i] = dp[i + 1] + 9; let m = best[i].0; let mut l = m; while l >= 3 { let c = dp[i + l] + cost(l); if c < dp[i] { dp[i] = c; ch[i] = l } if l > 64 { l = if m - l > 8 { 64 } else { l - 1 } } else { l -= 1 } } }
    let mut b = Bits { out: vec![], pool: 0, n: 0 }; let mut i = 0;
    while i < n { let l = ch[i]; if l == 0 { b.put(0, 1); b.put(r[i] as u32, 8); i += 1; continue }
        b.put(1, 1); b.put(best[i].1 as u32 - 3, 13); let mut x = l - 3; let mut done = false;
        for k in [2u32, 3, 5, 8] { let mx = (1usize << k) - 1; if x < mx { b.put(x as u32, k); done = true; break } b.put(mx as u32, k); x -= mx }
        while !done { if x < 255 { b.put(x as u32, 8); done = true } else { b.put(255, 8); x -= 255 } }
        i += l }
    while b.n != 0 { b.put(0, 1) } while b.out.len() % 4 != 0 { b.out.push(0) }
    b.out.reverse(); let mut o = b"CRILAYLA".to_vec(); o.extend((n as u32).to_le_bytes()); o.extend((b.out.len() as u32).to_le_bytes()); o.extend(&b.out); o.extend(&d[..256]); fs::write(&a[2], o).unwrap();
}
