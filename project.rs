// Independent verifier. Compile with rustc --edition=2021 -O -C overflow-checks=yes project.rs
use std::{env, fs};
type Gate = (usize, usize);
const N: usize = 26;
const S: u32 = 0b11111 << 4;
fn run(mut v: u32, g: &[Gate]) -> u32 {
    for &(a, b) in g {
        let d = ((v >> a) & !(v >> b)) & 1;
        v ^= (d << a) | (d << b);
    }
    v
}
fn rows(n: usize, t: usize, mut f: impl FnMut(u32)) {
    let mut v = (1u32 << t) - 1;
    while v < (1 << n) {
        f(v);
        let p = v & v.wrapping_neg();
        let r = v + p;
        v = r | (((r ^ v) >> 2) / p);
    }
}
fn project(g: &[Gate], x: usize, high: bool) -> (Vec<Gate>, u32) {
    // old wire to new label. N denotes the forced value.
    let mut ren = [N; N];
    for i in 0..N {
        if i != x {
            ren[i] = i - usize::from(i > x)
        }
    }
    let mut out = Vec::new();
    for &(a, b) in g {
        if ren[a] == N || ren[b] == N {
            if (ren[a] == N) == high {
                ren.swap(a, b)
            }
        } else {
            out.push((ren[a], ren[b]))
        }
    }
    let mut target = 0;
    for i in 0..N {
        if ren[i] == N {
            assert_eq!(S & (1 << i) != 0, high)
        } else if S & (1 << i) != 0 {
            target |= 1u32 << ren[i]
        }
    }
    assert_eq!(target.count_ones(), if high { 4 } else { 5 });
    (out, target)
}
fn main() {
    let input = fs::read_to_string(env::args().nth(1).expect("gate file")).unwrap();
    let g: Vec<Gate> = input
        .split_whitespace()
        .map(|s| {
            let (a, b) = s.split_once(':').unwrap();
            let p = a.parse::<usize>().unwrap();
            let q = b.parse::<usize>().unwrap();
            assert!(p < N && q < N && p != q);
            (p, q)
        })
        .collect();
    assert_eq!(g.len(), 69);
    let mut k = 0;
    rows(N, 5, |v| {
        assert_eq!(run(v, &g), S, "weight five failure {v}");
        k += 1
    });
    assert_eq!(k, 65780);
    println!("direct weight-5 checks passed {k}, outputs {S}");
    let mut omitted = 0;
    let mut reversed = 0;
    for i in 0..g.len() {
        for rev in [false, true] {
            let mut trial = g.clone();
            let (a, b) = trial.remove(i);
            if rev {
                trial.insert(i, (b, a))
            }
            let mut first = 0;
            let mut differ = false;
            rows(N, 5, |v| {
                if !differ {
                    let w = run(v, &trial);
                    if first == 0 {
                        first = w
                    } else if first != w {
                        differ = true
                    }
                }
            });
            if differ {
                if rev {
                    reversed += 1
                } else {
                    omitted += 1
                }
            }
        }
    }
    assert_eq!(omitted, 69);
    println!("nonconstant outputs on weight five after omission {omitted}/69, after reversal {reversed}/69");
    for high in [true, false] {
        let mut hist = [0; 5];
        let mut count = 0;
        let mut lengths = vec![];
        for x in 0..N {
            let (net, out) = project(&g, x, high);
            let d = g.len() - net.len();
            assert!(d <= if high { 4 } else { 3 });
            hist[d] += 1;
            lengths.push(d);
            rows(N - 1, if high { 4 } else { 5 }, |v| {
                assert_eq!(run(v, &net), out, "projection {high} origin {x}, row {v}");
                count += 1;
            });
        }
        assert_eq!(count, 26 * if high { 12650 } else { 53130 });
        println!(
            "fixed high={high} tests {count}, path-length histogram {hist:?}, lengths {lengths:?}"
        );
    }
    for v in 0..(1u32 << N) {
        let w = run(v, &g);
        assert!(w & !S == 0 || w & S == S, "inversion on input {v} gave {w}");
        assert_eq!(w.count_ones(), v.count_ones());
    }
    println!("all {} binary words passed, with conservation", 1u32 << N);
}
