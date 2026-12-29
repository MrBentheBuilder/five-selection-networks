use std::{env, fs};
type Net = Vec<(usize, usize)>;
fn read(n: usize, s: usize) -> Net {
    let name = format!("networks/n{n}.txt");
    let g: Net = fs::read_to_string(name)
        .unwrap()
        .split_whitespace()
        .map(|x| {
            let (a, b) = x.split_once(':').unwrap();
            let i = a.parse::<usize>().unwrap();
            let j = b.parse::<usize>().unwrap();
            assert!(i != j && i < n && j < n);
            (i, j)
        })
        .collect();
    assert_eq!(g.len(), s);
    g
}
fn check(n: usize, g: &Net, m: usize, h: &Net) {
    let r = m - n + 1;
    assert!(r >= 2 && h.len() == g.len() + 3 * r - 2);
    let mut live = vec![vec![]; m];
    let mut used = vec![false; m];
    let mut loss = vec![vec![]; m];
    for (k, &(a, b)) in h[..r].iter().enumerate() {
        assert!(a == if k == 0 { 0 } else { n + k - 1 });
        assert!(b < n && !used[a] && !used[b]);
        used[a] = true;
        used[b] = true;
        live[a].push(b);
    }
    for &(a, b) in &h[r..2 * r - 1] {
        assert!(a >= n && !live[a].is_empty() && !live[b].is_empty());
        let branch = std::mem::take(&mut live[a]);
        for &i in &branch {
            for &j in &live[b] {
                loss[a].push((i, j));
            }
        }
        live[b].extend(branch);
    }
    assert_eq!(live[0].len(), r);
    let mut taps = vec![None; m];
    let mut t = 0;
    for &(a, b) in &h[2 * r - 1..] {
        if a >= n {
            assert!(b < n && taps[a].is_none());
            taps[a] = Some((t, b));
        } else {
            assert_eq!((a, b), g[t]);
            t += 1;
        }
    }
    assert_eq!(t, g.len());
    let mut v = vec![0u64; n];
    let mut count = 0u64;
    for a in n..m {
        let (k, b) = taps[a].unwrap();
        for &(i, j) in &loss[a] {
            for base in (0..n).step_by(64) {
                v.fill(0);
                let mut mask = 0;
                for x in base..(base + 64).min(n) {
                    if x == 0 || x == i || x == j {
                        continue;
                    }
                    v[x] = 1u64 << (x - base);
                    mask |= v[x];
                }
                v[0] = mask;
                v[i] = mask;
                v[j] = mask;
                for (part, seg) in [&g[..k], &g[k..]].into_iter().enumerate() {
                    for &(x, y) in seg {
                        let z = v[x];
                        v[x] &= v[y];
                        v[y] |= z;
                    }
                    // Inject only after the first segment, including a possible empty prefix.
                    if part == 0 {
                        assert_eq!(v[b], 0);
                        v[b] = mask;
                    }
                }
                for (x, &z) in v.iter().enumerate() {
                    assert_eq!(z, if (4..9).contains(&x) { mask } else { 0 });
                }
                count += mask.count_ones() as u64;
            }
        }
    }
    assert_eq!(count, (r * (r - 1) / 2 * (n - 3)) as u64);
    println!(
        "n={m} gates={} from={n} pairs={r} loss_cases={count} passed",
        h.len()
    );
}
fn main() {
    let mut n = 26;
    let mut g = read(n, 69);
    for name in env::args().skip(1) {
        let m = name.parse::<usize>().unwrap();
        let h = read(m, g.len() + 3 * (m - n) + 1);
        check(n, &g, m, &h);
        if m != 47 {
            g = h;
            n = m;
        }
    }
}
