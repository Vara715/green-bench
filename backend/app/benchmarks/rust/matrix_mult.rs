use std::env;

fn parse_arg<T: std::str::FromStr>(flag: &str, default: T) -> T {
    let args: Vec<String> = env::args().collect();
    for i in 0..args.len() {
        if args[i] == flag && i + 1 < args.len() {
            if let Ok(val) = args[i + 1].parse::<T>() {
                return val;
            }
        }
    }
    default
}

fn generate_matrix(n: usize, offset: usize) -> Vec<Vec<f64>> {
    let mut mat = Vec::with_capacity(n);
    for i in 0..n {
        let mut row = Vec::with_capacity(n);
        for j in 0..n {
            row.push(((i * j + offset) % 100) as f64 / 10.0);
        }
        mat.push(row);
    }
    mat
}

fn main() {
    let n = parse_arg::<usize>("--size", 300);
    let _concurrency = parse_arg::<usize>("--concurrency", 1);

    let a = generate_matrix(n, 1);
    let b = generate_matrix(n, 2);
    let mut c = vec![vec![0.0f64; n]; n];

    for i in 0..n {
        for k in 0..n {
            let aik = a[i][k];
            for j in 0..n {
                c[i][j] += aik * b[k][j];
            }
        }
    }

    let mut checksum = 0.0f64;
    for i in 0..n {
        checksum += c[i][i];
    }

    let ops = 2 * (n as u64) * (n as u64) * (n as u64);
    println!(
        "{{\"status\":\"success\",\"workload\":\"Matrix Multiplication\",\"operations\":{},\"size\":{},\"checksum\":{:.4}}}",
        ops, n, checksum
    );
}
