use std::{collections::BTreeSet, fs};
type Gate = (usize, usize);
fn read(n: usize) -> Vec<Gate> {
    let name = format!("networks/n{n}.txt");
    fs::read_to_string(name)
        .unwrap()
        .split_whitespace()
        .map(|t| {
            let (a, b) = t.split_once(':').unwrap();
            let (i, j) = (a.parse::<usize>().unwrap(), b.parse::<usize>().unwrap());
            assert!(i < n && j < n && i != j);
            (i, j)
        })
        .collect()
}
fn audit(m: usize, n: usize) {
    let p = read(m);
    let g = read(n);
    let r = n - m + 1;
    assert_eq!(g.len(), p.len() + 3 * r - 2);
    let pairs = &g[..r];
    let mut parts = BTreeSet::new();
    let mut active = BTreeSet::new();
    for &(a, b) in pairs {
        assert!(parts.insert(a) && parts.insert(b));
        assert!(b < m && b != 0);
        assert!(a >= m || a == 0);
        active.insert(a);
    }
    for &(a, b) in &g[r..2 * r - 1] {
        assert!(active.remove(&a) && active.contains(&b));
    }
    assert_eq!(active, BTreeSet::from([0]));
    let mut tap: BTreeSet<usize> = (m..n).collect();
    let mut orig = vec![];
    for &(a, b) in &g[2 * r - 1..] {
        assert!(b < m);
        if a >= m {
            assert!(tap.remove(&a));
        } else {
            orig.push((a, b));
        }
    }
    assert!(tap.is_empty());
    assert_eq!(orig, p);
    let mut rows = 0;
    let mut w = vec![0u64; n];
    let mut k = 0;
    let check = |w: &mut Vec<u64>, k: usize| {
        for &(a, b) in &g[r..] {
            let x = w[a];
            w[a] &= w[b];
            w[b] |= x;
        }
        let sel = w[4..9].iter().fold(u64::MAX, |x, &y| x & y);
        assert_eq!(sel, u64::MAX >> (64 - k));
        w.fill(0);
    };
    for i in 1..r {
        for j in 0..i {
            let ((a, b), (c, d)) = (pairs[i], pairs[j]);
            for x in 1..m {
                if x == b || x == d {
                    continue;
                }
                for t in [a, b, c, d, x] {
                    w[t] |= 1 << k;
                }
                k += 1;
                rows += 1;
                if k == 64 {
                    check(&mut w, k);
                    k = 0;
                }
            }
        }
    }
    if k != 0 {
        check(&mut w, k);
    }
    assert_eq!(rows, r * (r - 1) / 2 * (m - 3));
    println!("{m}->{n} gates={} legal double-pair rows={rows}", g.len());
}
fn main() {
    for m in [26, 48, 92, 180, 356] {
        audit(m, 2 * m - 4);
    }
}
